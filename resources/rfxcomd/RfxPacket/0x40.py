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

logging.debug("Load decoder packet type 0x40 : Thermostat1 (Digimax)")

subtype = {
	"0x00" : "Digimax, TLX7506",
	"0x01" : "Digimax with short format no set point"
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
	'temperature' : message[6],
	'set_point' : message[7],
	'status' : int("{0:08b}".format(message[8])[7:],2),
	'filler' : int("{0:08b}".format(message[8])[1:7],2),
	'mode' : int("{0:08b}".format(message[8])[:1],2),
	'filler1' : int("{0:08b}".format(message[9])[4:],2),
    'rssi' : int("{0:08b}".format(message[9])[:4],2),
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': (data['id1']+data['id2']).replace('0x',''),
	'temperature': data['temperature'],
	'set_point': data['set_point'],
	'status': data['status'],
	'mode': data['mode'],
	'rssi': data['rssi']
	}
