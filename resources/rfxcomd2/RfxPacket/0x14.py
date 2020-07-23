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

packetype = "0x14"

logging.debug("Load decoder packet type "+packetype+" : "+globals.RFXCOM_DECODE[packetype]['name'])

def parse(message):
	logging.debug("Start decoding packet type "+packetype)
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
    'id2' : jeedom_utils.dec2hex(message[5]),
	'id3' : jeedom_utils.dec2hex(message[6]),
	'unitcode' : jeedom_utils.dec2hex(message[7]),
	'cmnd' : jeedom_utils.dec2hex(message[8]),
	'level' : message[9],
	'filler2' : int("{0:08b}".format(message[10])[4:],2),
    'rssi' : int("{0:08b}".format(message[10])[:4],2),
	}

	data['id'] = (data['id1']+data['id2']+data['id3']).replace('0x','')

	if data['subtype'] in globals.RFXCOM_DECODE[packetype] and data['cmnd'] in globals.RFXCOM_DECODE[packetype][data['subtype']]['cmnd']:
		data['cmnd'] = globals.RFXCOM_DECODE[packetype][data['subtype']]['cmnd'][data['cmnd']]

	if data['subtype'] in globals.RFXCOM_DECODE[packetype]['subtype']:
		logging.debug("Subtype = "+globals.RFXCOM_DECODE[packetype]['subtype'][data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : packetype,
	'subtype' : data['subtype'],
	'id': data['id'],
	'unitcode': data['unitcode'],
	'command': data['cmnd'],
	'level': (data['level']/15)*100,
	'rssi': data['rssi']
	}
