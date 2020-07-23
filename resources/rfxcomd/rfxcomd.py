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

import globals
import logging
import string
import sys
import os
import time
import argparse
import datetime
import binascii
import re
import signal
import traceback
from optparse import OptionParser
from os.path import join
import json

try:
	from jeedom.jeedom import *
except ImportError:
	print("Error: importing module jeedom.jeedom")
	sys.exit(1)

with open(os.path.dirname(__file__)+'/decode.json') as data_file:
    globals.RFXCOM_DECODE = json.load(data_file)

def decodePacket(message):
	logging.debug("Decode : " + str(jeedom_utils.ByteToHex(message)))
	if not test_rfxcom(jeedom_utils.ByteToHex(message)):
		logging.error("The incoming message is invalid (" + jeedom_utils.ByteToHex(message) + ")")
	packetType = jeedom_utils.dec2hex(message[1]);
	length = message[0]+1;
	logging.debug("PacketType: " + str(packetType))
	logging.debug("Length: " + str(length))
	if packetType in globals.RFXCOM_DECODE and 'length' in globals.RFXCOM_DECODE[packetType] and globals.RFXCOM_DECODE[packetType]['length'] != length :
		logging.error('Invalid packet lenght got '+str(length)+ ' expected : '+str(globals.RFXCOM_DECODE[packetType]['length']))
		return
	infos = None
	if 'RfxPacket.'+str(packetType) in sys.modules:
		infos = sys.modules['RfxPacket.'+str(packetType)].parse(message);
		if infos != None and 'id' in  infos:
			logging.debug("Decoded info : " + str(infos))
			try:
				if infos['id'] not in globals.KNOWN_DEVICES:
					logging.debug("unknown device id : " + str(infos['id']))
					if not globals.INCLUDE_MODE:
						return
					globals.JEEDOM_COM.send_change_immediate({'include_mode' : 0});
					globals.INCLUDE_MODE = False
				logging.debug("Device is known id : " + str(infos['id']))
				key = 'devices::'+infos['id']+str(infos['packettype']).replace('0x','');
				globals.JEEDOM_COM.add_changes(key,infos)
			except Exception as e:
				logging.error('Error on send info to Jeedom : '+str(e))
				logging.debug(traceback.format_exc())
				return
	else:
		logging.debug("No decoder found")
	return

# ----------------------------------------------------------------------------

def read_socket(name):
	while 1:
		time.sleep(0.02)
		try:
			global JEEDOM_SOCKET_MESSAGE
			if not JEEDOM_SOCKET_MESSAGE.empty():
				logging.debug("Message received in socket JEEDOM_SOCKET_MESSAGE")
				message = json.loads(JEEDOM_SOCKET_MESSAGE.get())
				if message['apikey'] != _apikey:
					logging.error("Invalid apikey from socket : " + str(message))
					return
				if message['apikey'] != _apikey:
						logging.error("Invalid apikey from socket : " + str(message))
						return
				if message['cmd'] == 'add':
					logging.debug('Add device : '+str(message['device']))
					if 'id' in message['device'] :
						globals.KNOWN_DEVICES[message['device']['id']] = message['device']['id']
				elif message['cmd'] == 'remove':
					logging.debug('Remove device : '+str(message['device']))
					if 'id' in message['device'] and message['device']['id'] in globals.KNOWN_DEVICES :
						del globals.KNOWN_DEVICES[message['device']['id']]
				elif message['cmd'] == 'include_mode':
					if int(message['state']) == 1:
						logging.debug('Enter in include mode')
						globals.INCLUDE_MODE = True
					else :
						logging.debug('Leave in include mode')
						globals.INCLUDE_MODE = False
					globals.JEEDOM_COM.send_change_immediate({'include_mode' : message['state']});
				elif message['cmd'] == 'send':
					if isinstance(message['data'], list):
						for data in message['data']:
							try:
								send_rfxcom(data)
							except Exception as e:
								logging.error('Send command to rfxcom error : '+str(e))
					else:
						try:
							send_rfxcom(message['data'])
						except Exception as e:
							logging.error('Send command to rfxcom error : '+str(e))
		except Exception as e:
			logging.error('Error on read socket : '+str(e))

