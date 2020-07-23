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

logging.debug("Load decoder packet type 0x13 : Lighting4 (PT2262)")

subtype = {
      "0x00" : "PT2262, EV1527 (433.92MHz)"
    }

def parse(message):
	logging.debug("Start decoding packet type 0x13")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'cmd1' : jeedom_utils.dec2hex(message[4]),
	'cmd2' : jeedom_utils.dec2hex(message[5]),
    'cmd3' : jeedom_utils.dec2hex(message[6]),
	'pulseHigh' : message[7],
	'pulseLow' : message[8],
	'filler' : int("{0:08b}".format(message[9])[4:],2),
    'rssi' : int("{0:08b}".format(message[9])[:4],2),
	}

	data['id'] = (data['cmd1']+data['cmd2']+data['cmd3']).replace('0x','')

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'pulse': (data['pulseHigh']*256+data['pulseHigh'])*4,
	'rssi': data['rssi']
	}
