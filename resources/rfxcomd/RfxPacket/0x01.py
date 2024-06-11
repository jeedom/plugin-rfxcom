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
import shared

try:
	from jeedom.jeedom import *
except ImportError:
	print("Error: importing module jeedom.jeedom")
	sys.exit(1)

logging.debug("Load decoder packet type 0x01 : Interface Response Message")

subtype = {
'0x00' : 'response on a mode command',
'0x01' : 'unknown RTS remote',
'0x02' : 'no extended hardware present',
'0x03' : 'List RFY remotes',
'0x04' : 'List ASA remotes',
'0x07' : 'start RFXtrx receiver',
'0x0B' : 'read TRX reserved for internal use by RFXCOM',
'0x0C' : 'write TRX reserved for internal use by RFXCOM',
'0xFF' : 'wrong command received from the application'
}

def parse(message):
	logging.debug("Start decoding packet type 0x01")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'cmnd' : jeedom_utils.dec2hex(message[4]),
	'msg1' : jeedom_utils.dec2hex(message[5]),
	'msg2' : jeedom_utils.dec2hex(message[6]),
	'msg3' : jeedom_utils.dec2hex(message[7]),
	'msg4' : jeedom_utils.dec2hex(message[8]),
	'msg5' : jeedom_utils.dec2hex(message[9]),
	'msg6' : jeedom_utils.dec2hex(message[10]),
	'msg7' : jeedom_utils.dec2hex(message[11]),
	'msg8' : jeedom_utils.dec2hex(message[12]),
	'msg9' : message[13]
    }
	if len(message) == 20 :
		data['msg10'] = jeedom_utils.dec2hex(message[14])
		data['msg11'] = jeedom_utils.dec2hex(message[15])
		data['msg12'] = jeedom_utils.dec2hex(message[16])
		data['msg13'] = jeedom_utils.dec2hex(message[17])
		data['msg14'] = jeedom_utils.dec2hex(message[18])
		data['msg15'] = jeedom_utils.dec2hex(message[19])
		data['msg16'] = jeedom_utils.dec2hex(message[20])
        
	logging.debug("Data : "+str(data))
	if data['subtype'] in subtype :
		logging.debug("Subtype = "+subtype[data['subtype']])
	if data['subtype'] == '0x07':
		shared.STATUS_PENDING = message[5:]
		return None
	if data['subtype'] == '0x00':
		subtype_00(data)
	shared.STATUS_PENDING = message
	return None

def subtype_00(data):
	logging.debug("Firmware version = " + str(data['msg2']))
	if data['msg1'] == '0x50':
		logging.debug("RFXtrx315 operating at 310MHz")
	elif data['msg1'] == '0x51':
		logging.debug("RFXtrx315 operating at 315MHz")
	elif data['msg1'] == '0x52':
		logging.debug("RFXrec433 operating at 433.92MHz (receiver only)")
	elif data['msg1'] == '0x53':
		logging.debug("RFXtrx433 operating at 433.92MHz")
	elif data['msg1'] == '0x54':
		logging.debug("RFXtrx433 operating at 433.42MHz")
	elif data['msg1'] == '0x55':
		logging.debug("RFXtrx868X operating at 868MHz")
	elif data['msg1'] == '0x5C':
		logging.debug("RFXtrxIOT operating at 433.92MHz")
	elif data['msg1'] == '0x5D':
		logging.debug("RFXtrxIOT operating at 868MHz")
	elif data['msg1'] == '0x5F':
		logging.debug("RFXtrx433 operating at 434.50MHz")
	logging.debug("Hardware major version = " + str(data['msg7']))
	logging.debug("Hardware minor version = " + str(data['msg8']))
	logging.debug("Output power = " + str(int(data['msg9'])-18)+" dBm")
	try: 
		if data['msg10'] == '0x00':
			logging.debug("Firmware Type1 RFXrec receive only firmware")
		elif data['msg10'] == '0x01':
			logging.debug("Firmware Type1")
		if data['msg10'] == '0x02':
			logging.debug("Firmware Type2")
		if data['msg10'] == '0x03':
			logging.debug("Firmware Ext")
		if data['msg10'] == '0x04':
			logging.debug("Firmware Ext2")
		if data['msg10'] == '0x05':
			logging.debug("Firmware Pro1")
		if data['msg10'] == '0x06':
			logging.debug("Firmware Pro2")
		if data['msg10'] == '0x10':
			logging.debug("Firmware ProXL1")
		if data['msg10'] == '0x11':
			logging.debug("Firmware for internal use")
		logging.debug("Noise level (only used in special firmware) = " + str(data['msg11']))
	except KeyError:
		pass

	binary_3 = "{0:08b}".format(int(data['msg3'], 16))
	logging.debug("undec on : "+str(binary_3[0]))
	logging.debug("Imagintronix,Opus/Alecto2010/Alecto : "+str(binary_3[1]))
	logging.debug("Byron SX,SelectPlus/Alecto5500 : "+str(binary_3[2]))
	logging.debug("RSL,Revolt/La Crosse : "+str(binary_3[3]))
	logging.debug("Lighting4/Davis EU : "+str(binary_3[4]))
	logging.debug("FineOffset,Viking/Davis US : "+str(binary_3[5]))
	logging.debug("Rubicson,Alecto,Banggood/Davis AU : "+str(binary_3[6]))
	logging.debug("AE Blyss : "+str(binary_3[7]))

	binary_4 = "{0:08b}".format(int(data['msg4'], 16))
	logging.debug("BlindsTx : "+str(binary_4[0]))
	logging.debug("BlindsT0 : "+str(binary_4[1]))
	logging.debug("Proguard : "+str(binary_4[2]))
	logging.debug("Legrand CAD : "+str(binary_4[3]))
	logging.debug("La Crosse : "+str(binary_4[4]))
	logging.debug("Hideki,TFA,Cresta,UPM/FS20 : "+str(binary_4[5]))
	logging.debug("AD LightwaveRF : "+str(binary_4[6]))
	logging.debug("Mertik/Edisio : "+str(binary_4[7]))

	binary_5 = "{0:08b}".format(int(data['msg5'], 16))
	logging.debug("Visonic : "+str(binary_5[0]))
	logging.debug("ATI/cartelectronic/Meiantech,Atlantic : "+str(binary_5[1]))
	logging.debug("Oregon Scientific/Keeloq : "+str(binary_5[2]))
	logging.debug("Meiantech,Atlantic/Proguard : "+str(binary_5[3]))
	logging.debug("HomeEasy EU : "+str(binary_5[4]))
	logging.debug("AC : "+str(binary_5[5]))
	logging.debug("ARC : "+str(binary_5[6]))
	logging.debug("X10 : "+str(binary_5[7]))

	binary_6 = "{0:08b}".format(int(data['msg6'], 16))
	logging.debug("FunkBus 433.42/Itho CVE RFT : "+str(binary_6[0]))
	logging.debug("MCZ 434.50/Itho CVE ECO RFT : "+str(binary_6[1]))
	logging.debug("Honeywell Chime : "+str(binary_6[2]))
	logging.debug("HomeConfort,Fan : "+str(binary_6[6]))
	logging.debug("Keeloq : "+str(binary_6[7]))
	return None
