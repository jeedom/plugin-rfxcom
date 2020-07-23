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

logging.debug("Load decoder packet type 0x1E : Edisio")

subtype = {
  "0x00" : "Gira remote, wall switch",
  "0x01" : "Insta remote, wall switch"
}

def parse(message):
	logging.debug("Start decoding packet type 0x1E")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
    'id2' : jeedom_utils.dec2hex(message[5]),
	'groupcode' : message[6],
	'unitcode' : message[7],
	'cmnd' : message[8],
	'cmndtime' : int("{0:08b}".format(message[9])[4:],2),
	'filler1' : int("{0:08b}".format(message[9])[:4],2),
	'filler2' : int("{0:08b}".format(message[10])[4:],2),
    'rssi' : int("{0:08b}".format(message[10])[:4],2),
	}

	data['id'] = (data['id1']+data['id2']).replace('0x','')

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'groupcode': data['groupcode'],
	'unitcode': data['unitcode'],
	'cmnd': data['cmnd'],
	'rssi': data['rssi']
	}
