# This file is part of Jeedom.
#
# Jeedom is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
# 
# Jeedom is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
# 
# You should have received a copy of the GNU General Public License
# along with Jeedom. If not, see <http://www.gnu.org/licenses/>.

import logging
import requests
import string
import sys
import os
import time
import datetime
import binascii
import traceback
import subprocess
import threading
from threading import Thread, Event, Timer
import re
import signal
import xml.dom.minidom as minidom
from optparse import OptionParser
import socket
from os.path import join
import serial
import json

try:
	from jeedom.jeedom import *
except ImportError:
	print "Error: importing module jeedom.jeedom"
	sys.exit(1)

try:
	from lib.rfx_sensors import *
except ImportError as err:
	print "Error: importing module lib.rfx_sensors"
	sys.exit(1)

try:
	import lib.rfx_protocols as protocol
except ImportError as err:
	print("Error: %s " % str(err))
	sys.exit(1)
# ----------------------------------------------------------------------------

def decodeTemperature(message_high, message_low):
	temp_high = jeedom_utils.ByteToHex(message_high)
	temp_low = jeedom_utils.ByteToHex(message_low)
	polarity = jeedom_utils.testBit(int(temp_high,16),7)
		
	if polarity == 128:
		polarity_sign = "-"
	else:
		polarity_sign = ""
			
	temp_high = jeedom_utils.clearBit(int(temp_high,16),7)
	temp_high = temp_high << 8
	temperature = (temp_high + int(temp_low,16)) * 0.1
	temperature_str = polarity_sign + str(temperature)

	return temperature_str

# ----------------------------------------------------------------------------

def decodeSignal(message):
	signal = int(jeedom_utils.ByteToHex(message),16) >> 4
	return signal

# ----------------------------------------------------------------------------

def decodeBattery(message):
	battery = int(jeedom_utils.ByteToHex(message),16) & 0xf
	return battery

# ----------------------------------------------------------------------------

def decodePower(message_1, message_2, message_3):
	power_1 = jeedom_utils.ByteToHex(message_1)
	power_2 = jeedom_utils.ByteToHex(message_2)
	power_3 = jeedom_utils.ByteToHex(message_3)
	power_1 = int(power_1,16)
	power_1 = power_1 << 16
	power_2 = int(power_2,16) << 8
	power_3 = int(power_3,16)
	power = ( power_1 + power_2 + power_3)
	power_str = str(power)
	return power_str


