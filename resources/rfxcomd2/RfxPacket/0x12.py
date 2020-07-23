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
import globals

try:
	from jeedom.jeedom import *
except ImportError:
	print("Error: importing module jeedom.jeedom")
	sys.exit(1)

packetype = "0x12"

logging.debug("Load decoder packet type "+packetype+" : "+globals.RFXCOM_DECODE[packetype]['name'])

def parse(message):
	logging.debug("Start decoding packet type "+packetype)
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'system' : message[4],
	'channel8_1' : jeedom_utils.dec2hex(message[5]),
    'channel10_9' : jeedom_utils.dec2hex(message[6]),
	'cmnd' : jeedom_utils.dec2hex(message[7]),
	'battery_level' : (int("{0:08b}".format(message[8])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[8])[:4],2),
	'channel' : ''
	}

	if data['cmnd'] in globals.RFXCOM_DECODE[packetype]['cmnd']:
		data['cmnd'] = globals.RFXCOM_DECODE[packetype]['cmnd'][data['cmnd']]

	binary_channel8_1 = "{0:08b}".format(int(data['channel8_1'], 16))
	binary_channel10_9 = "{0:08b}".format(int(data['channel10_9'], 16))
	if binary_channel8_1[0] == 1 :
		data['channel'] = 8
	elif binary_channel8_1[1] == 1 :
		data['channel'] = 7
	elif binary_channel8_1[2] == 1 :
		data['channel'] = 6
	elif binary_channel8_1[3] == 1 :
		data['channel'] = 5
	elif binary_channel8_1[4] == 1 :
		data['channel'] = 4
	elif binary_channel8_1[5] == 1 :
		data['channel'] = 3
	elif binary_channel8_1[6] == 1 :
		data['channel'] = 2
	elif binary_channel8_1[7] == 1 :
		data['channel'] = 1
	elif binary_channel10_9[6] == 1 :
		data['channel'] = 10
	elif binary_channel10_9[7] == 1 :
		data['channel'] = 9

	if data['subtype'] in globals.RFXCOM_DECODE[packetype]['subtype']:
		logging.debug("Subtype = "+globals.RFXCOM_DECODE[packetype]['subtype'][data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : packetype,
	'subtype' : data['subtype'],
	'channel': data['unitcode'],
	'command': data['cmnd'],
	'battery_level': data['battery_level'],
	'rssi': data['rssi']
	}
