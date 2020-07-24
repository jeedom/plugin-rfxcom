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

logging.debug("Load decoder packet type 0x5A : Current sensors")

subtype = {
	"0x01" : "ELEC2 is CM119/160",
	"0x02" : "ELEC3 is CM180"
}

def parse(message):
	logging.debug("Start decoding packet type 0x5A")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
	'id2' : jeedom_utils.dec2hex(message[5]),
    'count' : message[6],
	'instant1' : message[7],
	'instant2' : message[8],
	'instant3' : message[9],
	'instant4' : message[10],
	'total1' : message[11],
	'total2' : message[12],
	'total3' : message[13],
	'total4' : message[14],
	'total5' : message[15],
	'total6' : message[16],
	'battery' : (int("{0:08b}".format(message[17])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[17])[:4],2),
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': (data['id1']+data['id2']).replace('0x',''),
	'count': data['count'],
	'instant': (data['instant1']+data['instant2']+data['instant3']+data['instant4']),
	'total': round((data['total1']+data['total2']+data['total3']+data['total4']+data['total5']+data['total6'])/223.666,2),
	'battery': data['battery'],
	'rssi': data['rssi']
	}