def decodePacket(message):
	logging.debug("Decode : " + str(jeedom_utils.ByteToHex(message)))
	if not test_rfxcom( jeedom_utils.ByteToHex(message) ):
		logging.error("The incoming message is invalid (" + jeedom_utils.ByteToHex(message) + ")")
	raw_message = jeedom_utils.ByteToHex(message)
	raw_message = raw_message.replace(' ', '')
	packettype = jeedom_utils.ByteToHex(message[1])
	subtype = 0
	logging.debug("PacketType: %s" % str(packettype))
	if len(message) > 2:
		subtype = jeedom_utils.ByteToHex(message[2])
		logging.debug("SubType: %s" % str(subtype))
	if len(message) > 3:
		seqnbr = jeedom_utils.ByteToHex(message[3])
		logging.debug("SeqNbr: %s" % str(seqnbr))
	if len(message) > 4:
		id1 = jeedom_utils.ByteToHex(message[4])
		logging.debug("Id1: %s" % str(id1))
	if len(message) > 5:
		id2 = jeedom_utils.ByteToHex(message[5])
		logging.debug("Id2: %s" % str(id2))
	# ---------------------------------------
	# Verify correct length on packets
	# ---------------------------------------
	packet_len = {'00' : 14,'01' : 14,'02' : 5,'10' : 8,'11' : 12,'12' : 9,'13' : 10,'14' : 11,'15' : 12,'16' : 8,'17' : 8,'18' : 8,'19' : 10,'1A' : 13,'20' : 9,'28' : 7,'30' : 7,'40' : 10,'41' : 7,'42' : 9,'4E' : 11,'4F' : 11,'50' : 9,'51' : 9,'52' : 11,'53' : 10,'54' : 14,'55' : 12,'56' : 17,'57' : 10,'58' : 14,'59' : 14,'5A' : 18,'5B' : 20,'5C' : 16,'5D' : 9,'70' : 8,'71' : 11,'72' : 10}
	if packettype in packet_len and len(message) <> packet_len[packettype]:
		logging.error("Packet has wrong length, discarding : "+str(len(message))+' <> '+str(packet_len[packettype]))
		return

	action = {'packettype' : str(packettype), 'subtype' : str(subtype)}
	# ---------------------------------------
	# 0x0 - Interface Control
	# ---------------------------------------
	if packettype == '00':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x01 - Interface Message
	# ---------------------------------------
	if packettype == '01':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		data = {
		'packetlen' : jeedom_utils.ByteToHex(message[0]),
		'packettype' : jeedom_utils.ByteToHex(message[1]),
		'subtype' : jeedom_utils.ByteToHex(message[2]),
		'seqnbr' : jeedom_utils.ByteToHex(message[3]),
		'cmnd' : jeedom_utils.ByteToHex(message[4]),
		'msg1' : jeedom_utils.ByteToHex(message[5]),
		'msg2' : jeedom_utils.ByteToHex(message[6]),
		'msg3' : jeedom_utils.ByteToHex(message[7]),
		'msg4' : jeedom_utils.ByteToHex(message[8]),
		'msg5' : jeedom_utils.ByteToHex(message[9]),
		'msg6' : jeedom_utils.ByteToHex(message[10]),
		'msg7' : jeedom_utils.ByteToHex(message[11]),
		'msg8' : jeedom_utils.ByteToHex(message[12]),
		'msg9' : jeedom_utils.ByteToHex(message[13])
		}
		if data['subtype'] == '00':
			logging.debug("Subtype\t\t\t= Interface response")
		else:
			logging.debug("Subtype\t\t\t= Unknown type (" + data['packettype'] + ")")
		logging.debug("Sequence nbr\t\t= " + data['seqnbr'])
		logging.debug("Response on cmnd\t= " + rfx_data.rfx_cmnd[data['cmnd']])
		logging.debug("Transceiver type\t= " + rfx_data.rfx_subtype_01_msg1[data['msg1']])
		logging.debug("Firmware version\t= " + str(int(data['msg2'],16)))
		logging.debug("Protocols:")
		protocol = str(rfx_data.rfx_subtype_01_msg3['128'])
		if jeedom_utils.testBit(int(data['msg3'],16),7) == 128:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg3['64'])
		if jeedom_utils.testBit(int(data['msg3'],16),6) == 64:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg3['32'])
		if jeedom_utils.testBit(int(data['msg3'],16),5) == 32:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg3['16'])
		if jeedom_utils.testBit(int(data['msg3'],16),4) == 16:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg3['8'])
		if jeedom_utils.testBit(int(data['msg3'],16),3) == 8:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg3['4'])
		if jeedom_utils.testBit(int(data['msg3'],16),2) == 4:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg3['2'])
		if jeedom_utils.testBit(int(data['msg3'],16),1) == 2:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg3['1'])
		if jeedom_utils.testBit(int(data['msg3'],16),0) == 1:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg4['128'])
		if jeedom_utils.testBit(int(data['msg4'],16),7) == 128:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg4['64'])
		if jeedom_utils.testBit(int(data['msg4'],16),6) == 64:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg4['32'])
		if jeedom_utils.testBit(int(data['msg4'],16),5) == 32:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg4['16'])
		if jeedom_utils.testBit(int(data['msg4'],16),4) == 16:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg4['8'])
		if jeedom_utils.testBit(int(data['msg4'],16),3) == 8:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg4['4'])
		if jeedom_utils.testBit(int(data['msg4'],16),2) == 4:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg4['2'])
		if jeedom_utils.testBit(int(data['msg4'],16),1) == 2:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg4['1'])
		if jeedom_utils.testBit(int(data['msg4'],16),0) == 1:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg5['128'])
		if jeedom_utils.testBit(int(data['msg5'],16),7) == 128:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg5['64'])
		if jeedom_utils.testBit(int(data['msg5'],16),6) == 64:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg5['32'])
		if jeedom_utils.testBit(int(data['msg5'],16),5) == 32:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg5['16'])
		if jeedom_utils.testBit(int(data['msg5'],16),4) == 16:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg5['8'])
		if jeedom_utils.testBit(int(data['msg5'],16),3) == 8:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg5['4'])
		if jeedom_utils.testBit(int(data['msg5'],16),2) == 4:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg5['2'])
		if jeedom_utils.testBit(int(data['msg5'],16),1) == 2:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		protocol = str(rfx_data.rfx_subtype_01_msg5['1'])
		if jeedom_utils.testBit(int(data['msg5'],16),0) == 1:
			logging.debug("%-25s Enabled" % protocol)
		else:
			logging.debug("%-25s Disabled" % protocol)
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x02 - Receiver/Transmitter Message
	# ---------------------------------------
	if packettype == '02':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		action['message'] = str(rfx_data.rfx_subtype_02_msg1[id1])
		jeedom_com.add_changes('devices::'+str(key),action)
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x03 - Undecoded Message
	# ---------------------------------------
	if packettype == '03':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		action['id'] = str(sensor_id)
		if rfx_data.rfx_subtype_03[subtype] == 'AE' :
			humidity = float(int(jeedom_utils.ByteToHex(message[9]),16) + int(jeedom_utils.ByteToHex(message[8]),16)) / 10
			temperature = float(int(jeedom_utils.ByteToHex(message[10]),16) + int(jeedom_utils.ByteToHex(message[11]),16)) / 10
			action['humidity'] = str(humidity)
			action['temperature'] = str(temperature)
		elif rfx_data.rfx_subtype_03[subtype] == 'Oregon 2' :
			action['temperature'] = str(jeedom_utils.ByteToHex(message[8]))
		else :
			indata = jeedom_utils.ByteToHex(message)
			# remove all spaces
			for x in string.whitespace:
				indata = indata.replace(x,"")
			indata = indata[4:]
			action['message'] = str(indata)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x10 Lighting1
	# ---------------------------------------
	if packettype == '10':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		try:
			housecode = rfx_data.rfx_subtype_10_housecode[jeedom_utils.ByteToHex(message[4])]
		except Exception as err:
			housecode = "Error: Unknown housecode"
			logging.error("Unknown house command received, %s" % str(err))
			pass
		unitcode = int(jeedom_utils.ByteToHex(message[5]), 16)
		try:
			command = rfx_data.rfx_subtype_10_cmnd[jeedom_utils.ByteToHex(message[6])]
		except Exception as err:
			command = "Error: Unknown command"
			logging.error("Unknown command received, %s" % str(err))
			pass
		signal = decodeSignal(message[7])
		try:
			subtype_str = str(rfx_data.rfx_subtype_10[subtype])
		except Exception as err:
			subtype = "Error: Unknown subtype"
			logging.error("Unknown subtype received, %s" % str(err))
			pass
		action['housecode'] = str(housecode)
		action['unitcode'] = str(unitcode)
		action['command'] = str(command)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x11 Lighting2
	# ---------------------------------------
	if packettype == '11':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = jeedom_utils.ByteToHex(message[4]) + jeedom_utils.ByteToHex(message[5]) + jeedom_utils.ByteToHex(message[6]) + jeedom_utils.ByteToHex(message[7])
		unitcode = int(jeedom_utils.ByteToHex(message[8]),16)
		command = rfx_data.rfx_subtype_11_cmnd[jeedom_utils.ByteToHex(message[9])]
		dimlevel = rfx_data.rfx_subtype_11_dimlevel[jeedom_utils.ByteToHex(message[10])]
		signal = decodeSignal(message[11])
		action['id'] = str(sensor_id)
		action['unitcode'] = str(unitcode)
		action['command'] = str(command)
		action['dimlevel'] = str(dimlevel)
		action['signal'] = str(signal)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x12 Lighting3
	# ---------------------------------------
	if packettype == '12':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		system = jeedom_utils.ByteToHex(message[4])
		if jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[5]),16),0) == 1:
			channel = 1
		elif jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[5]),16),1) == 2:
			channel = 2
		elif jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[5]),16),2) == 4:
			channel = 3
		elif jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[5]),16),3) == 8:
			channel = 4
		elif jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[5]),16),4) == 16:
			channel = 5
		elif jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[5]),16),5) == 32:
			channel = 6
		elif jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[5]),16),6) == 64:
			channel = 7
		elif jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[5]),16),7) == 128:
			channel = 8
		elif jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[6]),16),0) == 1:
			channel = 9
		elif jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[6]),16),1) == 2:
			channel = 10
		else:
			channel = 255
		command = rfx_data.rfx_subtype_12_cmnd[jeedom_utils.ByteToHex(message[7])]
		battery = decodeBattery(message[8])
		signal = decodeSignal(message[8])
		action['system'] = str(system)
		action['command'] = str(command)
		action['channel'] = str(channel)
		key = sensor_id+packettype
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x13 Lighting4
	# ---------------------------------------
	if packettype == '13':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		try:
			subtype_str = str(rfx_data.rfx_subtype_13[subtype])
		except Exception as err:
			subtype = "Error: Unknown subtype"
			logging.error("Unknown subtype received, %s" % str(err))
			pass
		try:
			housecode = rfx_data.rfx_subtype_13_housecode[jeedom_utils.ByteToHex(message[4])]
		except Exception as err:
			housecode = ""
			logging.error("Unknown house command received, " + str(err))
			pass
		try:
			command = rfx_data.rfx_subtype_13_cmnd[jeedom_utils.ByteToHex(message[6])]
		except Exception as err:
			command = ""
			logging.error("Unknown command received, " + str(err)+" => "+str(message))
			pass
		sensor_id = jeedom_utils.ByteToHex(message[4]) + jeedom_utils.ByteToHex(message[5]) + jeedom_utils.ByteToHex(message[6])
		unitcode = int(jeedom_utils.ByteToHex(message[5]), 16) + 1
		pulse = ((int(jeedom_utils.ByteToHex(message[7]),16) * 256) + int(jeedom_utils.ByteToHex(message[8]),16))
		signal = decodeSignal(message[9])      
		action['id'] = str(sensor_id)
		action['housecode'] = str(housecode)
		action['unitcode'] = str(unitcode)
		action['command'] = str(command)
		action['pulse'] = str(pulse)
		action['signal'] = str(signal)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x14 Lighting5
	# ---------------------------------------
	if packettype == '14':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2 + jeedom_utils.ByteToHex(message[6])
		unitcode = int(jeedom_utils.ByteToHex(message[7]),16)
		if subtype == '00':
			command = rfx_data.rfx_subtype_14_cmnd0[jeedom_utils.ByteToHex(message[8])]
		elif subtype == '01':
			command = rfx_data.rfx_subtype_14_cmnd1[jeedom_utils.ByteToHex(message[8])]
		elif subtype == '02':
			command = rfx_data.rfx_subtype_14_cmnd2[jeedom_utils.ByteToHex(message[8])]
		elif subtype == '03':
			command = rfx_data.rfx_subtype_14_cmnd3[jeedom_utils.ByteToHex(message[8])]
		elif subtype == '04':
			command = rfx_data.rfx_subtype_14_cmnd4[jeedom_utils.ByteToHex(message[8])]
		elif subtype == '05':
			command = rfx_data.rfx_subtype_14_cmnd5[jeedom_utils.ByteToHex(message[8])]
		elif subtype == '06':
			try:
				command = rfx_data.rfx_subtype_14_cmnd5[jeedom_utils.ByteToHex(message[8])]
			except Exception as err:
				logging.error("Value is not in the sensor list")
				command = "Select Color"
				pass
		else:
			command = "Unknown"
		if subtype == "00":
			level = jeedom_utils.ByteToHex(message[9])
		else:
			level = 0
		signal = decodeSignal(message[10])
		try:
			subtype_str = rfx_data.rfx_subtype_14[subtype]
		except Exception as err:
			logging.error("Error: Invalid subtype")
			subtype_str = "Unknown"
			pass
		if subtype <> '03' and subtype <> '05':
			unitcode = 0
		action['id'] = str(sensor_id)
		action['unitcode'] = str(unitcode)
		action['command'] = str(command)
		key = sensor_id+packettype
		action['signal'] = str(signal)
		if subtype == '00':
			action['level'] = str(level)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x15 Lighting6
	# ---------------------------------------
	if packettype == '15':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		groupcode = rfx_data.rfx_subtype_15_groupcode[jeedom_utils.ByteToHex(message[6])]
		unitcode = int(jeedom_utils.ByteToHex(message[7]),16)
		command = rfx_data.rfx_subtype_15_cmnd[jeedom_utils.ByteToHex(message[8])]
		command_seqnbr = jeedom_utils.ByteToHex(message[9])
		seqnbr2 = jeedom_utils.ByteToHex(message[10])
		signal = decodeSignal(message[11])
		action['id'] = str(sensor_id)
		action['groupcode'] = str(groupcode)
		action['unitcode'] = str(unitcode)
		action['command'] = str(command)
		key = sensor_id+packettype
		action['signal'] = str(signal)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x16 Chime
	# ---------------------------------------
	if packettype == '16':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		command = rfx_data.rfx_subtype_16_cmnd[jeedom_utils.ByteToHex(message[6])]
		signal = decodeSignal(message[6])
		signal = decodeSignal(message[7])
		action['id'] = str(sensor_id)
		action['command'] = str(command)
		key = sensor_id+packettype
		action['signal'] = str(signal)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x19 Blinds1
	# ---------------------------------------
	if packettype == '19':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2 + jeedom_utils.ByteToHex(message[6])
		signal = decodeSignal(message[9])
		unitcode = jeedom_utils.ByteToHex(message[8])
		action['id'] = str(sensor_id)
		action['unitcode'] = str(unitcode)
		key = sensor_id+packettype
		action['signal'] = str(signal)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x1A RTS
	# ---------------------------------------
	if packettype == '1A':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2 + jeedom_utils.ByteToHex(message[6])
		try:
			subtype_str = rfx_data.rfx_subtype_1A[subtype]
		except Exception as err:
			logging.error("Unknown subtype")
			subtype = "Error: Unknown subtype"
			pass
		if subtype == "00":
			unitcode = jeedom_utils.ByteToHex(message[6])
			if unitcode == "00":
				unitcode_str = "All"
			else:
				unitcode_str = str(unitcode)
		elif subtype == "01":
			unitcode = jeedom_utils.ByteToHex(message[6])
			unitcode_str = str(unitcode)
		command = jeedom_utils.ByteToHex(message[8])
		try:
			command_str = rfx_data.rfx_subtype_1A_cmnd[command]
		except Exception as err:
			logging.error("Unknown command received")
			command_str = "Error: Unknown command received"
			pass
		signal = decodeSignal(message[8])
		action['id'] = str(sensor_id)
		action['unitcode'] = str(unitcode_str)
		action['command'] = str(command_str)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x20 Security1
	# ---------------------------------------
	if packettype == '20':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2 + jeedom_utils.ByteToHex(message[6])
		status = rfx_data.rfx_subtype_20_status[jeedom_utils.ByteToHex(message[7])]
		signal = decodeSignal(message[8])
		battery = decodeBattery(message[8])
		action['id'] = str(sensor_id)
		action['status'] = str(status)
		key = sensor_id+packettype
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x30 Remote control and IR
	# ---------------------------------------
	if packettype == '30':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		if subtype == '04':
			if jeedom_utils.ByteToHex(message[7]) == '00':
				cmndtype = "PC"
			elif jeedom_utils.ByteToHex(message[7]) == '01':
				cmndtype = "AUX1"
			elif jeedom_utils.ByteToHex(message[7]) == '02':
				cmndtype = "AUX2"
			elif jeedom_utils.ByteToHex(message[7]) == '03':
				cmndtype = "AUX3"
			elif jeedom_utils.ByteToHex(message[7]) == '04':
				cmndtype = "AUX4"
			else:
				cmndtype = "Unknown"
		if subtype == '00':
			command = rfx_data.rfx_subtype_30_atiremotewonder[jeedom_utils.ByteToHex(message[5])]
		elif subtype == '01':
			command = "Not implemented in RFXCMD"
		elif subtype == '02':
			command = rfx_data.rfx_subtype_30_medion[jeedom_utils.ByteToHex(message[5])]
		elif subtype == '03':
			command = "Not implemented in RFXCMD"
		elif subtype == '04':
			command = "Not implemented in RFXCMD"
		toggle = jeedom_utils.ByteToHex(message[6])
		if subtype == '00' or subtype == '02' or subtype == '03':
			signal = decodeSignal(message[6])
		action['id'] = str(id1)
		if subtype == '04':
			action['toggle'] = str(toggle)
			action['command'] = str(cmndtype)
		else :
			action['command'] = str(command)
		key = sensor_id+packettype
		action['signal'] = str(signal)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x40 - Thermostat1
	# ---------------------------------------
	if packettype == '40':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		temperature = int(jeedom_utils.ByteToHex(message[6]), 16)
		temperature_set = int(jeedom_utils.ByteToHex(message[7]), 16)
		status_temp = str(jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[8]),16),0) + jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[8]),16),1))
		status = rfx_data.rfx_subtype_40_status[status_temp]
		if jeedom_utils.testBit(int(jeedom_utils.ByteToHex(message[8]),16),7) == 128:
			mode = rfx_data.rfx_subtype_40_mode['1']
		else:
			mode = rfx_data.rfx_subtype_40_mode['0']
		signal = decodeSignal(message[9])
		action['id'] = str(sensor_id)
		action['temperature'] = str(temperature)
		action['temperatureset'] = str(temperature_set)
		action['status'] = str(status)
		action['mode'] = str(mode)
		key = sensor_id+packettype
		action['signal'] = str(signal)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x42 Thermostat3
	# ---------------------------------------
	if packettype == '42':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		if subtype == '00':
			unitcode = jeedom_utils.ByteToHex(message[4])
		elif subtype == '01':
			unitcode = jeedom_utils.ByteToHex(message[4]) + jeedom_utils.ByteToHex(message[5]) + jeedom_utils.ByteToHex(message[6])
		else:
			unitcode = "00"
		if subtype == '00':
			command = rfx_data.rfx_subtype_42_cmd00[jeedom_utils.ByteToHex(message[7])]
		elif subtype == '01':
			command = rfx_data.rfx_subtype_42_cmd01[jeedom_utils.ByteToHex(message[7])]
		else:
			command = '0'
		signal = decodeSignal(message[8])
		action['unitcode'] = str(unitcode)
		action['command'] = str(command)
		key = sensor_id+packettype
		action['signal'] = str(signal)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x50 - Temperature sensors
	# ---------------------------------------
	if packettype == '50':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		temperature = decodeTemperature(message[6], message[7])
		signal = decodeSignal(message[8])
		battery = decodeBattery(message[8])
		action['id'] = str(sensor_id)
		key = sensor_id+packettype
		action['temperature'] = str(temperature)
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x51 - Humidity sensors
	# ---------------------------------------
	if packettype == '51':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		humidity = int(jeedom_utils.ByteToHex(message[6]),16)
		signal = decodeSignal(message[8])
		battery = decodeBattery(message[8])
		action['id'] = str(sensor_id)
		key = sensor_id+packettype
		action['humidity'] = str(humidity)
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x52 - Temperature and humidity sensors
	# ---------------------------------------
	if packettype == '52':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		temperature = decodeTemperature(message[6], message[7])
		humidity = int(jeedom_utils.ByteToHex(message[8]),16)
		signal = decodeSignal(message[10])
		battery = decodeBattery(message[10])
		action['id'] = str(sensor_id)
		key = sensor_id+packettype
		action['temperature'] = str(temperature)
		action['humidity'] = str(humidity)
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x54 - Temperature, humidity and barometric sensors
	# ---------------------------------------
	if packettype == '54':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		temperature = decodeTemperature(message[6], message[7])
		humidity = int(jeedom_utils.ByteToHex(message[8]),16)
		barometric_high = jeedom_utils.ByteToHex(message[10])
		barometric_low = jeedom_utils.ByteToHex(message[11])
		barometric_high = jeedom_utils.clearBit(int(barometric_high,16),7)
		barometric_high = barometric_high << 8
		barometric = ( barometric_high + int(barometric_low,16))
		signal = decodeSignal(message[13])
		battery = decodeBattery(message[13])
		action['id'] = str(sensor_id)
		key = sensor_id+packettype
		action['temperature'] = str(temperature)
		action['humidity'] = str(humidity)
		action['barometric'] = str(barometric)
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x55 - Rain sensors
	# ---------------------------------------
	if packettype == '55':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		rainrate_high = jeedom_utils.ByteToHex(message[6])
		rainrate_low = jeedom_utils.ByteToHex(message[7])
		if subtype == '01':
			rainrate = int(rainrate_high,16) * 0x100 + int(rainrate_low,16)
		elif subtype == '02':
			rainrate = float( int(rainrate_high,16) * 0x100 + int(rainrate_low,16) ) / 100
		else:
			rainrate = 0
		raintotal1 = jeedom_utils.ByteToHex(message[8])
		raintotal2 = jeedom_utils.ByteToHex(message[9])
		raintotal3 = jeedom_utils.ByteToHex(message[10])
		if subtype <> '06':
			raintotal = float( (int(raintotal1, 16) * 0x1000) + (int(raintotal2, 16) * 0x100) + int(raintotal3, 16) ) / 10
		else:
			raintotal = 0
		signal = decodeSignal(message[11])
		battery = decodeBattery(message[11])
		action['id'] = str(sensor_id)
		key = sensor_id+packettype
		action['rainrate'] = str(rainrate)
		action['raintotal'] = str(raintotal)
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x56 - Wind sensors
	# ---------------------------------------
	if packettype == '56':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		direction = ( ( int(jeedom_utils.ByteToHex(message[6]),16) * 256 ) + int(jeedom_utils.ByteToHex(message[7]),16) )
		if subtype <> "05":
			av_speed = ( ( int(jeedom_utils.ByteToHex(message[8]),16) * 256 ) + int(jeedom_utils.ByteToHex(message[9]),16) ) * 0.1 * 3.6
		else:
			av_speed = 0;
		windgust = ( ( int(jeedom_utils.ByteToHex(message[10]),16) * 256 ) + int(jeedom_utils.ByteToHex(message[11]),16) ) * 0.1 * 3.6
		if subtype == "04":
			temperature = decodeTemperature(message[12], message[13])
		else:
			temperature = 0
		if subtype == "04":
			windchill = decodeTemperature(message[14], message[15])
		else:
			windchill = 0
		signal = decodeSignal(message[16])
		battery = decodeBattery(message[16])
		action['id'] = str(sensor_id)
		key = sensor_id+packettype
		action['windgust'] = str(windgust)
		action['direction'] = str(direction)
		if subtype <> "05":
			action['average'] = str(av_speed)
		if subtype == "04":
			action['temperature'] = str(temperature)
			action['windchill'] = str(windchill)
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x57 UV Sensor
	# ---------------------------------------
	if packettype == '57':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		decoded = True
		# DATA
		temperature = 0
		sensor_id = id1 + id2
		uv = int(jeedom_utils.ByteToHex(message[6]), 16) * 10
		if subtype == '03':
			temperature = decodeTemperature(message[6], message[8])
		signal = decodeSignal(message[9])
		battery = decodeBattery(message[9])
		action['id'] = str(sensor_id)
		key = sensor_id+packettype
		action['uv'] = str(uv)
		if subtype == '03':
			action['temperature'] = str(temperature)
	
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x58 Date/Time sensor
	# ---------------------------------------
	if packettype == '58':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		date_yy = int(jeedom_utils.ByteToHex(message[6]), 16)
		date_mm = int(jeedom_utils.ByteToHex(message[7]), 16)
		date_dd = int(jeedom_utils.ByteToHex(message[8]), 16)
		date_string = "20%s-%s-%s" % (str(date_yy).zfill(2), str(date_mm).zfill(2), str(date_dd).zfill(2))
		date_dow = int(jeedom_utils.ByteToHex(message[9]), 16)
		time_hr = int(jeedom_utils.ByteToHex(message[10]), 16)
		time_min = int(jeedom_utils.ByteToHex(message[11]), 16)
		time_sec = int(jeedom_utils.ByteToHex(message[12]), 16)
		time_string = "%s:%s:%s" % (str(time_hr), str(time_min), str(time_sec))
		datetime_string = "%s %s" % (str(date_string), str(time_string))
		logging.debug("DateTime: %s" % str(datetime_string))
		signal = decodeSignal(message[13])
		battery = decodeBattery(message[13])
		action['id'] = str(sensor_id)
		action['date'] = str(date_string)
		action['time'] = str(time_string)
		action['dow'] = str(date_dow)
		key = sensor_id+packettype
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x59 Current Sensor
	# ---------------------------------------
	if packettype == '59':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		count = int(jeedom_utils.ByteToHex(message[6]),16)
		channel1 = (int(jeedom_utils.ByteToHex(message[7]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[8]),16)) * 0.1
		channel2 = (int(jeedom_utils.ByteToHex(message[9]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[10]),16)) * 0.1
		channel3 = (int(jeedom_utils.ByteToHex(message[11]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[12]),16)) * 0.1
		total = float ((int(jeedom_utils.ByteToHex(message[7]), 16) * 0x10000000000 + int(jeedom_utils.ByteToHex(message[8]), 16) * 0x100000000 +int(jeedom_utils.ByteToHex(message[9]), 16) * 0x1000000 + int(jeedom_utils.ByteToHex(message[10]), 16) * 0x10000 + int(jeedom_utils.ByteToHex(message[11]), 16) * 0x100 + int(jeedom_utils.ByteToHex(message[12]), 16) ) / 230)
		signal = decodeSignal(message[13])
		battery = decodeBattery(message[13])
		action['id'] = str(sensor_id)
		key = sensor_id+packettype
		action['counter'] = str(count)
		action['channel1'] = str(channel1)
		action['channel2'] = str(channel2)
		action['channel3'] = str(channel3)
		action['total'] = str(total)
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x5A Energy sensor
	# ---------------------------------------
	if packettype == '5A':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		signal = decodeSignal(message[17])
		count = int(jeedom_utils.ByteToHex(message[6]), 16)
		battery = decodeBattery(message[17])
		instant = int(jeedom_utils.ByteToHex(message[7]), 16) * 0x1000000 + int(jeedom_utils.ByteToHex(message[8]), 16) * 0x10000 + int(jeedom_utils.ByteToHex(message[9]), 16) * 0x100  + int(jeedom_utils.ByteToHex(message[10]), 16)
		usage = int ((int(jeedom_utils.ByteToHex(message[11]), 16) * 0x10000000000 + int(jeedom_utils.ByteToHex(message[12]), 16) * 0x100000000 +int(jeedom_utils.ByteToHex(message[13]), 16) * 0x1000000 + int(jeedom_utils.ByteToHex(message[14]), 16) * 0x10000 + int(jeedom_utils.ByteToHex(message[15]), 16) * 0x100 + int(jeedom_utils.ByteToHex(message[16]), 16) ) / 230)
		action['id'] = str(sensor_id)
		key = sensor_id+packettype
		action['count'] = str(count)
		action['instant'] = str(instant)
		if usage <> 0:
			action['total'] = str(usage)
		action['signal'] = str(signal)
		action['battery'] = str(battery)	
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x5B Current Sensor
	# ---------------------------------------
	if packettype == '5B':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		count = int(jeedom_utils.ByteToHex(message[6]),16)
		channel1 = (int(jeedom_utils.ByteToHex(message[7]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[8]),16)) * 0.1
		channel2 = (int(jeedom_utils.ByteToHex(message[9]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[10]),16)) * 0.1
		channel3 = (int(jeedom_utils.ByteToHex(message[11]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[12]),16)) * 0.1
		power1 = int((int(jeedom_utils.ByteToHex(message[7]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[8]),16)) * 230) * 0.1
		power2 = int((int(jeedom_utils.ByteToHex(message[9]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[10]),16)) * 230) * 0.1
		power3 = int((int(jeedom_utils.ByteToHex(message[11]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[12]),16)) * 230) * 0.1
		total = float ((int(jeedom_utils.ByteToHex(message[13]), 16) * 0x10000000000 + int(jeedom_utils.ByteToHex(message[14]), 16) * 0x100000000 +int(jeedom_utils.ByteToHex(message[15]), 16) * 0x1000000 + int(jeedom_utils.ByteToHex(message[16]), 16) * 0x10000 + int(jeedom_utils.ByteToHex(message[17]), 16) * 0x100 + int(jeedom_utils.ByteToHex(message[18]), 16) ) / 230)
		totalW = int((int(jeedom_utils.ByteToHex(message[7]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[8]),16) + int(jeedom_utils.ByteToHex(message[9]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[10]),16) + int(jeedom_utils.ByteToHex(message[11]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[12]),16)) * 230) * 0.1
		signal = decodeSignal(message[19])
		battery = decodeBattery(message[19])
		action['id'] = str(sensor_id)
		key = sensor_id+packettype
		action['counter'] = str(count)
		action['channel1'] = str(channel1)
		action['channel2'] = str(channel2)
		action['channel3'] = str(channel3)
		action['power1'] = str(power1)
		action['power2'] = str(power2)
		action['power3'] = str(power3)
		if total <> 0:
			action['total'] = str(total)
		if totalW <> 0:
			action['totalW'] = str(totalW)
		action['signal'] = str(signal)
		action['battery'] = str(battery)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x5C Power Sensors
	# ---------------------------------------
	if packettype == '5C':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		voltage = int(jeedom_utils.ByteToHex(message[6]),16)
		current = (int(jeedom_utils.ByteToHex(message[7]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[8]),16)) * 0.01
		power = (int(jeedom_utils.ByteToHex(message[9]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[10]),16)) * 0.1
		energy = (int(jeedom_utils.ByteToHex(message[11]),16) * 0x100 + int(jeedom_utils.ByteToHex(message[12]),16)) * 0.01
		powerfactor = (int(jeedom_utils.ByteToHex(message[13]), 16)) * 0.01
		freq = int(jeedom_utils.ByteToHex(message[14]), 16)
		signal = decodeSignal(message[15])
		action['id'] = str(sensor_id)
		action['voltage'] = str(voltage)
		action['current'] = str(current)
		action['instantpower'] = str(instantpower)
		action['totalusage'] = str(totalusage)
		action['powerfactor'] = str(powerfactor)
		action['frequency'] = str(frequency)
		action['signal'] = str(signal)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x70 RFXsensor
	# ---------------------------------------
	if packettype == '70':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		if subtype == '00':
			temperature = float(decodeTemperature(message[5], message[6]))
			temperature = temperature * 0.1
		else:
			temperature = 0
		if subtype == '01' or subtype == '02':
			voltage_hi = int(jeedom_utils.ByteToHex(message[5]), 16) * 256
			voltage_lo = int(jeedom_utils.ByteToHex(message[6]), 16)
			voltage = voltage_hi + voltage_lo
		else:
			voltage = 0
		signal = decodeSignal(message[7])
		if subtype == '03':
			sensor_message = rfx_data.rfx_subtype_70_msg03[message[6]]
		action['id'] = str(id1)
		if subtype == '00':
			action['temperature'] = str(temperature)
		if subtype == '01' or subtype == '02':
			action['voltage'] = str(voltage)
		if subtype == '03':
			action['message'] = str(sensor_message)
		key = id1+packettype
		action['signal'] = str(signal)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	# ---------------------------------------
	# 0x71 RFXmeter
	# ---------------------------------------
	if packettype == '71':
		logging.debug("Decode packetType 0x" + str(packettype) + " - Start")
		sensor_id = id1 + id2
		sensor_power = ''
		try:
			sensor_power = decodePower(message[7], message[8], message[9])
		except Exception, e:
			logging.error("Exception: %s" % str(e))
		action['id'] = str(sensor_id)
		action['power'] = str(sensor_power)
		jeedom_com.add_changes('devices::'+str(key),action);
		logging.debug("Decode packetType 0x" + str(packettype) + " - End")
	return

