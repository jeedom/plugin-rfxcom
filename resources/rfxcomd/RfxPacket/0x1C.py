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

logging.debug("Load decoder packet type 0x1C : Edisio")

subtype = {
      "0x00" : "Controller"
    }

def parse(message):
	logging.debug("Start decoding packet type 0x1C")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
    'id2' : jeedom_utils.dec2hex(message[5]),
	'id3' : jeedom_utils.dec2hex(message[6]),
	'id4' : jeedom_utils.dec2hex(message[7]),
	'unitcode' : message[8],
	'cmnd' : message[9],
	'level' : message[10],
	'R' : jeedom_utils.dec2hex(message[11]),
	'G' : jeedom_utils.dec2hex(message[12]),
	'B' : jeedom_utils.dec2hex(message[13]),
	'maxrepeat' : message[14],
	'repeatcnt' : message[15],
	'battery' : message[16],
    'rssi' : message[17],
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': (data['id1']+data['id2']+data['id3']+data['id4']).replace('0x',''),
	'unitcode': data['unitcode'],
	'cmnd': data['cmnd'],
	'level': data['level'],
	'R': data['R'],
	'G': data['G'],
	'B': data['B'],
	'battery': data['battery']*10,
	'rssi': data['rssi']
	}
