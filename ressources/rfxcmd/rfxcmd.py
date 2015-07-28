#!/usr/bin/python
# coding=UTF-8

# ------------------------------------------------------------------------------
#	
#	RFXCMD.PY
#	
#	Copyright (C) 2012-2014 Sebastian Sjoholm, sebastian.sjoholm@gmail.com
#	
#	This program is free software: you can redistribute it and/or modify
#	it under the terms of the GNU General Public License as published by
#	the Free Software Foundation, either version 3 of the License, or
#	(at your option) any later version.
#	
#	This program is distributed in the hope that it will be useful,
#	but WITHOUT ANY WARRANTY; without even the implied warranty of
#	MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#	GNU General Public License for more details.
#	
#	You should have received a copy of the GNU General Public License
#	along with this program.  If not, see <http://www.gnu.org/licenses/>.
#	
#	Version history can be found at 
#	http://code.google.com/p/rfxcmd/wiki/VersionHistory
#
#	$Rev: 734 $
#	$Date: 2014-08-27 18:37:06 +0200 (Wed, 27 Aug 2014) $
#
#	NOTES
#	
#	RFXCOM is a Trademark of RFSmartLink.
#
# ------------------------------------------------------------------------------
#
#                          Protocol License Agreement                      
#                                                                    
# The RFXtrx protocols are owned by RFXCOM, and are protected under applicable
# copyright laws.
#
# ==============================================================================
# It is only allowed to use this protocol or any part of it for RFXCOM products
# ==============================================================================
#
# The above Protocol License Agreement and the permission notice shall be 
# included in all software using the RFXtrx protocols.
#
# Any use in violation of the foregoing restrictions may subject the user to 
# criminal sanctions under applicable laws, as well as to civil liability for 
# the breach of the terms and conditions of this license.
#
# ------------------------------------------------------------------------------

__author__ = "Sebastian Sjoholm"
__copyright__ = "Copyright 2012-2014, Sebastian Sjoholm"
__license__ = "GPL"
__version__ = "0.3 (" + filter(str.isdigit, "$Rev: 734 $") + ")"
__maintainer__ = "Sebastian Sjoholm"
__email__ = "sebastian.sjoholm@gmail.com"
__status__ = "Development-Beta-1"
__date__ = "$Date: 2014-08-27 18:37:06 +0200 (Wed, 27 Aug 2014) $"

# Default modules
import pdb
import string
import sys
import os
import time
import datetime
import binascii
import traceback
import subprocess
import re
import logging
import signal
import xml.dom.minidom as minidom
from optparse import OptionParser
import socket
import select
import inspect
from os.path import join

# RFXCMD modules
try:
	from lib.rfx_socket import *
except ImportError:
	print "Error: importing module from lib folder"
	sys.exit(1)

try:
	from lib.rfx_command import *
except ImportError:
	print "Error: module lib/rfx_command not found"
	sys.exit(1)


try:
	from lib.rfx_utils import *
except ImportError:
	print "Error: module lib/rfx_utils not found"
	sys.exit(1)

try:
	import lib.rfx_sensors
	import lib.rfx_decode as rfxdecode
	import lib.rfx_protocols as protocol
except ImportError as err:
	print("Error: %s " % str(err))
	sys.exit(1)

# 3rd party modules
# These might not be needed, depended on usage

# Serial
try:
	import serial
except ImportError:
	pass

# ------------------------------------------------------------------------------
# VARIABLE CLASSS
# ------------------------------------------------------------------------------

class config_data:
	def __init__(
		self,
		serial_active = True,
		serial_device = "auto",
		serial_rate = 38400,
		serial_timeout = 9,
		trigger = "",
		trigger_timeout = 10,
		loglevel = "info",
		logfile = "rfxcmd.log",
		program_path = "",
		socketserver = False,
		sockethost = "",
		socketport = "",
		daemon_active = False,
		daemon_pidfile = "rfxcmd.pid",
		process_rfxmsg = True,
		barometric = 0,
		log_msg = False,
		log_msgfile = "",
		protocol_startup = False,
		protocol_file = "protocol.xml",
		process_repeat_message = True,
		repeat_message_time = 999999999
		):

		self.serial_active = serial_active
		self.serial_device = serial_device
		self.serial_rate = serial_rate
		self.serial_timeout = serial_timeout
		self.trigger_timeout = trigger_timeout
		self.loglevel = loglevel
		self.logfile = logfile
		self.program_path = program_path
		self.socketserver = socketserver
		self.sockethost = sockethost
		self.socketport = socketport
		self.daemon_active = daemon_active
		self.daemon_pidfile = daemon_pidfile
		self.process_rfxmsg = process_rfxmsg
		self.barometric = barometric
		self.log_msg = log_msg
		self.log_msgfile = log_msgfile
		self.protocol_startup = protocol_startup
		self.protocol_file = protocol_file
		self.trigger = trigger
		self.trigger_timeout = trigger_timeout
		self.process_repeat_message = process_repeat_message
		self.repeat_message_time = repeat_message_time

class cmdarg_data:
	def __init__(
		self,
		configfile = "",
		action = "",
		rawcmd = "",
		device = "",
		createpid = False,
		pidfile = "",
		):

		self.configfile = configfile
		self.action = action
		self.rawcmd = rawcmd
		self.device = device
		self.createpid = createpid
		self.pidfile = pidfile

class rfxcmd_data:
	def __init__(
		self,
		reset = "0d00000000000000000000000000",
		status = "0d00000002000000000000000000",
		save = "0d00000006000000000000000000"
		):

		self.reset = reset
		self.status = status
		self.save = save

class serial_data:
	def __init__(
		self,
		port = None,
		rate = 38400,
		timeout = 9
		):

		self.port = port
		self.rate = rate
		self.timeout = timeout

# Store the trigger data from xml file
class trigger_data:
	def __init__(
		self,
		data = ""
		):

		self.data = data

# ----------------------------------------------------------------------------
# DEAMONIZE
# Credit: George Henze
# ----------------------------------------------------------------------------

def shutdown():
	# clean up PID file after us
	logger.debug("Shutdown")

	if cmdarg.createpid:
		logger.debug("Removing PID file " + str(cmdarg.pidfile))
		os.remove(cmdarg.pidfile)

	if serial_param.port is not None:
		logger.debug("Close serial port")
		serial_param.port.close()
		serial_param.port = None

	logger.debug("Exit 0")
	sys.stdout.flush()
	os._exit(0)
	
def handler(signum=None, frame=None):
	if type(signum) != type(None):
		logger.debug("Signal %i caught, exiting..." % int(signum))
		shutdown()

def daemonize():

	try:
		pid = os.fork()
		if pid != 0:
			sys.exit(0)
	except OSError, e:
		raise RuntimeError("1st fork failed: %s [%d]" % (e.strerror, e.errno))

	os.setsid() 

	prev = os.umask(0)
	os.umask(prev and int('077', 8))

	try:
		pid = os.fork() 
		if pid != 0:
			sys.exit(0)
	except OSError, e:
		raise RuntimeError("2nd fork failed: %s [%d]" % (e.strerror, e.errno))

	dev_null = file('/dev/null', 'r')
	os.dup2(dev_null.fileno(), sys.stdin.fileno())

	if cmdarg.createpid == True:
		pid = str(os.getpid())
		logger.debug("Writing PID " + pid + " to " + str(cmdarg.pidfile))
		file(cmdarg.pidfile, 'w').write("%s\n" % pid)

# ----------------------------------------------------------------------------
# C __LINE__ equivalent in Python by Elf Sternberg
# http://www.elfsternberg.com/2008/09/23/c-__line__-equivalent-in-python/
# ----------------------------------------------------------------------------

def _line():
	info = inspect.getframeinfo(inspect.currentframe().f_back)[0:3]
	return '[%s:%d]' % (info[2], info[1])

# ----------------------------------------------------------------------------

def readbytes(number):
	"""
	Read x amount of bytes from serial port. 
	Credit: Boris Smus http://smus.com
	"""
	buf = ''
	for i in range(number):
		try:
			byte = serial_param.port.read()
		except IOError, e:
			print "Error: %s" % e
		except OSError, e:
			print "Error: %s" % e
		buf += byte

	return buf