# ----------------------------------------------------------------------------

def read_socket():
	global JEEDOM_SOCKET_MESSAGE
	if not JEEDOM_SOCKET_MESSAGE.empty():
		logging.debug("Message received in socket JEEDOM_SOCKET_MESSAGE")
		message = json.loads(jeedom_utils.stripped(JEEDOM_SOCKET_MESSAGE.get()))
		if message['apikey'] != _apikey:
			logging.error("Invalid apikey from socket : " + str(message))
			return
		if test_rfxcom(message['data']):
			jeedom_serial.flushOutput()
			jeedom_serial.flushInput()
			logging.debug("Write message to serial port")
			jeedom_serial.write( message['data'].decode('hex') )
			logging.debug("Write message ok : "+ jeedom_utils.ByteToHex( message['data'].decode('hex')))
			try:
				logging.debug("Decode message")
				decodePacket( message['data'].decode('hex') )
			except Exception, e:
				logging.error("Unrecognizable packet."+' : '+str(e))
		else:
			logging.error("Invalid message from socket.")

# ----------------------------------------------------------------------------

def test_rfxcom( message ):
	logging.debug("Test message: " + message)
	# Remove all invalid characters
	message = jeedom_utils.stripped(message)
	# Remove any whitespaces
	try:
		message = message.replace(' ', '')
	except Exception:
		logging.debug("Error: Removing white spaces")
		return False
	# Test the string if it is hex format
	try:
		int(message,16)
	except Exception:
		logging.debug("Error: Packet not hex format")
		return False
	# Check that length is even
	if len(message) % 2:
		logging.debug("Error: Packet length not even")
		return False
	# Check that first byte is not 00
	if jeedom_utils.ByteToHex(message.decode('hex')[0]) == "00":
		logging.debug("Error: Packet first byte is 00")
		return False
	# Length more than one byte
	if not len(message.decode('hex')) > 1:
		logging.debug("Error: Packet is not longer than one byte")
		return False
	# Check if string is the length that it reports to be
	cmd_len = int( jeedom_utils.ByteToHex( message.decode('hex')[0]),16 )
	if not len(message.decode('hex')) == (cmd_len + 1):
		logging.debug("Error: Packet length is not valid")
		return False
	return True

