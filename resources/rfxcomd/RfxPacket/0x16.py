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

logging.debug("Load decoder packet type 0x16 : Chime (Byron SX, Byron MP001, SelectPlus, Envivo, Alfawise)")

subtype = {
      "0x00" : "Byron SX",
      "0x01" : "Byron MP001",
      "0x02" : "SelectPlus",
      "0x04" : "Envivo",
      "0x03" : "Byron BY",
      "0x05" : "Alfawise, dBell"
    }

def parse(message):
	logging.debug("Start decoding packet type 0x16")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
    'id2' : jeedom_utils.dec2hex(message[5]),
	'sound' : message[6],
	'filler' : int("{0:08b}".format(message[7])[4:],2),
    'rssi' : int("{0:08b}".format(message[7])[:4],2),
	}

	data['id'] = (data['id1']+data['id2']).replace('0x','')

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'sound': data['sound'],
	'rssi': data['rssi']
	}
