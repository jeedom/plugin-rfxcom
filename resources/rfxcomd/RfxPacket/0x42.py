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

logging.debug("Load decoder packet type 0x42 : Thermostat3 (Mertik-Maxitrol G6R-H4 type)")

subtype = {
	"0x00" : "Mertik G6R-H4T1",
	"0x01" : "Mertik G6R-H4TB / G6-H4T / G6R-H4T21-Z22",
	"0x02" : "Mertik G6R-H4TD / G6R-H4T16",
	"0x03" : "Mertik G6R-H4S (transmit only)",
	"0x04" : "Mertik G6R-H3T1"
}

def parse(message):
	logging.debug("Start decoding packet type 0x40")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'unitcode1' : jeedom_utils.dec2hex(message[4]),
	'unitcode2' : jeedom_utils.dec2hex(message[5]),
	'unitcode3' : jeedom_utils.dec2hex(message[6]),
	'cmnd' : message[7],
	'filler' : int("{0:08b}".format(message[8])[4:],2),
    'rssi' : int("{0:08b}".format(message[8])[:4],2),
	}

	data['id'] = (data['unitcode1']+data['unitcode2']+data['unitcode3']).replace('0x','')

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'temperature': data['temperature'],
	'set_point': data['set_point'],
	'status': data['status'],
	'mode': data['mode'],
	'rssi': data['rssi']
	}