# ----------------------------------------------------------------------------

def read_rfxcom():
	message = None
	byte = jeedom_serial.read()
	try:
		if byte:
			message = byte + jeedom_serial.readbytes(ord(byte))
			logging.debug("Message: " + str(jeedom_utils.ByteToHex(message)))
			if jeedom_utils.ByteToHex(message[0]) <> "00":
				if (len(message) - 1) == ord(message[0]):
					try:
						decodePacket(message)
					except Exception, e:
						logging.error("Error: unrecognizable packet (" + jeedom_utils.ByteToHex(message) + ")"+' : '+str(e))
					rawcmd = jeedom_utils.ByteToHex(message).replace(' ', '')
					return rawcmd
				else:
					logging.error("Error: Incoming packet not valid length (" + jeedom_utils.ByteToHex(message) + ")." )
	except OSError, e:
		logging.error("Error in message: " + str(jeedom_utils.ByteToHex(message)) + "")
		logging.error("Traceback: " + traceback.format_exc())

# ----------------------------------------------------------------------------

def listen():
	logging.debug("Start listening...")
	jeedom_serial.open()
	jeedom_socket.open()
	jeedom_serial.flushOutput()
	jeedom_serial.flushInput()
	logging.debug("Send rfxcmd_reset")
	jeedom_serial.write("0d00000000000000000000000000".decode('hex'))
	logging.debug("Sleep 1 sec")
	time.sleep(1)
	logging.debug("Send rfxcmd_status")
	jeedom_serial.write("0d00000002000000000000000000".decode('hex'))
	logging.debug("Sleep 1 sec")
	time.sleep(1)
	logging.debug("Protocol AutoStart activated")
	try:
		pMessage = protocol.set_protocolfile(_protocol_file)
		logging.debug("Send set protocol message (" + pMessage + ")")
		jeedom_serial.write(pMessage.decode('hex'))
		logging.debug("Sleep 1 sec")
		time.sleep(1)
	except Exception as err:
		logging.error("Could not create protocol message")
		pass
	try:
		while 1:
			time.sleep(0.05)
			read_rfxcom()
			read_socket()
	except KeyboardInterrupt:
		shutdown()