# ----------------------------------------------------------------------------

def send_rfxcom(message):
	if test_rfxcom(message):
		globals.JEEDOM_SERIAL.flushOutput()
		globals.JEEDOM_SERIAL.flushInput()
		logging.debug("Write message to serial port")
		globals.JEEDOM_SERIAL.write(message.decode('hex') )
		logging.debug("Write message ok : "+ jeedom_utils.ByteToHex(message.decode('hex')))
	else:
		logging.error("Invalid message from socket.")

# ----------------------------------------------------------------------------

def test_rfxcom( message ):
	logging.debug("Test message: " + message)
	if len(message) % 2:
		logging.debug("Error: Packet length not even")
		return False
	if message == 0:
		logging.debug("Error: Packet first byte is 00")
		return False
	if not len(message) > 1:
		logging.debug("Error: Packet is not longer than one byte")
		return False
	return True

# ----------------------------------------------------------------------------

def read_rfxcom(name):
	while 1:
		time.sleep(0.02)
		message = None
		try:
			byte = globals.JEEDOM_SERIAL.read()
		except Exception as e:
			logging.error("Error in read_rfxcom: " + str(e))
			if str(e) == '[Errno 5] Input/output error':
				logging.error("Exit 1 because this exeption is fatal")
				shutdown()
		try:
			if byte != 0 and  byte != None :
				message = byte + globals.JEEDOM_SERIAL.readbytes(int.from_bytes(byte,'big'))
				logging.debug("Message: " + str(jeedom_utils.ByteToHex(message)))
				if jeedom_utils.dec2hex(message[0]) != "0x00":
					if (len(message) - 1) == message[0]:
						try:
							decodePacket(message)
						except Exception as e:
							logging.error("Error: unrecognizable packet (" + jeedom_utils.ByteToHex(message) + ")"+' : '+str(e))
							logging.debug(traceback.format_exc())
					else:
						logging.error("Error: Incoming packet not valid length (" + jeedom_utils.ByteToHex(message) + ")." )
		except OSError as e:
			logging.error("Error in read_rfxcom on decode message : " + str(jeedom_utils.ByteToHex(message))+" => "+str(e))

# ----------------------------------------------------------------------------

def setprotocol(protocol,nosend = 0):
	msg = []
	msg3 = []
	msg4 = []
	msg5 = []
	msg6 = []
	for i in range(33):
		if str(i) in protocol:
			msg.insert(i, 1)
		else:
			msg.insert(i, 0)
	msg3 = msg[0:8]
	msg4 = msg[8:16]
	msg5 = msg[16:24]
	msg6 = msg[24:32]
	try:
		msg3_bin = str(msg[0]) + str(msg[1]) + str(msg[2]) + str(msg[3]) + str(msg[4]) + str(msg[5]) + str(msg[6]) + str(msg[7])
		msg3_int = int(msg3_bin,2)
		msg3_hex = hex(msg3_int)[2:].zfill(2)
		msg4_bin = str(msg[8]) + str(msg[9]) + str(msg[10]) + str(msg[11]) + str(msg[12]) + str(msg[13]) + str(msg[14]) + str(msg[15])
		msg4_int = int(msg4_bin,2)
		msg4_hex = hex(msg4_int)[2:].zfill(2)
		msg5_bin = str(msg[16]) + str(msg[17]) + str(msg[18]) + str(msg[19]) + str(msg[20]) + str(msg[21]) + str(msg[22]) + str(msg[23])
		msg5_int = int(msg5_bin,2)
		msg5_hex = hex(msg5_int)[2:].zfill(2)
		msg6_bin = str(msg[24]) + str(msg[25]) + str(msg[26]) + str(msg[27]) + str(msg[28]) + str(msg[29]) + str(msg[30]) + str(msg[31])
		msg6_int = int(msg6_bin,2)
		msg6_hex = hex(msg6_int)[2:].zfill(2)
	except Exception as e:
		logging.error("Error: %s" % str(e))
		sys.exit(1)
	logging.debug("msg3: %s / %s" % (str(msg3), msg3_hex))
	logging.debug("msg4: %s / %s" % (str(msg4), msg4_hex))
	logging.debug("msg5: %s / %s" % (str(msg5), msg5_hex))
	logging.debug("msg6: %s / %s" % (str(msg6), msg6_hex))
	command = "0d000002035300%s%s%s%s000000" % (msg3_hex, msg4_hex, msg5_hex, msg6_hex)
	logging.debug("Command: %s" % command)
	if nosend == 0:
		globals.JEEDOM_SERIAL.write(bytes.fromhex(command))
	else:
		return command

