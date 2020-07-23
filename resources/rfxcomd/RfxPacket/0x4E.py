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

logging.debug("Load decoder packet type 0x4E : BBQ Temperature sensors (BBQ1)")

subtype = {
	"0x01" : "BBQ1 is Maverick ET-732"
}

def parse(message):
	logging.debug("Start decoding packet type 0x40")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
	'id2' : jeedom_utils.dec2hex(message[5]),
	'sensor1high' : message[6],
	'sensor1low' : message[7],
	'sensor2high' : message[8],
	'sensor2low' : message[9],
	'battery' : int("{0:08b}".format(message[10])[4:],2),
    'rssi' : int("{0:08b}".format(message[10])[:4],2),
	}

	data['sensor1'] = data['sensor1high'] + data['sensor1low']
	data['sensor2'] = data['sensor2high'] + data['sensor2low']

	data['id'] = (data['id1']+data['id2']).replace('0x','')

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'sensor1': data['sensor1'],
	'sensor2': data['sensor2'],
	'rssi': data['rssi']
	}