# ----------------------------------------------------------------------------

def handler(signum=None, frame=None):
	logging.debug("Signal %i caught, exiting..." % int(signum))
	shutdown()

def shutdown():
	logging.debug("Shutdown")
	logging.debug("Removing PID file " + str(_pidfile))
	try:
		os.remove(_pidfile)
	except:
		pass
	try:
		jeedom_socket.close()
	except:
		pass
	try:
		jeedom_serial.close()
	except:
		pass
	logging.debug("Exit 0")
	sys.stdout.flush()
	os._exit(0)

# ----------------------------------------------------------------------------

_log_level = "error"
_socket_port = 55000
_socket_host = 'localhost'
_device = 'auto'
_pidfile = '/tmp/rfxcomd.pid'
_apikey = ''
_callback = ''
_serial_rate = 38400
_serial_timeout = 9
_cycle = 0.5;
_protocol_file = None;

for arg in sys.argv:
	if arg.startswith("--loglevel="):
		temp, _log_level = arg.split("=")
	elif arg.startswith("--socketport="):
		temp, _socket_port = arg.split("=")
	elif arg.startswith("--sockethost="):
		temp, _socket_host = arg.split("=")
	elif arg.startswith("--pidfile="):
		temp, _pidfile = arg.split("=")
	elif arg.startswith("--device="):
		temp, _device = arg.split("=")
	elif arg.startswith("--apikey="):
		temp, _apikey = arg.split("=")
	elif arg.startswith("--callback="):
		temp, _callback = arg.split("=")
	elif arg.startswith("--cycle="):
		temp, _cycle = arg.split("=")
	elif arg.startswith("--protocolfile="):
		temp, _protocol_file = arg.split("=")
	elif arg.startswith("--serialrate="):
		temp, _serial_rate = arg.split("=")