# ----------------------------------------------------------------------------

def listen():
	logging.debug("Start listening...")
	jeedom_socket.open()
	globals.JEEDOM_SERIAL.open()
	globals.JEEDOM_SERIAL.flushOutput()
	globals.JEEDOM_SERIAL.flushInput()
	try:
		threading.Thread(target=read_socket,args=('socket',)).start()
		logging.debug('Read Socket Thread Launched')
		threading.Thread(target=read_rfxcom,args=('read',)).start()
		logging.debug('Read Device Thread Launched')
	except KeyboardInterrupt:
		logging.error("KeyboardInterrupt, shutdown")
		shutdown()
	time.sleep(1)
	logging.debug("Send rfxcomd_reset")
	globals.JEEDOM_SERIAL.write(bytes.fromhex('0d00000000000000000000000000'))
	logging.debug("Sleep 1 sec")
	time.sleep(1)
	globals.JEEDOM_SERIAL.flushInput()
	logging.debug("Send get status test")
	globals.JEEDOM_SERIAL.write(bytes.fromhex('0d00000102000000000000000000'))
	globals.STATUS_PENDING = 1
	while globals.STATUS_PENDING == 1:
		if (globals.PENDING_TIME + 29) > int(time.time()) :
			time.sleep(1)
		else :
			logging.error("Timeout waiting status ")
			shutdown()
	try:
		wantedprotocol = setprotocol(str.split(_protocol, ','),1)
	except Exception as e:
		logging.error("Could not create protocol message")
		logging.debug(traceback.format_exc())
		pass
	logging.debug("Protocol actually activated " + str(jeedom_utils.ByteToHex(globals.STATUS_PENDING)).replace(' ','')[14:22].lower())
	logging.debug("Actual Frequency " + str(jeedom_utils.ByteToHex(globals.STATUS_PENDING)).replace(' ','')[10:12])
	logging.debug("Wanted protocol " + wantedprotocol[14:22].lower())
	if (str(jeedom_utils.ByteToHex(globals.STATUS_PENDING)).replace(' ','')[14:22].lower() != wantedprotocol[14:22].lower()) or str(jeedom_utils.ByteToHex(globals.STATUS_PENDING)).replace(' ','')[10:12] != '53':
		logging.error("Setting protocols as we need to change it")
		try:
			setprotocol(string.split(_protocol, ','))
		except Exception as e:
			logging.error("Could not create protocol message")
			pass
		globals.STATUS_PENDING = 2
		while globals.STATUS_PENDING == 2:
			if (globals.PENDING_TIME + 29) > int(time.time()) :
				time.sleep(1)
			else :
				logging.error("Timeout waiting status")
				shutdown()
		logging.debug("Protocol actually activated " + str(jeedom_utils.ByteToHex(globals.STATUS_PENDING)).replace(' ','')[14:22].lower())
		logging.debug("Actual Frequency " + str(jeedom_utils.ByteToHex(globals.STATUS_PENDING)).replace(' ','')[10:12])
		logging.debug("Wanted protocol " + wantedprotocol[14:22].lower())
		if (str(jeedom_utils.ByteToHex(globals.STATUS_PENDING)).replace(' ','')[14:22].lower() != wantedprotocol[14:22].lower()) or str(jeedom_utils.ByteToHex(globals.STATUS_PENDING)).replace(' ','')[10:12] != '53':
			logging.error("Issue setting protocol or frequency maybe incompatible protocols choosen or too old firmware, shutdown")
			shutdown()
		logging.debug("All is ok, sending start")
		globals.JEEDOM_SERIAL.write(bytes.fromhex('0d00000207000000000000000000'))
		globals.STATUS_PENDING = 3
		while globals.STATUS_PENDING == 3:
			if (globals.PENDING_TIME + 29) > int(time.time()) :
				time.sleep(1)
			else :
				logging.error("Timeout waiting status")
				shutdown()
		if globals.STATUS_PENDING == 'Copyright RFXCOM':
			logging.debug("All is ok, Ready for operation")
		else:
			logging.error("RFXCom did not respond OK, look at debug !")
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
		globals.JEEDOM_SERIAL.close()
	except:
		pass
	logging.debug("Exit 0")
	sys.stdout.flush()
	os._exit(0)

