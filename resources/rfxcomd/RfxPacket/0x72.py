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

logging.debug("Load decoder packet type 0x72 : FS20 (FS20, FHT 8V, FHT80)")

subtype = {
	"0x00" : "FS20",
	"0x01" : "FHT8V valve",
	"0x02" : "FHT80 door/window sensor"
}

def parse(message):
	logging.debug("Start decoding packet type 0x72")

	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'hc1' : message[4],
	'hc2' : message[5],
    'addr' : jeedom_utils.dec2hex(message[6]),
	'cmd1' : message[7],
	'cmd2' : message[8],
	'filler' : int("{0:08b}".format(message[9])[4:],2),
    'rssi' : int("{0:08b}".format(message[9])[:4],2),
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['addr'].replace('0x',''),
	'housecode': data['hc1'] + data['hc2'],
	'cmd1': data['cmd1'],
	'cmd2': data['cmd2'],
	'rssi': data['rssi']
	}
