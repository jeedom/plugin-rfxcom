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

logging.debug("Load decoder packet type 0x58 : Date/time sensors")

subtype = {
	"0x01" : "DT1 is RTGR328N, RTGR383"
}

def parse(message):
	logging.debug("Start decoding packet type 0x58")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
	'id2' : jeedom_utils.dec2hex(message[5]),
    'yy' : message[6],
	'mm' : message[7],
	'dd' : message[8],
	'dow' : message[9],
	'hr' : message[10],
	'min' : message[11],
	'sec' : message[12],
	'battery' : (int("{0:08b}".format(message[13])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[13])[:4],2),
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': (data['id1']+data['id2']).replace('0x',''),
	'yy': data['yy'],
	'mm': data['mm'],
	'dd': data['dd'],
	'dow': data['dow'],
	'hr': data['hr'],
	'min': data['min'],
	'sec': data['sec'],
	'battery': data['battery'],
	'rssi': data['rssi']
	}
