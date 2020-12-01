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

logging.debug("Load decoder packet type 0x30 : Remote control and IR (ATI, Medion, PC Remote)")

subtype = {
	"0x00" : "ATI Remote Wonder",
	"0x01" : "ATI Remote Wonder Plus",
	"0x02" : "Medion Remote",
	"0x03" : "X10 PC Remote",
	"0x04" : "ATI Remote Wonder II receive only"
}

def parse(message):
	logging.debug("Start decoding packet type 0x30")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id' : jeedom_utils.dec2hex(message[4]),
    'cmnd' : message[5],
	'toggle' : int("{0:08b}".format(message[6])[7:],2),
	'cmndtype' : int("{0:08b}".format(message[6])[4:7],2),
    'rssi' : int("{0:08b}".format(message[6])[:4],2),
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'].replace('0x',''),
	'cmnd': data['cmnd'],
	'toggle': data['toggle'],
	'cmndtype': data['cmndtype'],
	'rssi': data['rssi']
	}
