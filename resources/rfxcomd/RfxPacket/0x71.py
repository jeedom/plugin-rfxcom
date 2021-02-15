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

logging.debug("Load decoder packet type 0x71 : RFXMeter")

subtype = {
	"0x00" : "normal data packet",
	"0x01" : "new interval time set.",
	"0x02" : "calibrate value in count in usec count2, 2 high bits indicated the channel",
	"0x03" : "new address set",
	"0x04" : "counter value reset mode within 5 seconds count2, 2 high bits indicated the channel",
	"0x0B" : "counter value reset executed",
	"0x0C" : "set interval mode within 5 seconds",
	"0x0D" : "calibration mode within 5 seconds count2 2 high bits indicated the channel",
	"0x0E" : "set address mode within 5 seconds",
	"0x0F" : "identification packet"
}

def parse(message):
	logging.debug("Start decoding packet type 0x71")

	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
	'id2' : jeedom_utils.dec2hex(message[5]),
    'count1' : message[6],
	'count2' : message[7],
	'count3' : message[8],
	'count4' : message[9],
	'filler' : int("{0:08b}".format(message[10])[4:],2),
    'rssi' : int("{0:08b}".format(message[10])[:4],2),
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': (data['id1']+data['id2']).replace('0x',''),
	'count': data['count1']+data['count2']+data['count3']+data['count4'],
	'rssi': data['rssi']
	}