# ----------------------------------------------------------------------------

_log_level = "error"
_socket_port = 55000
_socket_host = '127.0.0.1'
_device = 'auto'
_pidfile = '/tmp/rfxcomd.pid'
_apikey = ''
_callback = ''
_serial_rate = 38400
_serial_timeout = 9
_cycle = 0.3
_protocol = None

parser = argparse.ArgumentParser(description='Rfxcom Daemon for Jeedom plugin')
parser.add_argument("--device", help="Device", type=str)
parser.add_argument("--socketport", help="Socketport for server", type=str)
parser.add_argument("--loglevel", help="Log Level for the daemon", type=str)
parser.add_argument("--callback", help="Callback", type=str)
parser.add_argument("--apikey", help="Apikey", type=str)
parser.add_argument("--cycle", help="Cycle to send event", type=str)
parser.add_argument("--protocol", help="Protocol to enable", type=str)
parser.add_argument("--serialrate", help="Device serial rate", type=str)
parser.add_argument("--pid", help="Pid file", type=str)
args = parser.parse_args()

if args.device:
	_device = args.device
if args.socketport:
	_socket_port = int(args.socketport)
if args.loglevel:
	_log_level = args.loglevel
if args.callback:
	_callback = args.callback
if args.apikey:
	_apikey = args.apikey
if args.pid:
	_pidfile = args.pid
if args.protocol:
	_protocol = args.protocol
if args.serialrate:
	_serial_rate = int(args.serialrate)
if args.cycle:
	_cycle = float(args.cycle)

jeedom_utils.set_log_level(_log_level)

logging.info('Start rfxcomd')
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
logging.info('Protocol : '+str(_protocol))

if _device == 'auto':
	_device = jeedom_utils.find_tty_usb('0403','6001','rfx')
	if _device is None:
		_device = jeedom_utils.find_tty_usb('0403','6015','rfx')

if _device is None:
	logging.error('No device found')
	shutdown()

logging.info('Find device : '+str(_device))

from RfxPacket import *

signal.signal(signal.SIGINT, handler)
signal.signal(signal.SIGTERM, handler)

try:
	jeedom_utils.write_pid(str(_pidfile))
	globals.JEEDOM_COM = jeedom_com(apikey = _apikey,url = _callback,cycle=_cycle)
	if not globals.JEEDOM_COM.test():
		logging.error('Network communication issues. Please fixe your Jeedom network configuration.')
		shutdown()
	globals.JEEDOM_SERIAL = jeedom_serial(device=_device,rate=_serial_rate,timeout=_serial_timeout)
	jeedom_socket = jeedom_socket(port=_socket_port,address=_socket_host)
	listen()
except Exception as e:
	logging.error('Fatal error : '+str(e))
	logging.debug(traceback.format_exc())
	shutdown()