_socket_port = int(_socket_port)
_cycle = float(_cycle)

jeedom_utils.set_log_level(_log_level)

logging.info('Start edisiod')
logging.info('Log level : '+str(_log_level))
logging.info('Socket port : '+str(_socket_port))
logging.info('Socket host : '+str(_socket_host))
logging.info('PID file : '+str(_pidfile))
logging.info('Device : '+str(_device))
logging.info('Apikey : '+str(_apikey))
logging.info('Callback : '+str(_callback))
logging.info('Cycle : '+str(_cycle))
logging.info('Serial rate : '+str(_serial_rate))
logging.info('Serial timeout : '+str(_serial_timeout))
logging.info('Protocol file : '+str(_protocol_file))

if _device == 'auto':
	_device = jeedom_utils.find_tty_usb('0403','6001')
	logging.info('Find device : '+str(_device))

signal.signal(signal.SIGINT, handler)
signal.signal(signal.SIGTERM, handler)	

try:
	jeedom_utils.wrtie_pid(str(_pidfile))
	jeedom_com = jeedom_com(apikey = _apikey,url = _callback,cycle=_cycle)
	jeedom_serial = jeedom_serial(device=_device,rate=_serial_rate,timeout=_serial_timeout)
	jeedom_socket = jeedom_socket(port=_socket_port,address=_socket_host)
	listen()
except Exception,e:
	logging.error('Fatal error : '+str(e))
	shutdown()