def decodePacket(message):
	"""
	Decode incoming RFXtrx message.
	"""
	
	global current_sensor_data
	timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
	unixtime_utc = int(time.time())

	decoded = False
	db = ""
	
	# Verify incoming message
	if not test_rfx( ByteToHex(message) ):
		logger.error("The incoming message is invalid (" + ByteToHex(message) + ") Line: " + _line())
	
	raw_message = ByteToHex(message)
	raw_message = raw_message.replace(' ', '')
	
	packettype = ByteToHex(message[1])
	subtype = 0
	logger.debug("PacketType: %s" % str(packettype))
	
	if len(message) > 2:
		subtype = ByteToHex(message[2])
		logger.debug("SubType: %s" % str(subtype))
	
	if len(message) > 3:
		seqnbr = ByteToHex(message[3])
		logger.debug("SeqNbr: %s" % str(seqnbr))
		
	if len(message) > 4:
		id1 = ByteToHex(message[4])
		logger.debug("Id1: %s" % str(id1))
		
	if len(message) > 5:
		id2 = ByteToHex(message[5])
		logger.debug("Id2: %s" % str(id2))
	
	# ---------------------------------------
	# Verify correct length on packets
	# ---------------------------------------
	logger.debug("Verify correct packet length")
	if packettype == '00' and len(message) <> 14:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '01' and len(message) <> 14:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '02' and len(message) <> 5:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '10' and len(message) <> 8:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '11' and len(message) <> 12:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '12' and len(message) <> 9:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '13' and len(message) <> 10:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None

	if packettype == '14' and len(message) <> 11:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '15' and len(message) <> 12:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '16' and len(message) <> 8:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '17' and len(message) <> 8:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '18' and len(message) <> 8:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '19' and len(message) <> 10:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '1A' and len(message) <> 13:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '20' and len(message) <> 9:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '28' and len(message) <> 7:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '30' and len(message) <> 7:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '40' and len(message) <> 10:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '41' and len(message) <> 7:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '42' and len(message) <> 9:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '4E' and len(message) <> 11:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '4F' and len(message) <> 11:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '50' and len(message) <> 9:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '51' and len(message) <> 9:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '52' and len(message) <> 11:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '53' and len(message) <> 10:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '54' and len(message) <> 14:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '55' and len(message) <> 12:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '56' and len(message) <> 17:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '57' and len(message) <> 10:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '58' and len(message) <> 14:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '59' and len(message) <> 14:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '5A' and len(message) <> 18:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '5B' and len(message) <> 20:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '5C' and len(message) <> 16:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '5D' and len(message) <> 9:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '70' and len(message) <> 8:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '71' and len(message) <> 11:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None
	
	if packettype == '72' and len(message) <> 10:
		logger.error("Packet has wrong length, discarding")
		decoded = True
		packettype = None


	action = config.trigger
	action += ' packettype='+str(packettype)
	action += ' subtype='+str(subtype)	
	data_action = ''

	decode_string = '';
		
	# ---------------------------------------
	# 0x0 - Interface Control
	# ---------------------------------------
	if packettype == '00':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
	
	# ---------------------------------------
	# 0x01 - Interface Message
	# ---------------------------------------
	if packettype == '01':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True

		data = {
		'packetlen' : ByteToHex(message[0]),
		'packettype' : ByteToHex(message[1]),
		'subtype' : ByteToHex(message[2]),
		'seqnbr' : ByteToHex(message[3]),
		'cmnd' : ByteToHex(message[4]),
		'msg1' : ByteToHex(message[5]),
		'msg2' : ByteToHex(message[6]),
		'msg3' : ByteToHex(message[7]),
		'msg4' : ByteToHex(message[8]),
		'msg5' : ByteToHex(message[9]),
		'msg6' : ByteToHex(message[10]),
		'msg7' : ByteToHex(message[11]),
		'msg8' : ByteToHex(message[12]),
		'msg9' : ByteToHex(message[13])
		}
		
		# Subtype
		if data['subtype'] == '00':
			print "Subtype\t\t\t= Interface response"
		else:
			print "Subtype\t\t\t= Unknown type (" + data['packettype'] + ")"
		
		# Seq
		print "Sequence nbr\t\t= " + data['seqnbr']
		
		# Command
		print "Response on cmnd\t= " + rfx.rfx_cmnd[data['cmnd']]
		
		# MSG 1
		print "Transceiver type\t= " + rfx.rfx_subtype_01_msg1[data['msg1']]
		
		# MSG 2
		print "Firmware version\t= " + str(int(data['msg2'],16))
		
		print "Protocols:"
		
		# ------------------------------------------------------
		# MSG 3
		
		protocol = str(rfx.rfx_subtype_01_msg3['128'])
		if testBit(int(data['msg3'],16),7) == 128:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg3['64'])
		if testBit(int(data['msg3'],16),6) == 64:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg3['32'])
		if testBit(int(data['msg3'],16),5) == 32:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg3['16'])
		if testBit(int(data['msg3'],16),4) == 16:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg3['8'])
		if testBit(int(data['msg3'],16),3) == 8:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg3['4'])
		if testBit(int(data['msg3'],16),2) == 4:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg3['2'])
		if testBit(int(data['msg3'],16),1) == 2:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg3['1'])
		if testBit(int(data['msg3'],16),0) == 1:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		# ------------------------------------------------------
		# MSG 4
		
		protocol = str(rfx.rfx_subtype_01_msg4['128'])
		if testBit(int(data['msg4'],16),7) == 128:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg4['64'])
		if testBit(int(data['msg4'],16),6) == 64:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg4['32'])
		if testBit(int(data['msg4'],16),5) == 32:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg4['16'])
		if testBit(int(data['msg4'],16),4) == 16:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg4['8'])
		if testBit(int(data['msg4'],16),3) == 8:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg4['4'])
		if testBit(int(data['msg4'],16),2) == 4:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg4['2'])
		if testBit(int(data['msg4'],16),1) == 2:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg4['1'])
		if testBit(int(data['msg4'],16),0) == 1:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		# ------------------------------------------------------
		# MSG 5
		
		protocol = str(rfx.rfx_subtype_01_msg5['128'])
		if testBit(int(data['msg5'],16),7) == 128:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg5['64'])
		if testBit(int(data['msg5'],16),6) == 64:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg5['32'])
		if testBit(int(data['msg5'],16),5) == 32:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg5['16'])
		if testBit(int(data['msg5'],16),4) == 16:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg5['8'])
		if testBit(int(data['msg5'],16),3) == 8:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg5['4'])
		if testBit(int(data['msg5'],16),2) == 4:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg5['2'])
		if testBit(int(data['msg5'],16),1) == 2:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
		
		protocol = str(rfx.rfx_subtype_01_msg5['1'])
		if testBit(int(data['msg5'],16),0) == 1:
			print("%-25s Enabled" % protocol)
		else:
			print("%-25s Disabled" % protocol)
			
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x02 - Receiver/Transmitter Message
	# ---------------------------------------
	if packettype == '02':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		
		decoded = True
		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_02[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr

		if subtype == '01':
			decode_string += "\nMessage\t\t\t= " + rfx.rfx_subtype_02_msg1[id1]
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x03 - Undecoded Message
	# ---------------------------------------
	if packettype == '03':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True

		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_03[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr

		if rfx.rfx_subtype_03[subtype] == 'AE' :
			humidity = int(ByteToHex(message[9]),16) + int(ByteToHex(message[8]),16)
			print humidity
			temperature = int(ByteToHex(message[10]),16) + int(ByteToHex(message[11]),16)
			print temperature
		else :
			indata = ByteToHex(message)
			# remove all spaces
			for x in string.whitespace:
				indata = indata.replace(x,"")
			indata = indata[4:]
			decode_string += "\nMessage\t\t\t= " + indata
			data_action += ' message='+str(indata)
			
		# TRIGGER
		command = Command(action+data_action)
		command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x10 Lighting1
	# ---------------------------------------
	if packettype == '10':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")

		decoded = True
		
		# DATA
		try:
			housecode = rfx.rfx_subtype_10_housecode[ByteToHex(message[4])]
		except Exception as err:
			housecode = "Error: Unknown housecode"
			logger.error("Unknown house command received, %s" % str(err))
			pass
			
		unitcode = int(ByteToHex(message[5]), 16)
		try:
			command = rfx.rfx_subtype_10_cmnd[ByteToHex(message[6])]
		except Exception as err:
			command = "Error: Unknown command"
			logger.error("Unknown command received, %s" % str(err))
			pass
		
		signal = rfxdecode.decodeSignal(message[7])
		
		try:
			subtype_str = str(rfx.rfx_subtype_10[subtype])
		except Exception as err:
			subtype = "Error: Unknown subtype"
			logger.error("Unknown subtype received, %s" % str(err))
			pass
		
		decode_string +="\nSubtype\t\t\t= %s" % subtype_str
		decode_string +="\nSeqnbr\t\t\t= %s" % str(seqnbr)
		decode_string +="\nHousecode\t\t= %s" % str(housecode)
		decode_string +="\nUnitcode\t\t= %s" % str(unitcode)
		decode_string +="\nCommand\t\t\t= %s" % str(command)
		decode_string +="\nSignal level\t\t= %s" % str(signal)
		
		# TRIGGER
		data_action += ' housecode='+str(housecode)
		data_action += ' unitcode='+str(unitcode)
		data_action += ' command='+str(command)

		command = Command(action+data_action)
		command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x11 Lighting2
	# ---------------------------------------
	if packettype == '11':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = ByteToHex(message[4]) + ByteToHex(message[5]) + ByteToHex(message[6]) + ByteToHex(message[7])
		unitcode = int(ByteToHex(message[8]),16)
		command = rfx.rfx_subtype_11_cmnd[ByteToHex(message[9])]
		dimlevel = rfx.rfx_subtype_11_dimlevel[ByteToHex(message[10])]
		signal = rfxdecode.decodeSignal(message[11])

		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_11[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		decode_string += "\nUnitcode\t\t= " + str(unitcode)
		decode_string += "\nCommand\t\t\t= " + command
		decode_string += "\nDim level\t\t= " + dimlevel + "%"
		decode_string += "\nSignal level\t\t= " + str(signal)

		# TRIGGER
		action += ' id='+str(sensor_id)
		data_action += ' unitcode='+str(unitcode)
		data_action += ' command='+str(command)
		data_action += ' dimlevel='+str(dimlevel)

		key = sensor_id+packettype

		if key in current_sensor_data:
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)

		if data_action <> "":
			current_sensor_data[key] = {'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x12 Lighting3
	# ---------------------------------------
	if packettype == '12':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		system = ByteToHex(message[4])
		
		if testBit(int(ByteToHex(message[5]),16),0) == 1:
			channel = 1
		elif testBit(int(ByteToHex(message[5]),16),1) == 2:
			channel = 2
		elif testBit(int(ByteToHex(message[5]),16),2) == 4:
			channel = 3
		elif testBit(int(ByteToHex(message[5]),16),3) == 8:
			channel = 4
		elif testBit(int(ByteToHex(message[5]),16),4) == 16:
			channel = 5
		elif testBit(int(ByteToHex(message[5]),16),5) == 32:
			channel = 6
		elif testBit(int(ByteToHex(message[5]),16),6) == 64:
			channel = 7
		elif testBit(int(ByteToHex(message[5]),16),7) == 128:
			channel = 8
		elif testBit(int(ByteToHex(message[6]),16),0) == 1:
			channel = 9
		elif testBit(int(ByteToHex(message[6]),16),1) == 2:
			channel = 10
		else:
			channel = 255

		command = rfx.rfx_subtype_12_cmnd[ByteToHex(message[7])]
		battery = rfxdecode.decodeBattery(message[8])
		signal = rfxdecode.decodeSignal(message[8])

		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_12[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nSystem\t\t\t= " + system
		decode_string += "\nChannel\t\t\t= " + str(channel)
		decode_string += "\nCommand\t\t\t= " + command
		decode_string += "\nBattery\t\t\t= " + str(battery)
		decode_string += "\nSignal level\t\t= " + str(signal)

		# TRIGGER
		data_action += ' system='+str(system)
		data_action += ' command='+str(command)
		data_action += ' channel='+str(channel)

		key = sensor_id+packettype

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)
			
		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x13 Lighting4
	# ---------------------------------------
	if packettype == '13':
      logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
      decoded = True
      
      # DATA
      try:
         subtype_str = str(rfx.rfx_subtype_13[subtype])
      except Exception as err:
         subtype = "Error: Unknown subtype"
         logger.error("Unknown subtype received, %s" % str(err))
         pass
         
         
      try:
         housecode = rfx.rfx_subtype_13_housecode[ByteToHex(message[4])]
      except Exception as err:
         housecode = "Error: Unknown housecode"
         logger.error("Unknown house command received, %s" % str(err))
         pass
         
      unitcode = int(ByteToHex(message[5]), 16) + 1
      try:
         command = rfx.rfx_subtype_13_cmnd[ByteToHex(message[6])]
      except Exception as err:
         command = "Error: Unknown command"
         logger.error("Unknown command received, %s" % str(err))
         pass
         
      
      pulse = ((int(ByteToHex(message[7]),16) * 256) + int(ByteToHex(message[8]),16))
      signal = rfxdecode.decodeSignal(message[9])      
      
      decode_string +="\nSubtype\t\t\t= %s" % subtype_str
      decode_string +="\nSeqnbr\t\t\t= %s" % str(seqnbr)
      decode_string +="\nHousecode\t\t= %s" % str(housecode)
      decode_string +="\nUnitcode\t\t= %s" % str(unitcode)
      decode_string +="\nCommand\t\t\t= %s" % str(command)
      decode_string +="\nPulse level\t\t= %s" % str(pulse)
      decode_string +="\nSignal level\t\t= %s" % str(signal)
      
      # TRIGGER
      data_action += ' housecode='+str(housecode)
      data_action += ' unitcode='+str(unitcode)
      data_action += ' command='+str(command)
      data_action += ' pulse='+str(pulse)
      data_action += ' signal='+str(signal)

      command = Command(action+data_action)
      command.run(timeout=config.trigger_timeout)

      logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x14 Lighting5
	# ---------------------------------------
	if packettype == '14':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2 + ByteToHex(message[6])
		unitcode = int(ByteToHex(message[7]),16)
		
		if subtype == '00':
			command = rfx.rfx_subtype_14_cmnd0[ByteToHex(message[8])]
		elif subtype == '01':
			command = rfx.rfx_subtype_14_cmnd1[ByteToHex(message[8])]
		elif subtype == '02':
			command = rfx.rfx_subtype_14_cmnd2[ByteToHex(message[8])]
		elif subtype == '03':
			command = rfx.rfx_subtype_14_cmnd3[ByteToHex(message[8])]
		elif subtype == '04':
			command = rfx.rfx_subtype_14_cmnd4[ByteToHex(message[8])]
		elif subtype == '05':
			command = rfx.rfx_subtype_14_cmnd5[ByteToHex(message[8])]
		elif subtype == '06':
			try:
				command = rfx.rfx_subtype_14_cmnd5[ByteToHex(message[8])]
			except Exception as err:
				# if the value is between x06 and x84 it is 'select color'
				# This should be improved, as it will not catch unknown values
				logger.error("Value is not in the sensor list")
				command = "Select Color"
				pass
		else:
			command = "Unknown"
		
		if subtype == "00":
			level = ByteToHex(message[9])
		else:
			level = 0
		
		signal = rfxdecode.decodeSignal(message[10])
		
		try:
			subtype_str = rfx.rfx_subtype_14[subtype]
		except Exception as err:
			logger.error("Error: Invalid subtype")
			subtype_str = "Unknown"
			pass
			
		decode_string +=("\nSubtype\t\t\t= %s" % subtype_str)
		decode_string +=("\nSeqnbr\t\t\t= %s" % str(seqnbr))
		decode_string +=("\nId\t\t\t= %s" % str(sensor_id))
		
		if subtype <> '03' and subtype <> '05':
			unitcode = 0
		else:
			decode_string += "\nUnitcode\t\t= " + str(unitcode)
		
		decode_string += "\nCommand\t\t\t= " + command
		
		if subtype == '00':
			decode_string += "\nLevel\t\t\t= " + level
		
		decode_string += "\nSignal level\t\t= " + str(signal)

		# TRIGGER
		action += ' id='+str(sensor_id)
		data_action += ' unitcode='+str(unitcode)
		data_action += ' command='+str(command)
		key = sensor_id+packettype

		if key in current_sensor_data:
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)

		if subtype == '00':			
			data_action += ' level='+str(level)

		if data_action <> "":
			current_sensor_data[key] = {'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
	
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x15 Lighting6
	# Credit: Dimitri Clatot
	# ---------------------------------------
	if packettype == '15':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True

		# DATA
		sensor_id = id1 + id2
		groupcode = rfx.rfx_subtype_15_groupcode[ByteToHex(message[6])]
		unitcode = int(ByteToHex(message[7]),16)
		command = rfx.rfx_subtype_15_cmnd[ByteToHex(message[8])]
		command_seqnbr = ByteToHex(message[9])
		seqnbr2 = ByteToHex(message[10])
		signal = rfxdecode.decodeSignal(message[11])

		

		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_15[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nID\t\t\t= "  + sensor_id
		decode_string += "\nGroupcode\t\t= " + groupcode
		decode_string += "\nUnitcode\t\t= " + str(unitcode)
		decode_string += "\nCommand\t\t\t= " + command
		decode_string += "\nCommand seqnbr\t\t= " + command_seqnbr
		decode_string += "\nSeqnbr2\t\t\t= %s" % str(seqnbr2)
		decode_string += "\nSignal level\t\t= " + str(signal)


			
		# TRIGGER
		action += ' id='+str(sensor_id)
		data_action += ' groupcode='+str(groupcode)
		data_action += ' unitcode='+str(unitcode)
		data_action += ' command='+str(command)
		key = sensor_id+packettype

		if key in current_sensor_data:
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			
		current_sensor_data[key] = {'signal' : signal}
		command = Command(action+data_action)
		command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
	
	# ---------------------------------------
	# 0x16 Chime
	# ---------------------------------------
	if packettype == '16':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		#Add by L.Gevrey
		command = rfx.rfx_subtype_16_cmnd[ByteToHex(message[6])]
		signal = rfxdecode.decodeSignal(message[6])
		
		signal = rfxdecode.decodeSignal(message[7])

		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_16[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nID\t\t\t= "  + sensor_id
		decode_string += "\nSignal level\t\t= " + str(signal)
		
		# TRIGGER
		action += ' id='+str(sensor_id)
		data_action += ' command='+str(command)
		key = sensor_id+packettype

		if key in current_sensor_data:
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)

		if data_action <> "":
			current_sensor_data[key] = {'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")

	# ---------------------------------------
	# 0x19 Blinds1
	# ---------------------------------------
	if packettype == '19':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")

		decoded = True

		sensor_id = id1 + id2 + ByteToHex(message[6])
		signal = rfxdecode.decodeSignal(message[9])
		unitcode = ByteToHex(message[8])

		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_19[subtype]
		decode_string += "\nID\t\t\t= " + sensor_id
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nSignal level\t\t= " + str(signal)

		# TRIGGER
		action += ' id='+str(sensor_id)
		data_action += ' unitcode='+str(unitcode)
		key = sensor_id+packettype

		if key in current_sensor_data:
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			
		if data_action <> "":
			current_sensor_data[key] = {'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
	
	# ---------------------------------------
	# 0x1A RTS
	# ---------------------------------------
	if packettype == '1A':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2 + ByteToHex(message[6])
		
		try:
			subtype_str = rfx.rfx_subtype_1A[subtype]
		except Exception as err:
			logger.error("Unknown subtype")
			subtype = "Error: Unknown subtype"
			pass
		
		if subtype == "00":
			unitcode = ByteToHex(message[6])
			if unitcode == "00":
				unitcode_str = "All"
			else:
				unitcode_str = str(unitcode)
		elif subtype == "01":
			unitcode = ByteToHex(message[6])
			unitcode_str = str(unitcode)
		
		command = ByteToHex(message[8])
		
		try:
			command_str = rfx.rfx_subtype_1A_cmnd[command]
		except Exception as err:
			logger.error("Unknown command received")
			command_str = "Error: Unknown command received"
			pass
		
		signal = rfxdecode.decodeSignal(message[8])

		decode_string +="\nSubtype\t\t\t= %s" % str(subtype_str)
		decode_string +="\nSeqnbr\t\t\t= %s" % str(seqnbr)
		decode_string +="\nId1-3\t\t\t= %s" % str(sensor_id)
		decode_string +="\nUnitcode\t\t= %s" % unitcode_str
		decode_string +="\nCommand\t\t\t= %s" % command_str
		
		# TRIGGER
		action += ' id='+str(sensor_id)
		data_action += ' unitcode='+str(unitcode_str)
		data_action += ' command='+str(command_str)
		if data_action <> "":
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
	
	# ---------------------------------------
	# 0x20 Security1
	# Credit: Dimitri Clatot
	# ---------------------------------------
	if packettype == '20':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2 + ByteToHex(message[6])
		status = rfx.rfx_subtype_20_status[ByteToHex(message[7])]
		signal = rfxdecode.decodeSignal(message[8])
		battery = rfxdecode.decodeBattery(message[8])

		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_20[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= "  + sensor_id
		decode_string += "\nStatus\t\t\t= " + status
		decode_string += "\nBattery\t\t\t= " + str(battery)
		decode_string += "\nSignal level\t\t= " + str(signal)


		# TRIGGER
		action += ' id='+str(sensor_id)
		data_action += ' status='+str(status)
		key = sensor_id+packettype

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		

	# ---------------------------------------
	# 0x30 Remote control and IR
	# ---------------------------------------
	if packettype == '30':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# Command type
		if subtype == '04':
			if ByteToHex(message[7]) == '00':
				cmndtype = "PC"
			elif ByteToHex(message[7]) == '01':
				cmndtype = "AUX1"
			elif ByteToHex(message[7]) == '02':
				cmndtype = "AUX2"
			elif ByteToHex(message[7]) == '03':
				cmndtype = "AUX3"
			elif ByteToHex(message[7]) == '04':
				cmndtype = "AUX4"
			else:
				cmndtype = "Unknown"
		
		# Command
		if subtype == '00':
			command = rfx.rfx_subtype_30_atiremotewonder[ByteToHex(message[5])]
		elif subtype == '01':
			command = "Not implemented in RFXCMD"
		elif subtype == '02':
			command = rfx.rfx_subtype_30_medion[ByteToHex(message[5])]
		elif subtype == '03':
			command = "Not implemented in RFXCMD"
		elif subtype == '04':
			command = "Not implemented in RFXCMD"
		
		toggle = ByteToHex(message[6])
		
		if subtype == '00' or subtype == '02' or subtype == '03':
			signal = rfxdecode.decodeSignal(message[6])
		
		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_30[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + id1
		decode_string += "\nCommand\t\t\t= " + command
		if subtype == '04':
			decode_string += "\nToggle\t\t\t= " + toggle
		if subtype == '04':
			decode_string += "\nCommandType\t= " + cmndtype
		decode_string += "\nSignal level\t\t= " + str(signal)

		# TRIGGER
		action += ' id='+str(id1)

		if subtype == '04':
			data_action += ' toggle='+str(toggle)
			data_action += ' command='+str(cmndtype)
		else :
			data_action += ' command='+str(command)

		key = sensor_id+packettype

		if key in current_sensor_data:
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)

		if data_action <> "":
			current_sensor_data[key] = {'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x40 - Thermostat1
	# Credit: Jean-François Pucheu
	# ---------------------------------------
	if packettype == '40':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		temperature = int(ByteToHex(message[6]), 16)
		temperature_set = int(ByteToHex(message[7]), 16)
		status_temp = str(testBit(int(ByteToHex(message[8]),16),0) + testBit(int(ByteToHex(message[8]),16),1))
		status = rfx.rfx_subtype_40_status[status_temp]
		if testBit(int(ByteToHex(message[8]),16),7) == 128:
			mode = rfx.rfx_subtype_40_mode['1']
		else:
			mode = rfx.rfx_subtype_40_mode['0']
		signal = rfxdecode.decodeSignal(message[9])

		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_40[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		decode_string += "\nTemperature\t\t= " + str(temperature) + " C"
		decode_string += "\nTemperature set\t\t= " + str(temperature_set) + " C"
		decode_string += "\nMode\t\t\t= " + mode
		decode_string += "\nStatus\t\t\t= " + status
		decode_string += "\nSignal level\t\t= " + str(signal)	
	
		# TRIGGER
		action += ' id='+str(sensor_id)
		data_action += ' temperature='+str(temperature)
		data_action += ' temperatureset='+str(temperatureset)
		data_action += ' status='+str(status)
		data_action += ' mode='+str(mode)
		key = sensor_id+packettype

		if key in current_sensor_data:
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)

		if data_action <> "":
			current_sensor_data[key] = {'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x42 Thermostat3
	# ---------------------------------------
	if packettype == '42':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		if subtype == '00':
			unitcode = ByteToHex(message[4])
		elif subtype == '01':
			unitcode = ByteToHex(message[4]) + ByteToHex(message[5]) + ByteToHex(message[6])
		else:
			unitcode = "00"
		
		logger.debug("Unitcode: " + unitcode)
		
		if subtype == '00':
			command = rfx.rfx_subtype_42_cmd00[ByteToHex(message[7])]
		elif subtype == '01':
			command = rfx.rfx_subtype_42_cmd01[ByteToHex(message[7])]
		else:
			command = '0'

		logger.debug("Command: " + command)

		signal = rfxdecode.decodeSignal(message[8])

		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_42[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nUnitcode\t\t= " + unitcode
		decode_string += "\nCommand\t\t\t= " + command
		decode_string += "\nSignal level\t\t= " + str(signal)

		# TRIGGER
		data_action += ' unitcode='+str(unitcode)
		data_action += ' command='+str(command)
		key = sensor_id+packettype

		if key in current_sensor_data:
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)

		if data_action <> "":
			current_sensor_data[key] = {'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")

	# ---------------------------------------
	# 0x50 - Temperature sensors
	# ---------------------------------------
	if packettype == '50':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		temperature = rfxdecode.decodeTemperature(message[6], message[7])
		signal = rfxdecode.decodeSignal(message[8])
		battery = rfxdecode.decodeBattery(message[8])
		
		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_50[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		decode_string += "\nTemperature\t\t= " + temperature + " C"
		decode_string += "\nBattery\t\t\t= " + str(battery)
		decode_string += "\nSignal level\t\t= " + str(signal)

		
		# TRIGGER
		action += ' id='+str(sensor_id)
		key = sensor_id+packettype

		if key in current_sensor_data and 'updateTime' in current_sensor_data[key] : 
			action += ' time_between_message='+str(unixtime_utc - current_sensor_data[key]['updateTime'])
			decode_string += "\nTime between message\t= " + str(unixtime_utc - current_sensor_data[key]['updateTime'])
		

		if not config.process_repeat_message and key in current_sensor_data and config.repeat_message_time > (unixtime_utc - current_sensor_data[key]['sendTime']):
			if current_sensor_data[key]['temperature'] <> temperature:
				data_action += ' temperature='+str(temperature)
		else:
			data_action += ' temperature='+str(temperature)

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)

		if key in current_sensor_data and 'sendTime' in current_sensor_data[key] :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'temperature' : temperature, 'updateTime' : unixtime_utc, 'sendTime' : current_sensor_data[key]['sendTime']}
		else :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'temperature' : temperature, 'updateTime' : unixtime_utc}

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'temperature' : temperature, 'updateTime' : unixtime_utc, 'sendTime' : unixtime_utc}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x51 - Humidity sensors
	# ---------------------------------------
	if packettype == '51':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		humidity = int(ByteToHex(message[6]),16)
		humidity_status = rfx.rfx_subtype_51_humstatus[ByteToHex(message[7])]
		signal = rfxdecode.decodeSignal(message[8])
		battery = rfxdecode.decodeBattery(message[8])
		
		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_51[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		decode_string += "\nHumidity\t\t= " + str(humidity)
		decode_string += "\nHumidity Status\t\t= " + humidity_status
		decode_string += "\nBattery\t\t\t= " + str(battery)
		decode_string += "\nSignal level\t\t= " + str(signal)
		
		
		# TRIGGER
		action += ' id='+str(sensor_id)
		key = sensor_id+packettype

		if key in current_sensor_data and 'updateTime' in current_sensor_data[key] : 
			action += ' time_between_message='+str(unixtime_utc - current_sensor_data[key]['updateTime'])
			decode_string += "\nTime between message\t= " + str(unixtime_utc - current_sensor_data[key]['updateTime'])

		if not config.process_repeat_message and key in current_sensor_data and config.repeat_message_time > (unixtime_utc - current_sensor_data[key]['sendTime']):
			if current_sensor_data[key]['humidity'] <> humidity:
				data_action += ' humidity='+str(humidity)
		else:
			data_action += ' humidity='+str(humidity)

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)

		if key in current_sensor_data and 'sendTime' in current_sensor_data[key] :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'humidity' : humidity, 'updateTime' : unixtime_utc, 'sendTime' : current_sensor_data[key]['sendTime']}
		else : 
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'humidity' : humidity, 'updateTime' : unixtime_utc}

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'humidity' : humidity, 'updateTime' : unixtime_utc, 'sendTime' : unixtime_utc}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x52 - Temperature and humidity sensors
	# ---------------------------------------
	if packettype == '52':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		temperature = rfxdecode.decodeTemperature(message[6], message[7])
		humidity = int(ByteToHex(message[8]),16)
		humidity_status = rfx.rfx_subtype_52_humstatus[ByteToHex(message[9])]
		signal = rfxdecode.decodeSignal(message[10])
		battery = rfxdecode.decodeBattery(message[10])


		
		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_52[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		decode_string += "\nTemperature\t\t= " + temperature + " C"
		decode_string += "\nHumidity\t\t= " + str(humidity) + "%"
		decode_string += "\nHumidity Status\t\t= " + humidity_status
		decode_string += "\nBattery\t\t\t= " + str(battery)
		decode_string += "\nSignal level\t\t= " + str(signal)	
		
		# TRIGGER
		action += ' id='+str(sensor_id)
		key = sensor_id+packettype

		if key in current_sensor_data and 'updateTime' in current_sensor_data[key] : 
			action += ' time_between_message='+str(unixtime_utc - current_sensor_data[key]['updateTime'])
			decode_string += "\nTime between message\t= " + str(unixtime_utc - current_sensor_data[key]['updateTime'])

		if not config.process_repeat_message and key in current_sensor_data and config.repeat_message_time > (unixtime_utc - current_sensor_data[key]['sendTime']):
			if current_sensor_data[key]['temperature'] <> temperature:
				data_action += ' temperature='+str(temperature)
			if current_sensor_data[key]['humidity'] <> humidity:
				data_action += ' humidity='+str(humidity)
		else:
			data_action += ' temperature='+str(temperature)
			data_action += ' humidity='+str(humidity)

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)

		if key in current_sensor_data and 'sendTime' in current_sensor_data[key] :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'humidity' : humidity,'temperature' : temperature, 'updateTime' : unixtime_utc,'sendTime' : current_sensor_data[key]['sendTime']}
		else : 
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'humidity' : humidity,'temperature' : temperature, 'updateTime' : unixtime_utc}

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'humidity' : humidity,'temperature' : temperature, 'updateTime' : unixtime_utc, 'sendTime' : unixtime_utc}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")

	# ---------------------------------------
	# 0x54 - Temperature, humidity and barometric sensors
	# Credit: Jean-Baptiste Bodart
	# ---------------------------------------
	if packettype == '54':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		temperature = rfxdecode.decodeTemperature(message[6], message[7])
		humidity = int(ByteToHex(message[8]),16)
		try:
			humidity_status = rfx.rfx_subtype_54_humstatus[ByteToHex(message[9])]
		except:
			logger.debug("Humidity status [" + ByteToHex(message[9]) + "] is unknown (" + ByteToHex(message) + ")")
			humidity_status = "Unknown"
		barometric_high = ByteToHex(message[10])
		barometric_low = ByteToHex(message[11])
		barometric_high = clearBit(int(barometric_high,16),7)
		barometric_high = barometric_high << 8
		barometric = ( barometric_high + int(barometric_low,16) )
		if config.barometric <> 0:
			barometric = int(barometric) + int(config.barometric)
		forecast = rfx.rfx_subtype_54_forecast[ByteToHex(message[12])]
		signal = rfxdecode.decodeSignal(message[13])
		battery = rfxdecode.decodeBattery(message[13])
		
		decode_string +=("\nSubtype\t\t\t= %s " % str(rfx.rfx_subtype_54[subtype]))
		decode_string +=("\nSeqnbr\t\t\t= %s " % str(seqnbr))
		decode_string +=("\nId\t\t\t= %s " % str(sensor_id))
		decode_string +=("\nTemperature\t\t= %s C " % str(temperature))
		decode_string +=("\nHumidity\t\t= %s " % str(humidity))
		if not humidity_status == False:
			decode_string +=("\nHumidity Status\t\t= %s " % str(humidity_status))
		decode_string +=("\nBarometric pressure\t= %s hPa" % str(barometric))
		decode_string +=("\nForecast Status\t\t= %s " % str(forecast))
		decode_string +=("\nSignal level\t\t= %s " % str(signal))
		decode_string +=("\nBattery\t\t\t= %s " % str(battery))
		
		
		# TRIGGER
		action += ' id='+str(sensor_id)
		key = sensor_id+packettype

		if key in current_sensor_data and 'updateTime' in current_sensor_data[key] : 
			action += ' time_between_message='+str(unixtime_utc - current_sensor_data[key]['updateTime'])
			decode_string += "\nTime between message\t= " + str(unixtime_utc - current_sensor_data[key]['updateTime'])
		

		if not config.process_repeat_message and key in current_sensor_data and config.repeat_message_time > (unixtime_utc - current_sensor_data[key]['sendTime']):
			if current_sensor_data[key]['temperature'] <> temperature:
				data_action += ' temperature='+str(temperature)
			if current_sensor_data[key]['humidity'] <> humidity:
				data_action += ' humidity='+str(humidity)
			if current_sensor_data[key]['barometric'] <> barometric:
				data_action += ' barometric='+str(barometric)
		else:
			data_action += ' temperature='+str(temperature)
			data_action += ' humidity='+str(humidity)
			data_action += ' barometric='+str(barometric)

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)

		if key in current_sensor_data and 'sendTime' in current_sensor_data[key] :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'temperature' : temperature,'humidity' : humidity,'barometric' : barometric, 'updateTime' : unixtime_utc, 'sendTime' : current_sensor_data[key]['sendTime']}
		else :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'temperature' : temperature,'humidity' : humidity,'barometric' : barometric, 'updateTime' : unixtime_utc}

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'temperature' : temperature,'humidity' : humidity,'barometric' : barometric, 'updateTime' : unixtime_utc, 'sendTime' : unixtime_utc}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		 
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")

	# ---------------------------------------
	# 0x55 - Rain sensors
	# ---------------------------------------
	if packettype == '55':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		rainrate_high = ByteToHex(message[6])
		rainrate_low = ByteToHex(message[7])
		if subtype == '01':
			rainrate = int(rainrate_high,16) * 0x100 + int(rainrate_low,16)
		elif subtype == '02':
			rainrate = float( int(rainrate_high,16) * 0x100 + int(rainrate_low,16) ) / 100
		else:
			rainrate = 0
		raintotal1 = ByteToHex(message[8])
		raintotal2 = ByteToHex(message[9])
		raintotal3 = ByteToHex(message[10])
		if subtype <> '06':
			raintotal = float( (int(raintotal1, 16) * 0x1000) + (int(raintotal2, 16) * 0x100) + int(raintotal3, 16) ) / 10
		else:
			raintotal = 0
		signal = rfxdecode.decodeSignal(message[11])
		battery = rfxdecode.decodeBattery(message[11])
		
		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_55[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		
		if subtype == '01' or subtype == '02':
			decode_string += "\nRain rate\t\t= " + str(rainrate) + " mm/hr"
		
		if subtype <> '06':
			decode_string += "\nRaintotal:\t\t= " + str(raintotal) + " mm"
		else:
			decode_string += "\nRaintotal:\t\t= Not implemented in rfxcmd, need example data"
		
		decode_string += "\nBattery\t\t\t= " + str(battery)
		decode_string += "\nSignal level\t\t= " + str(signal)

		# TRIGGER
		action += ' id='+str(sensor_id)
		key = sensor_id+packettype

		if key in current_sensor_data and 'updateTime' in current_sensor_data[key] : 
			action += ' time_between_message='+str(unixtime_utc - current_sensor_data[key]['updateTime'])
			decode_string += "\nTime between message\t= " + str(unixtime_utc - current_sensor_data[key]['updateTime'])

		if not config.process_repeat_message and key in current_sensor_data and config.repeat_message_time > (unixtime_utc - current_sensor_data[key]['sendTime']):
			if current_sensor_data[key]['rainrate'] <> rainrate:
				data_action += ' rainrate='+str(rainrate)
			if current_sensor_data[key]['raintotal'] <> raintotal:
				data_action += ' raintotal='+str(raintotal)
		else:
			data_action += ' rainrate='+str(rainrate)
			data_action += ' raintotal='+str(raintotal)

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)

		if key in current_sensor_data and 'sendTime' in current_sensor_data[key] :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'rainrate' : rainrate,'raintotal' : raintotal, 'updateTime' : unixtime_utc, 'sendTime' : current_sensor_data[key]['sendTime']}
		else :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'rainrate' : rainrate,'raintotal' : raintotal, 'updateTime' : unixtime_utc}

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'rainrate' : rainrate,'raintotal' : raintotal,'updateTime' : unixtime_utc, 'sendTime' : unixtime_utc}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
	
	# ---------------------------------------
	# 0x56 - Wind sensors
	# ---------------------------------------
	if packettype == '56':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		direction = ( ( int(ByteToHex(message[6]),16) * 256 ) + int(ByteToHex(message[7]),16) )
		if subtype <> "05":
			av_speed = ( ( int(ByteToHex(message[8]),16) * 256 ) + int(ByteToHex(message[9]),16) ) * 0.1
		else:
			av_speed = 0;
		windgust = ( ( int(ByteToHex(message[10]),16) * 256 ) + int(ByteToHex(message[11]),16) ) * 0.1
		if subtype == "04":
			temperature = rfxdecode.decodeTemperature(message[12], message[13])
		else:
			temperature = 0
		if subtype == "04":
			windchill = rfxdecode.decodeTemperature(message[14], message[15])
		else:
			windchill = 0
		signal = rfxdecode.decodeSignal(message[16])
		battery = rfxdecode.decodeBattery(message[16])
		
		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_56[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		decode_string += "\nWind direction\t\t= " + str(direction) + " degrees"
		if subtype <> "05":
			decode_string += "\nAverage wind\t\t= " + str(av_speed) + " mtr/sec"
		if subtype == "04":
			decode_string += "\nTemperature\t\t= " + str(temperature) + " C"
			decode_string += "\nWind chill\t\t= " + str(windchill) + " C" 
		decode_string += "\nWindgust\t\t= " + str(windgust) + " mtr/sec"
		decode_string += "\nBattery\t\t\t= " + str(battery)
		decode_string += "\nSignal level\t\t= " + str(signal)
		
		# TRIGGER
		action += ' id='+str(sensor_id)
		key = sensor_id+packettype

		if key in current_sensor_data and 'updateTime' in current_sensor_data[key] : 
			action += ' time_between_message='+str(unixtime_utc - current_sensor_data[key]['updateTime'])
			decode_string += "\nTime between message\t= " + str(unixtime_utc - current_sensor_data[key]['updateTime'])

		if not config.process_repeat_message and key in current_sensor_data and config.repeat_message_time > (unixtime_utc - current_sensor_data[key]['sendTime']):
			if current_sensor_data[key]['direction'] <> direction:
				data_action += ' direction='+str(direction)
			if current_sensor_data[key]['windgust'] <> windgust:
				data_action += ' windgust='+str(windgust)
			if  subtype <> '05' and current_sensor_data[key]['average'] <> av_speed:
				data_action += ' average='+str(av_speed)
			if subtype == '04' and  current_sensor_data[key]['temperature'] <> temperature:
				data_action += ' temperature='+str(temperature)
			if subtype == '04' and  current_sensor_data[key]['windchill'] <> windchill:
				data_action += ' windchill='+str(windchill)
		else:
			data_action += ' direction='+str(direction)
			data_action += ' windgust='+str(windgust)
			if subtype <> "05":
				data_action += ' average='+str(av_speed)
			if subtype == "04":
				data_action += ' temperature='+str(temperature)
				data_action += ' windchill='+str(windchill)

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)
		
		if key in current_sensor_data and 'sendTime' in current_sensor_data[key] :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'direction' : direction,'windgust' : windgust,'average' : av_speed,'temperature' : temperature,'windchill' : windchill, 'updateTime' : unixtime_utc, 'sendTime' : current_sensor_data[key]['sendTime']}
		else :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'direction' : direction,'windgust' : windgust,'average' : av_speed,'temperature' : temperature,'windchill' : windchill, 'updateTime' : unixtime_utc}

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'direction' : direction,'windgust' : windgust,'average' : av_speed,'temperature' : temperature,'windchill' : windchill, 'updateTime' : unixtime_utc, 'sendTime' : unixtime_utc}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")

	# ---------------------------------------
	# 0x57 UV Sensor
	# ---------------------------------------
	if packettype == '57':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		temperature = 0
		sensor_id = id1 + id2
		uv = int(ByteToHex(message[6]), 16) * 10
		if subtype == '03':
			temperature = rfxdecode.decodeTemperature(message[6], message[8])
		signal = rfxdecode.decodeSignal(message[9])
		battery = rfxdecode.decodeBattery(message[9])

		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_57[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		decode_string += "\nUV\t\t\t= " + str(uv)
		if subtype == '03':
			decode_string += "\nTemperature\t\t= " + temperature + " C"
		decode_string += "\nBattery\t\t\t= " + str(battery)
		decode_string += "\nSignal level\t\t= " + str(signal)
		
		
		# TRIGGER
		action += ' id='+str(sensor_id)
		key = sensor_id+packettype

		if key in current_sensor_data and 'updateTime' in current_sensor_data[key] : 
			action += ' time_between_message='+str(unixtime_utc - current_sensor_data[key]['updateTime'])
			decode_string += "\nTime between message\t= " + str(unixtime_utc - current_sensor_data[key]['updateTime'])


		if not config.process_repeat_message and key in current_sensor_data and config.repeat_message_time > (unixtime_utc - current_sensor_data[key]['sendTime']):
			if current_sensor_data[key]['uv'] <> uv:
				data_action += ' uv='+str(uv)
			if current_sensor_data[key]['temperature'] <> temperature and subtype == '03':
				data_action += ' temperature='+str(temperature)
		else:
			data_action += ' uv='+str(uv)
			if subtype == '03':
				data_action += ' temperature='+str(temperature)
		
		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)

		if key in current_sensor_data and 'sendTime' in current_sensor_data[key] :	
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'temperature' : temperature,'uv' : uv, 'updateTime' : unixtime_utc, 'sendTime' : current_sensor_data[key]['sendTime']}
		else :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'temperature' : temperature,'uv' : uv, 'updateTime' : unixtime_utc}

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'temperature' : temperature,'uv' : uv, 'updateTime' : unixtime_utc, 'sendTime' : unixtime_utc}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
	
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")

	# ---------------------------------------
	# 0x58 Date/Time sensor
	# ---------------------------------------
	if packettype == '58':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		date_yy = int(ByteToHex(message[6]), 16)
		date_mm = int(ByteToHex(message[7]), 16)
		date_dd = int(ByteToHex(message[8]), 16)
		date_string = "20%s-%s-%s" % (str(date_yy).zfill(2), str(date_mm).zfill(2), str(date_dd).zfill(2))
		date_dow = int(ByteToHex(message[9]), 16)
		time_hr = int(ByteToHex(message[10]), 16)
		time_min = int(ByteToHex(message[11]), 16)
		time_sec = int(ByteToHex(message[12]), 16)
		time_string = "%s:%s:%s" % (str(time_hr), str(time_min), str(time_sec))
		datetime_string = "%s %s" % (str(date_string), str(time_string))
		logger.debug("DateTime: %s" % str(datetime_string))
		signal = rfxdecode.decodeSignal(message[13])
		battery = rfxdecode.decodeBattery(message[13])
			
		decode_string +="\nSubtype\t\t\t= %s" % str(rfx.rfx_subtype_58[subtype])
		decode_string +="\nSeqnbr\t\t\t= %s" % str(seqnbr)
		decode_string +="\nId\t\t\t= %s" % str(sensor_id)
		decode_string +="\nTime\t\t\t= %s" % str(time_string)
		decode_string +="\nDate (yy-mm-dd)\t\t= %s" % str(date_string)
		decode_string +="\nDay of week (1-7)\t= %s" % str(date_dow)
		decode_string +="\nBattery\t\t\t= %s" % str(battery)
		decode_string +="\nSignal level\t\t= %s" % str(signal)
		
		# TRIGGER
		action += ' id='+str(sensor_id)
		data_action += ' date='+str(date_string)
		data_action += ' time='+str(time_string)
		data_action += ' dow='+str(date_dow)

		key = sensor_id+packettype

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
	
	# ---------------------------------------
	# 0x59 Current Sensor
	# ---------------------------------------
	if packettype == '59':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
	
		# DATA
		sensor_id = id1 + id2
		count = int(ByteToHex(message[6]),16)
		channel1 = (int(ByteToHex(message[7]),16) * 0x100 + int(ByteToHex(message[8]),16)) * 0.1
		channel2 = (int(ByteToHex(message[9]),16) * 0x100 + int(ByteToHex(message[10]),16)) * 0.1
		channel3 = (int(ByteToHex(message[11]),16) * 0x100 + int(ByteToHex(message[12]),16)) * 0.1
		total = float ((int(ByteToHex(message[7]), 16) * 0x10000000000 + int(ByteToHex(message[8]), 16) * 0x100000000 +int(ByteToHex(message[9]), 16) * 0x1000000 + int(ByteToHex(message[10]), 16) * 0x10000 + int(ByteToHex(message[11]), 16) * 0x100 + int(ByteToHex(message[12]), 16) ) / 230)
		signal = rfxdecode.decodeSignal(message[13])
		battery = rfxdecode.decodeBattery(message[13])
	
		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_5A[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		decode_string += "\nCounter\t\t\t= " + str(count)
		decode_string += "\nChannel 1\t\t= " + str(channel1) + "A"
		decode_string += "\nChannel 2\t\t= " + str(channel2) + "A"
		decode_string += "\nChannel 3\t\t= " + str(channel3) + "A"
		decode_string += "\nBattery\t\t\t= " + str(battery)
		decode_string += "\nSignal level\t\t= " + str(signal)
		
		# TRIGGER
		action += ' id='+str(sensor_id)
		key = sensor_id+packettype

		if key in current_sensor_data and 'updateTime' in current_sensor_data[key] : 
			action += ' time_between_message='+str(unixtime_utc - current_sensor_data[key]['updateTime'])
			decode_string += "\nTime between message\t= " + str(unixtime_utc - current_sensor_data[key]['updateTime'])

		if not config.process_repeat_message and key in current_sensor_data and config.repeat_message_time > (unixtime_utc - current_sensor_data[key]['sendTime']):
			if current_sensor_data[key]['counter'] <> count:
				data_action += ' counter='+str(count)
			if current_sensor_data[key]['channel1'] <> channel1:
				data_action += ' channel1='+str(channel1)
			if current_sensor_data[key]['channel2'] <> channel2:
				data_action += ' channel2='+str(channel2)
			if current_sensor_data[key]['channel3'] <> channel3:
				data_action += ' channel3='+str(channel3)
			if current_sensor_data[key]['total'] <> total:
				data_action += ' total='+str(total)
		else:
			data_action += ' counter='+str(count)
			data_action += ' channel1='+str(channel1)
			data_action += ' channel2='+str(channel2)
			data_action += ' channel3='+str(channel3)
			data_action += ' total='+str(total)

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)

		if key in current_sensor_data and 'sendTime' in current_sensor_data[key] :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'counter' : count,'channel1' : channel1,'channel2' : channel2,'channel3' : total,'total' : channel2, 'updateTime' : unixtime_utc, 'sendTime' : current_sensor_data[key]['sendTime']}
		else :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'counter' : count,'channel1' : channel1,'channel2' : channel2,'channel3' : total,'total' : channel2, 'updateTime' : unixtime_utc}

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'counter' : count,'channel1' : channel1,'channel2' : channel2,'channel3' : total,'total' : channel2, 'updateTime' : unixtime_utc, 'sendTime' : unixtime_utc}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")

	# ---------------------------------------
	# 0x5A Energy sensor
	# Credit: Jean-Michel ROY
	# ---------------------------------------
	if packettype == '5A':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		signal = rfxdecode.decodeSignal(message[17])
		count = int(ByteToHex(message[6]), 16)
		battery = rfxdecode.decodeBattery(message[17])
		instant = int(ByteToHex(message[7]), 16) * 0x1000000 + int(ByteToHex(message[8]), 16) * 0x10000 + int(ByteToHex(message[9]), 16) * 0x100  + int(ByteToHex(message[10]), 16)
		usage = int ((int(ByteToHex(message[11]), 16) * 0x10000000000 + int(ByteToHex(message[12]), 16) * 0x100000000 +int(ByteToHex(message[13]), 16) * 0x1000000 + int(ByteToHex(message[14]), 16) * 0x10000 + int(ByteToHex(message[15]), 16) * 0x100 + int(ByteToHex(message[16]), 16) ) / 230)

		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_5A[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		decode_string += "\nCount\t\t\t= " + str(count)
		decode_string += "\nInstant usage\t\t= " + str(instant) + " Watt"
		decode_string += "\nTotal usage\t\t= " + str(usage) + " Wh"
		decode_string += "\nBattery\t\t\t= " + str(battery)
		decode_string += "\nSignal level\t\t= " + str(signal)
		
		# TRIGGER
		action += ' id='+str(sensor_id)
		key = sensor_id+packettype

		if key in current_sensor_data and 'updateTime' in current_sensor_data[key] : 
			action += ' time_between_message='+str(unixtime_utc - current_sensor_data[key]['updateTime'])
			decode_string += "\nTime between message\t= " + str(unixtime_utc - current_sensor_data[key]['updateTime'])
		
		if not config.process_repeat_message and key in current_sensor_data and config.repeat_message_time > (unixtime_utc - current_sensor_data[key]['sendTime']):
			if current_sensor_data[key]['count'] <> count:
				data_action += ' count='+str(count)
			if current_sensor_data[key]['instant'] <> instant:
				data_action += ' instant='+str(instant)
			if current_sensor_data[key]['total'] <> usage and usage <> 0:
				data_action += ' total='+str(usage)
		else:
			data_action += ' count='+str(count)
			data_action += ' instant='+str(instant)
			if usage <> 0:
				data_action += ' total='+str(usage)

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)		

		if key in current_sensor_data and 'sendTime' in current_sensor_data[key] :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'total' : usage,'instant' : instant,'count' : count, 'updateTime' : unixtime_utc, 'sendTime' : current_sensor_data[key]['sendTime']}
		else :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'total' : usage,'instant' : instant,'count' : count, 'updateTime' : unixtime_utc}

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'total' : usage,'instant' : instant,'count' : count, 'updateTime' : unixtime_utc, 'sendTime' : unixtime_utc}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x5B Current Sensor
	# ---------------------------------------
	if packettype == '5B':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		count = int(ByteToHex(message[6]),16)
		channel1 = (int(ByteToHex(message[7]),16) * 0x100 + int(ByteToHex(message[8]),16)) * 0.1
		channel2 = (int(ByteToHex(message[9]),16) * 0x100 + int(ByteToHex(message[10]),16)) * 0.1
		channel3 = (int(ByteToHex(message[11]),16) * 0x100 + int(ByteToHex(message[12]),16)) * 0.1
		power1 = int((int(ByteToHex(message[7]),16) * 0x100 + int(ByteToHex(message[8]),16)) * 230) * 0.1
		power2 = int((int(ByteToHex(message[9]),16) * 0x100 + int(ByteToHex(message[10]),16)) * 230) * 0.1
		power3 = int((int(ByteToHex(message[11]),16) * 0x100 + int(ByteToHex(message[12]),16)) * 230) * 0.1
		total = float ((int(ByteToHex(message[13]), 16) * 0x10000000000 + int(ByteToHex(message[14]), 16) * 0x100000000 +int(ByteToHex(message[15]), 16) * 0x1000000 + int(ByteToHex(message[16]), 16) * 0x10000 + int(ByteToHex(message[17]), 16) * 0x100 + int(ByteToHex(message[18]), 16) ) / 230)
		totalW = int((int(ByteToHex(message[7]),16) * 0x100 + int(ByteToHex(message[8]),16) + int(ByteToHex(message[9]),16) * 0x100 + int(ByteToHex(message[10]),16) + int(ByteToHex(message[11]),16) * 0x100 + int(ByteToHex(message[12]),16)) * 230) * 0.1
		signal = rfxdecode.decodeSignal(message[19])
		battery = rfxdecode.decodeBattery(message[19])
		
		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_5B[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		decode_string += "\nCounter\t\t\t= " + str(count)
		decode_string += "\nChannel 1\t\t= " + str(channel1) + "A"
		decode_string += "\nChannel 2\t\t= " + str(channel2) + "A"
		decode_string += "\nChannel 3\t\t= " + str(channel3) + "A"
		if total <> 0:
			decode_string +="\nTotal\t\t\t= %s Wh" % str(round(total,1))
		decode_string += "\nBattery\t\t\t= " + str(battery)
		decode_string += "\nSignal level\t\t= " + str(signal)
		
		# TRIGGER
		action += ' id='+str(sensor_id)
		key = sensor_id+packettype

		if key in current_sensor_data and 'updateTime' in current_sensor_data[key] : 
			action += ' time_between_message='+str(unixtime_utc - current_sensor_data[key]['updateTime'])
			decode_string += "\nTime between message\t= " + str(unixtime_utc - current_sensor_data[key]['updateTime'])

		if not config.process_repeat_message and key in current_sensor_data and config.repeat_message_time > (unixtime_utc - current_sensor_data[key]['sendTime']):
			if current_sensor_data[key]['counter'] <> count:
				data_action += ' counter='+str(count)
			if current_sensor_data[key]['channel1'] <> channel1:
				data_action += ' channel1='+str(channel1)
			if current_sensor_data[key]['channel2'] <> channel2:
				data_action += ' channel2='+str(channel2)
			if current_sensor_data[key]['channel3'] <> channel3:
				data_action += ' channel3='+str(channel3)
			if current_sensor_data[key]['power1'] <> power1:
				data_action += ' power1='+str(power1)
			if current_sensor_data[key]['power2'] <> power2:
				data_action += ' power2='+str(power2)
			if current_sensor_data[key]['power3'] <> power3:
				data_action += ' power3='+str(power3)
			if current_sensor_data[key]['total'] <> total and total <> 0:
				data_action += ' total='+str(total)
			if current_sensor_data[key]['totalW'] <> totalW and totalW <> 0:
				data_action += ' totalW='+str(totalW)
		else:
			data_action += ' counter='+str(count)
			data_action += ' channel1='+str(channel1)
			data_action += ' channel2='+str(channel2)
			data_action += ' channel3='+str(channel3)
			data_action += ' power1='+str(power1)
			data_action += ' power2='+str(power2)
			data_action += ' power3='+str(power3)
			if total <> 0:
				data_action += ' total='+str(total)
			if totalW <> 0:
				data_action += ' totalW='+str(totalW)

		if key in current_sensor_data:
			if current_sensor_data[key]['battery'] <> battery:
				data_action += ' battery='+str(battery)
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)
			data_action += ' battery='+str(battery)

		if key in current_sensor_data and 'sendTime' in current_sensor_data[key] :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'counter' : count,'channel1' : channel1,'channel2' : channel2,'channel3' : channel3,'power1' : power1,'power2' : power2,'power3' : power3,'total' : total,'totalW' : totalW, 'updateTime' : unixtime_utc, 'sendTime' : current_sensor_data[key]['sendTime']}
		else :
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'counter' : count,'channel1' : channel1,'channel2' : channel2,'channel3' : channel3,'power1' : power1,'power2' : power2,'power3' : power3,'total' : total,'totalW' : totalW, 'updateTime' : unixtime_utc}

		if data_action <> "":
			current_sensor_data[key] = {'battery' : battery,'signal' : signal,'counter' : count,'channel1' : channel1,'channel2' : channel2,'channel3' : channel3,'power1' : power1,'power2' : power2,'power3' : power3,'total' : total,'totalW' : totalW, 'updateTime' : unixtime_utc, 'sendTime' : unixtime_utc}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
	
	# ---------------------------------------
	# 0x5C Power Sensors
	# ---------------------------------------
	if packettype == '5C':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		voltage = int(ByteToHex(message[6]),16)
		current = (int(ByteToHex(message[7]),16) * 0x100 + int(ByteToHex(message[8]),16)) * 0.01
		power = (int(ByteToHex(message[9]),16) * 0x100 + int(ByteToHex(message[10]),16)) * 0.1
		energy = (int(ByteToHex(message[11]),16) * 0x100 + int(ByteToHex(message[12]),16)) * 0.01
		powerfactor = (int(ByteToHex(message[13]), 16)) * 0.01
		freq = int(ByteToHex(message[14]), 16)
		signal = rfxdecode.decodeSignal(message[15])
		
		decode_string +="\nSubtype\t\t\t= %s" % str(rfx.rfx_subtype_5C[subtype])
		decode_string +="\nSeqnbr\t\t\t= %s" % str(seqnbr)
		decode_string +="\nId\t\t\t= %s" % str(sensor_id)
		decode_string +="\nVoltage\t\t\t= %s Volt" % (str(voltage))
		decode_string +="\nCurrent\t\t\t= %s Ampere" % str(current)
		decode_string +="\nInstant power\t\t= %s Watt" % str(power)
		decode_string +="\nTotal usage\t\t= %s kWh" % str(energy)
		decode_string +="\nPower factor\t\t= %s " % str(powerfactor)
		decode_string +="\nFrequency\t\t= %s Hz" % str(freq)
		decode_string +="\nSignal level\t\t= %s" % str(signal)
			
		# TRIGGER
		action += ' id='+str(sensor_id)
		data_action += ' voltage='+str(voltage)
		data_action += ' current='+str(current)
		data_action += ' instantpower='+str(instantpower)
		data_action += ' totalusage='+str(totalusage)
		data_action += ' powerfactor='+str(powerfactor)
		data_action += ' frequency='+str(frequency)
		
		key = sensor_id+packettype
		if key in current_sensor_data:
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)

		if data_action <> "":
			current_sensor_data[key] = {'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
	
	# ---------------------------------------
	# 0x70 RFXsensor
	# ---------------------------------------
	if packettype == '70':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		
		# DATA
		if subtype == '00':
			temperature = float(rfxdecode.decodeTemperature(message[5], message[6]))
			temperature = temperature * 0.1
		else:
			temperature = 0
		if subtype == '01' or subtype == '02':
			voltage_hi = int(ByteToHex(message[5]), 16) * 256
			voltage_lo = int(ByteToHex(message[6]), 16)
			voltage = voltage_hi + voltage_lo
		else:
			voltage = 0
		signal = rfxdecode.decodeSignal(message[7])
		
		if subtype == '03':
			sensor_message = rfx.rfx_subtype_70_msg03[message[6]]
		
		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_70[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + id1
	
		if subtype == '00':
			decode_string += "\nTemperature\t\t= " + str(temperature) + " C"
		
		if subtype == '01' or subtype == '02':
			decode_string += "\nVoltage\t\t\t= " + str(voltage) + " mV"
		
		if subtype == '03':
			decode_string += "\nMessage\t\t\t= " + sensor_message
		
		decode_string += "\nSignal level\t\t= " + str(signal)
			
	
		
		# TRIGGER
		action += ' id='+str(id1)
		if subtype == '00':
			data_action += ' temperature='+str(temperature)

		if subtype == '01' or subtype == '02':
			data_action += ' voltage='+str(voltage)
		
		if subtype == '03':
			data_action += ' message='+str(sensor_message)

		key = sensor_id+packettype
		if key in current_sensor_data:
			if current_sensor_data[key]['signal'] <> signal:
				data_action += ' signal='+str(signal)
		else :
			data_action += ' signal='+str(signal)

		if data_action <> "":
			current_sensor_data[key] = {'signal' : signal}
			command = Command(action+data_action)
			command.run(timeout=config.trigger_timeout)

		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
		
	# ---------------------------------------
	# 0x71 RFXmeter
	# ---------------------------------------
	if packettype == '71':
		logger.debug("Decode packetType 0x" + str(packettype) + " - Start")
		
		decoded = True
		
		# DATA
		sensor_id = id1 + id2
		sensor_power = ''
		
		try:
			sensor_power = rfxdecode.decodePower(message[7], message[8], message[9])
		except Exception, e:
			logger.error("Exception: %s" % str(e))
		
		decode_string += "\nSubtype\t\t\t= " + rfx.rfx_subtype_71[subtype]
		decode_string += "\nSeqnbr\t\t\t= " + seqnbr
		decode_string += "\nId\t\t\t= " + sensor_id
		decode_string += "\nPower\t\t\t= " + str(sensor_power)
			
		# TRIGGER
		action += ' id='+str(sensor_id)
		data_action += ' power='+str(sensor_power)
		command = Command(action+data_action)
		command.run(timeout=config.trigger_timeout)
		
		logger.debug("Decode packetType 0x" + str(packettype) + " - End")
	
	# ---------------------------------------
	# Not decoded message
	# ---------------------------------------
	
	# The packet is not decoded, then print it on the screen
	if decoded == False:
		logger.error("Message not decoded. Line: " + _line())
		logger.error("Message: " + ByteToHex(message))
		print timestamp + " " + ByteToHex(message)
		print "RFXCMD cannot decode message, see http://code.google.com/p/rfxcmd/wiki/ for more information."
		if config.log_msg == True:
			try:
				data = str(ByteToHex(message))
				data = data.replace(' ', '')
				file = open(config.log_msgfile,"a+")
				file.write("---------------------------------\n")
				file.write(time.strftime("%Y-%m-%d %H:%M:%S")+' Message not decoded  : '+data + "\n")
				file.close()
			except Exception, e:
				logger.error("Error when trying to write message log")
				logger.error("Exception: %s" % str(e))
				pass
	else:
		logger.debug("Decode packetType result : "+decode_string)
		if config.log_msg == True:
			try:
				data = str(ByteToHex(message))
				data = data.replace(' ', '')
				file = open(config.log_msgfile,"a+")
				file.write("---------------------------------\n")
				file.write(time.strftime("%Y-%m-%d %H:%M:%S")+' Message : '+data+decode_string + "\n")
				file.close()
			except Exception, e:
				logger.error("Error when trying to write message log")
				logger.error("Exception: %s" % str(e))
				pass

	# decodePackage END
	return

# ----------------------------------------------------------------------------
	
def read_socket():
	"""
	Check socket for messages
	
	Credit: Olivier Djian
	"""

	global messageQueue
	
	if not messageQueue.empty():
		logger.debug("Message received in socket messageQueue")
		message = stripped(messageQueue.get())
		
		if test_rfx( message ):
			if config.serial_active:
				# Flush buffer
				serial_param.port.flushOutput()
				logger.debug("SerialPort flush output")
				serial_param.port.flushInput()
				logger.debug("SerialPort flush input")

				if config.serial_active:
					logger.debug("Write message to serial port")
					serial_param.port.write( message.decode('hex') )
					logger.debug("Write message ok : "+ ByteToHex( message.decode('hex')))

				try:
					logger.debug("Decode message")
					decodePacket( message.decode('hex') )
				except Exception, e:
					logger.error("Unrecognizable packet. Line: " + _line()+' : '+str(e))
			
		else:
			logger.error("Invalid message from socket. Line: " + _line())

# ----------------------------------------------------------------------------

def test_rfx( message ):
	"""
	Test, filter and verify that the incoming message is valid
	Return true if valid, False if not
	"""

	logger.debug("Test message: " + message)
		
	# Remove all invalid characters
	message = stripped(message)
	
	# Remove any whitespaces
	try:
		message = message.replace(' ', '')
	except Exception:
		logger.debug("Error: Removing white spaces")
		return False
	
	# Test the string if it is hex format
	try:
		int(message,16)
	except Exception:
		logger.debug("Error: Packet not hex format")
		return False
	
	# Check that length is even
	if len(message) % 2:
		logger.debug("Error: Packet length not even")
		return False
	
	# Check that first byte is not 00
	if ByteToHex(message.decode('hex')[0]) == "00":
		logger.debug("Error: Packet first byte is 00")
		return False
	
	# Length more than one byte
	if not len(message.decode('hex')) > 1:
		logger.debug("Error: Packet is not longer than one byte")
		return False
	
	# Check if string is the length that it reports to be
	cmd_len = int( ByteToHex( message.decode('hex')[0]),16 )
	if not len(message.decode('hex')) == (cmd_len + 1):
		logger.debug("Error: Packet length is not valid")
		return False

	return True
			
# ----------------------------------------------------------------------------

def send_rfx( message ):
	"""
	Decode and send raw message to RFX device
	"""		
	try:
		decodePacket( message )
	except Exception,e :
		print("Error: unrecognizable packet : "+str(e))
	
	serial_param.port.write( message )
	time.sleep(1)

# ----------------------------------------------------------------------------

def read_rfx():
	"""
	Read message from RFXtrx and decode the decode the message
	"""
	message = None
	byte = None
	
	try:
		
		try:
			if serial_param.port.inWaiting() != 0:
				timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
				logger.debug("Timestamp: " + timestamp)
				logger.debug("SerWaiting: " + str(serial_param.port.inWaiting()))
				byte = serial_param.port.read()
				logger.debug("Byte: " + str(ByteToHex(byte)))
		except IOError, err:
			print("Error: " + str(err))
			logger.error("Serial read error: %s, Line: %s" % (str(err),_line()))
		
		if byte:
			message = byte + readbytes( ord(byte) )
			logger.debug("Message: " + str(ByteToHex(message)))
			
			# First byte indicate length of message, must be other than 00
			if ByteToHex(message[0]) <> "00":
			
				# Verify length
				if (len(message) - 1) == ord(message[0]):
					
					try:
						decodePacket( message )
					except Exception, e:
						logger.error("Error: unrecognizable packet (" + ByteToHex(message) + ") Line: " + _line()+' : '+str(e))
					
					rawcmd = ByteToHex ( message )
					rawcmd = rawcmd.replace(' ', '')
					
					return rawcmd
				
				else:
					logger.error("Error: Incoming packet not valid length. Line: "  + _line())
				
	except OSError, e:
		logger.error("Error in message: " + str(ByteToHex(message)) + " Line: " + _line())
		logger.error("Traceback: " + traceback.format_exc())
		print("------------------------------------------------")
		print("Received\t\t= " + ByteToHex( message ))
		traceback.format_exc()

# ----------------------------------------------------------------------------

def read_config( configFile, configItem):
	"""
	Read item from the configuration file
	"""
	logger.debug('Open configuration file')
	logger.debug('File: ' + configFile)
	xmlData = ""
	if os.path.exists( configFile ):

		#open the xml file for reading:
		f = open( configFile,'r')
		data = f.read()
		f.close()
	
		# xml parse file data
 		logger.debug('Parse config XML data')
		try:
			dom = minidom.parseString(data)
		except:
			print "Error: problem in the config.xml file, cannot process it"
			logger.debug('Error in config.xml file')
			
		# Get config item
	 	logger.debug('Get the configuration item: ' + configItem)
		
		try:
			xmlTag = dom.getElementsByTagName( configItem )[0].toxml()
			logger.debug('Found: ' + xmlTag)
			xmlData = xmlTag.replace('<' + configItem + '>','').replace('</' + configItem + '>','')
			logger.debug('--> ' + xmlData)
		except:
			logger.debug('The item tag not found in the config file')
			
 		logger.debug('Return')
 		
 	else:
 		logger.error("Error: Config file does not exists. Line: " + _line())

	return xmlData

# ----------------------------------------------------------------------------

def print_version():
	"""
	Print RFXCMD version, build and date
	"""
	logger.debug("print_version")
 	print "RFXCMD Version: " + __version__
 	print __date__.replace('$', '')
 	logger.debug("Exit 0")
 	sys.exit(0)

# ----------------------------------------------------------------------------

def check_pythonversion():
	"""
	Check python version
	"""
	if sys.hexversion < 0x02060000:
		print "Error: Your Python need to be 2.6 or newer, please upgrade."
		sys.exit(1)

# ----------------------------------------------------------------------------

def option_simulate(indata):
	"""
	Simulate incoming packet, decode and process
	"""

	# Remove all spaces
	for x in string.whitespace:
		indata = indata.replace(x,"")
	
	# Cut into hex chunks
	try:
		message = indata.decode("hex")
	except:
		logger.error("Error: the input data is not valid. Line: " + _line())
		print "Error: the input data is not valid"
		sys.exit(1)
	
	# Verify that the incoming value is hex
	try:
		hexval = int(indata, 16)
	except:
		logger.error("Error: the input data is invalid hex value. Line: " + _line())
		print "Error: the input data is invalid hex value"
		sys.exit(1)
				
	# Decode it
	try:
		decodePacket( message )
	except Exception as err:
		logger.error("Error: unrecognizable packet (" + ByteToHex(message) + ") Line: " + _line())
		logger.error("Error: %s" %err)
		print "Error: unrecognizable packet"
		
	logger.debug('Exit 0')
	sys.exit(0)

# ----------------------------------------------------------------------------

def option_listen():
	"""
	Listen to RFXtrx device and process data, exit with CTRL+C
	"""
	logger.debug("Start listening...")
	
	if config.serial_active:
		logger.debug("Open serial port")
		open_serialport()

	if config.socketserver:
		try:
			serversocket = RFXcmdSocketAdapter(config.sockethost,int(config.socketport))
		except Exception as err:
			logger.error("Error starting socket server. Line: " + _line())
			logger.error("Error: %s" % str(err))
			print "Error: can not start server socket, another instance already running?"
			exit(1)
		if serversocket.netAdapterRegistered:
			logger.debug("Socket interface started")
		else:
			logger.debug("Cannot start socket interface")

	if config.serial_active:
		# Flush buffer
		logger.debug("Serialport flush output")
		serial_param.port.flushOutput()
		logger.debug("Serialport flush input")
		serial_param.port.flushInput()

		# Send RESET
		logger.debug("Send rfxcmd_reset (" + rfxcmd.reset + ")")
		serial_param.port.write( rfxcmd.reset.decode('hex') )
		logger.debug("Sleep 1 sec")
		time.sleep(1)
	
		# Flush buffer
		logger.debug("Serialport flush output")
		serial_param.port.flushOutput()
		logger.debug("Serialport flush input")
		serial_param.port.flushInput()

		# Send STATUS
		logger.debug("Send rfxcmd_status (" + rfxcmd.status + ")")
		serial_param.port.write( rfxcmd.status.decode('hex') )
		logger.debug("Sleep 1 sec")
		time.sleep(1)
		
		# If active (autostart)
		if config.protocol_startup:
			logger.debug("Protocol AutoStart activated")
			try:
				pMessage = protocol.set_protocolfile(config.protocol_file)
				logger.debug("Send set protocol message (" + pMessage + ")")
				serial_param.port.write( pMessage.decode('hex') )
				logger.debug("Sleep 1 sec")
				time.sleep(1)
			except Exception as err:
				logger.error("Could not create protocol message")
				pass
		
	try:
		while 1:
			# Let it breath
			# Without this sleep it will cause 100% CPU in windows
			time.sleep(0.05)
			
			if config.serial_active:
				# Read serial port
				if config.process_rfxmsg == True:
					rawcmd = read_rfx()
					if rawcmd:
						logger.debug("Processed: " + str(rawcmd))
			
			# Read socket
			if config.socketserver:
				read_socket()
			
	except KeyboardInterrupt:
		logger.debug("Received keyboard interrupt")
		logger.debug("Close server socket")
		serversocket.netAdapter.shutdown()
		
		if config.serial_active:
			logger.debug("Close serial port")
			close_serialport()
		
		print("\nExit...")
		pass

# ----------------------------------------------------------------------------

def option_getstatus():
	"""
	Get status from RFXtrx device and print on screen
	"""
	
	# Flush buffer
	serial_param.port.flushOutput()
	serial_param.port.flushInput()

	# Send RESET
	serial_param.port.write(rfxcmd.reset.decode('hex'))
	time.sleep(1)

	# Flush buffer
	serial_param.port.flushOutput()
	serial_param.port.flushInput()

	# Send STATUS
	send_rfx(rfxcmd.status.decode('hex'))
	time.sleep(1)
	read_rfx()

# ----------------------------------------------------------------------------

def option_send():
	"""
	Send command to RFX device
	
	"""
	
	logger.debug("Send message to RFX device")

	# Open serial port
	logger.debug("Open serial port")
	open_serialport()

	# Remove any whitespaces	
	cmdarg.rawcmd = cmdarg.rawcmd.replace(' ', '')
	logger.debug("Message: " + cmdarg.rawcmd)

	# Test the string if it is hex format
	try:
		int(cmdarg.rawcmd,16)
	except ValueError:
		print "Error: invalid rawcmd, not hex format"
		sys.exit(1)		
	
	# Check that first byte is not 00
	if ByteToHex(cmdarg.rawcmd.decode('hex')[0]) == "00":
		print "Error: invalid rawcmd, first byte is zero"
		sys.exit(1)
	
	# Check if string is the length that it reports to be
	cmd_len = int( ByteToHex(cmdarg.rawcmd.decode('hex')[0]),16 )
	if not len(cmdarg.rawcmd.decode('hex')) == (cmd_len + 1):
		print "Error: invalid rawcmd, invalid length"
		sys.exit(1)

	# Flush buffer
	logger.debug("Serialport flush output")
	serial_param.port.flushOutput()
	logger.debug("Serialport flush input")
	serial_param.port.flushInput()

	# Send RESET
	logger.debug("Send RFX reset")
	serial_param.port.write( rfxcmd.reset.decode('hex') )
	time.sleep(1)

	# Flush buffer
	logger.debug("Serialport flush output")
	serial_param.port.flushOutput()
	logger.debug("Serialport flush input")
	serial_param.port.flushInput()

	if cmdarg.rawcmd:
		try:
			decodePacket( cmdarg.rawcmd.decode('hex') )
		except Exception, e:
			print "Error: unrecognizable packet : "+str(e)

		logger.debug("Send message")
		serial_param.port.write( cmdarg.rawcmd.decode('hex') )
		time.sleep(1)
		logger.debug("Read response")
		read_rfx()

	logger.debug("Close serial port")
	close_serialport()

# ----------------------------------------------------------------------------

def read_configfile():
	"""
	Read items from the configuration file
	"""
	if os.path.exists( cmdarg.configfile ):

		# ----------------------
		# Serial device
		if (read_config(cmdarg.configfile, "serial_active") == "yes"):
			config.serial_active = True
		else:
			config.serial_active = False
		config.serial_device = read_config( cmdarg.configfile, "serial_device")
		if config.serial_device == 'auto':
			config.serial_device = find_tty_usb('0403','6001')
		config.serial_rate = read_config( cmdarg.configfile, "serial_rate")
		config.serial_timeout = read_config( cmdarg.configfile, "serial_timeout")

		logger.debug("Serial device: " + str(config.serial_device))
		logger.debug("Serial rate: " + str(config.serial_rate))
		logger.debug("Serial timeout: " + str(config.serial_timeout))

		config.process_rfxmsg = True
		config.socketserver = True
		
		# ----------------------
		# TRIGGER
		config.trigger = read_config( cmdarg.configfile, "trigger").replace('&quot;', '"').replace('&amp;', '&')
		config.trigger_timeout = read_config( cmdarg.configfile, "trigger_timeout")

		# ----------------------
		config.sockethost = read_config( cmdarg.configfile, "sockethost")
		config.socketport = read_config( cmdarg.configfile, "socketport")
		logger.debug("SocketServer: " + str(config.socketserver))
		logger.debug("SocketHost: " + str(config.sockethost))
		logger.debug("SocketPort: " + str(config.socketport))

		# -----------------------
		# DAEMON
		if (read_config(cmdarg.configfile, "daemon_active") == "yes"):
			config.daemon_active = True
		else:
			config.daemon_active = False
		config.daemon_pidfile = read_config( cmdarg.configfile, "daemon_pidfile")
		logger.debug("Daemon_active: " + str(config.daemon_active))
		logger.debug("Daemon_pidfile: " + str(config.daemon_pidfile))

		# ------------------------
		# BAROMETRIC
		config.barometric = read_config(cmdarg.configfile, "barometric")
		
		# ------------------------
		# LOG MESSAGES
		if (read_config(cmdarg.configfile, "log_msg") == "yes"):
			config.log_msg = True
		else:
			config.log_msg = False
		config.log_msgfile = read_config(cmdarg.configfile, "log_msgfile")

		# ------------------------
		# Process repaet message
		if (read_config(cmdarg.configfile, "process_repeat_message") == "yes"):
			config.process_repeat_message = True
		else:
			config.process_repeat_message = False

		config.repeat_message_time = int(read_config(cmdarg.configfile, "repeat_message_time"))
		
		# ------------------------
		# PROTOCOLS
		if (read_config(cmdarg.configfile, "protocol_startup") == "yes"):
			config.protocol_startup = True
		else:
			config.protocol_startup = False
		config.protocol_file = read_config(cmdarg.configfile, "protocol_file")
		
	else:
		# config file not found, set default values
		print "Error: Configuration file not found (" + cmdarg.configfile + ")"
		logger.error("Error: Configuration file not found (" + cmdarg.configfile + ") Line: " + _line())

# ----------------------------------------------------------------------------

def open_serialport():
	"""
	Open serial port for communication to the RFXtrx device.
	"""

	# Check that serial module is loaded
	try:
		logger.debug("Serial extension version: " + serial.VERSION)
	except:
		print "Error: You need to install Serial extension for Python"
		logger.debug("Error: Serial extension for Python could not be loaded")
		logger.debug("Exit 1")
		sys.exit(1)

	# Check for serial device
	if config.device:
		logger.debug("Device: " + config.device)
	else:
		logger.error("Device name missing. Line: " + _line())
		print "Serial device is missing"
		logger.debug("Exit 1")
		sys.exit(1)

	# Open serial port
	logger.debug("Open Serialport")
	try:  
		serial_param.port = serial.Serial(config.device, serial_param.rate, timeout=serial_param.timeout)
	except serial.SerialException, e:
		logger.error("Error: Failed to connect on device " + config.device + " Line: " + _line())
		print "Error: Failed to connect on device " + config.device
		print "Error: " + str(e)
		logger.debug("Exit 1")
		sys.exit(1)

	if not serial_param.port.isOpen():
		serial_param.port.open()

# ----------------------------------------------------------------------------

def close_serialport():
	"""
	Close serial port.
	"""

	logger.debug("Close serial port")
	try:
		serial_param.port.close()
		logger.debug("Serial port closed")
	except:
		logger.error("Failed to close the serial port (" + device + ") Line: " + _line())
		print "Error: Failed to close the port " + device
		logger.debug("Exit 1")
		sys.exit(1)

# ----------------------------------------------------------------------------

def find_tty_usb(idVendor, idProduct):
    """find_tty_usb('067b', '2302') -> '/dev/ttyUSB0'"""
    # Note: if searching for a lot of pairs, it would be much faster to search
    # for the enitre lot at once instead of going over all the usb devices
    # each time.
    for dnbase in os.listdir('/sys/bus/usb/devices'):
        dn = join('/sys/bus/usb/devices', dnbase)
        if not os.path.exists(join(dn, 'idVendor')):
            continue
        idv = open(join(dn, 'idVendor')).read().strip()
        if idv != idVendor:
            continue
        idp = open(join(dn, 'idProduct')).read().strip()
        if idp != idProduct:
            continue
        for subdir in os.listdir(dn):
            if subdir.startswith(dnbase+':'):
                for subsubdir in os.listdir(join(dn, subdir)):
                    if subsubdir.startswith('ttyUSB'):
                        return join('/dev', subsubdir)

# ----------------------------------------------------------------------------

def logger_init(configfile, name, debug):
	"""

	Init loghandler and logging
	
	Input: 
	
		- configfile = location of the config.xml
		- name	= name
		- debug = True will send log to stdout, False to file
		
	Output:
	
		- Returns logger handler
	
	"""
	program_path = os.path.dirname(os.path.realpath(__file__))
	dom = None
	
	if os.path.exists( os.path.join(program_path, "config.xml") ):

		# Read config file
		f = open(os.path.join(program_path, "config.xml"),'r')
		data = f.read()
		f.close()

		try:
			dom = minidom.parseString(data)
		except:
			print "Error: problem in the config.xml file, cannot process it"

		if dom:
		
			# Get loglevel from config file
			try:
				xmlTag = dom.getElementsByTagName( 'loglevel' )[0].toxml()
				loglevel = xmlTag.replace('<loglevel>','').replace('</loglevel>','')
			except:
				loglevel = "INFO"

			# Get logfile from config file
			try:
				xmlTag = dom.getElementsByTagName( 'logfile' )[0].toxml()
				logfile = xmlTag.replace('<logfile>','').replace('</logfile>','')
			except:
				logfile = os.path.join(program_path, "rfxcmd.log")
			
			loglevel = loglevel.upper()
			
			#formatter = logging.Formatter(fmt='%(asctime)s - %(levelname)s - %(module)s - %(message)s')
			formatter = logging.Formatter('%(asctime)s - %(threadName)s - %(module)s:%(lineno)d - %(levelname)s - %(message)s')
			
			if debug:
				loglevel = "DEBUG"
				handler = logging.StreamHandler()
			else:
				handler = logging.FileHandler(logfile)
							
			handler.setFormatter(formatter)
			
			logger = logging.getLogger(name)
			logger.setLevel(logging.getLevelName(loglevel))
			logger.addHandler(handler)
			
			return logger

# ----------------------------------------------------------------------------

def main():

	global logger

	# Get directory of the rfxcmd script
	config.program_path = os.path.dirname(os.path.realpath(__file__))

	parser = OptionParser()
	parser.add_option("-d", "--device", action="store", type="string", dest="device", help="The serial device of the RFXCOM, example /dev/ttyUSB0")
	parser.add_option("-l", "--listen", action="store_true", dest="listen", help="Listen for messages from RFX device")
	parser.add_option("-x", "--simulate", action="store", type="string", dest="simulate", help="Simulate one incoming data message")
	parser.add_option("-s", "--sendmsg", action="store", type="string", dest="sendmsg", help="Send one message to RFX device")
	parser.add_option("-f", "--rfxstatus", action="store_true", dest="rfxstatus", help="Get RFX device status")
	parser.add_option("-o", "--config", action="store", type="string", dest="config", help="Specify the configuration file")
	parser.add_option("-v", "--verbose", action="store_true", dest="verbose", default=False, help="Output all messages to stdout")
	parser.add_option("-V", "--version", action="store_true", dest="version", help="Print rfxcmd version information")
	parser.add_option("-D", "--debug", action="store_true", dest="debug", default=False, help="Debug printout on stdout")
	parser.add_option("--listprotocol", action="store_true", dest="listprotocol", default=False, help="List protocol settings")
	(options, args) = parser.parse_args()

	# ----------------------------------------------------------
	# VERSION PRINT
	if options.version:
		print_version()

	# ----------------------------------------------------------
	# CONFIG FILE
	if options.config:
		cmdarg.configfile = options.config
	else:
		cmdarg.configfile = os.path.join(config.program_path, "config.xml")

	# ----------------------------------------------------------
	# LOGHANDLER
	if options.debug:
		logger = logger_init(cmdarg.configfile,'rfxcmd', True)
	else:
		logger = logger_init(cmdarg.configfile,'rfxcmd', False)
	
	logger.debug("Python version: %s.%s.%s" % sys.version_info[:3])
	logger.debug("RFXCMD Version: " + __version__)
	logger.debug(__date__.replace('$', ''))

	# ----------------------------------------------------------
	# PROCESS CONFIG.XML
	logger.debug("Configfile: " + cmdarg.configfile)
	logger.debug("Read configuration file")
	read_configfile()

	# ----------------------------------------------------------
	
	
	# ----------------------------------------------------------
	# Print protocol list
	if options.listprotocol:
		logger.debug("List protocol file to screen")
		protocol.print_protocolfile(config.protocol_file)
	
	# ----------------------------------------------------------
	# SERIAL
	if options.device:
		config.device = options.device
	elif config.serial_device:
		config.device = config.serial_device
	else:
		config.device = None

	# ----------------------------------------------------------
	# DAEMON
	if config.daemon_active and options.listen:
		logger.debug("Daemon")
		logger.debug("Check PID file")
		
		if config.daemon_pidfile:
			cmdarg.pidfile = config.daemon_pidfile
			cmdarg.createpid = True
			logger.debug("PID file '" + cmdarg.pidfile + "'")
		
			if os.path.exists(cmdarg.pidfile):
				print("PID file '" + cmdarg.pidfile + "' already exists. Exiting.")
				logger.debug("PID file '" + cmdarg.pidfile + "' already exists.")
				logger.debug("Exit 1")
				sys.exit(1)
			else:
				logger.debug("PID file does not exists")

		else:
			print("You need to set the --pidfile parameter at the startup")
			logger.error("Command argument --pidfile missing. Line: " + _line())
			logger.debug("Exit 1")
			sys.exit(1)

		logger.debug("Check platform")
		if sys.platform == 'win32':
			print "Daemonize not supported under Windows. Exiting."
			logger.error("Daemonize not supported under Windows. Line: " + _line())
			logger.debug("Exit 1")
			sys.exit(1)
		else:
			logger.debug("Platform: " + sys.platform)
			
			try:
				logger.debug("Write PID file")
				file(cmdarg.pidfile, 'w').write("pid\n")
			except IOError, e:
				logger.error("Line: " + _line())
				logger.error("Unable to write PID file: %s [%d]" % (e.strerror, e.errno))
				raise SystemExit("Unable to write PID file: %s [%d]" % (e.strerror, e.errno))

			logger.debug("Start daemon")
			daemonize()

	# ----------------------------------------------------------
	# SIMULATE
	if options.simulate:
		option_simulate(options.simulate)

	# ----------------------------------------------------------
	# LISTEN
	if options.listen:
		option_listen()

	# ----------------------------------------------------------
	# SEND MESSAGE
	if options.sendmsg:
		cmdarg.rawcmd = options.sendmsg
		option_send()

	# ----------------------------------------------------------
	# GET RFX STATUS
	if options.rfxstatus:
		cmdarg.rawcmd = rfxcmd.status
		option_send()
	
	logger.debug("Exit 0")
	sys.exit(0)
	
# ------------------------------------------------------------------------------

if __name__ == '__main__':

	# Init shutdown handler
	signal.signal(signal.SIGINT, handler)
	signal.signal(signal.SIGTERM, handler)

	# Init objects
	config = config_data()
	cmdarg = cmdarg_data()
	rfx = lib.rfx_sensors.rfx_data()
	rfxcmd = rfxcmd_data()
	serial_param = serial_data()
	current_sensor_data = {}
	# Check python version
	check_pythonversion()
	
	main()

# ------------------------------------------------------------------------------
# END
# ------------------------------------------------------------------------------
