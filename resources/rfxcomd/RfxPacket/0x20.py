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

logging.debug("Load decoder packet type 0x20 : Security1 (X10, KD101, Visonic, Meiantech, SA30, SA33, RM174RF)")

subtype = {
	"0x00" : "X10 security door/window sensor",
	"0x01" : "X10 security motion sensor",
	"0x02" : "X10 security remote (no alive packets)",
	"0x03" : "KD101 (no alive packets)",
	"0x04" : "Visonic PowerCode door/window sensor – primary contact (with alive packets)",
	"0x05" : "Visonic PowerCode motion sensor (with alive packets)",
	"0x06" : "Visonic CodeSecure (no alive packets)",
	"0x07" : "Visonic PowerCode door/window sensor – auxiliary contact (no alive packets)",
	"0x08" : "Meiantech,Atlantic",
	"0x09" : "SA30, SA33 (no alive packets)",
	"0x0A" : "RM174RF,RM175RF (no alive packets)",
	"0x0B" : "Ferport TAC"
}

def parse(message):
	logging.debug("Start decoding packet type 0x20")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
    'id2' : jeedom_utils.dec2hex(message[5]),
	'id3' : jeedom_utils.dec2hex(message[6]),
	'status' : message[7],
	'battery' : int("{0:08b}".format(message[8])[4:],2),
    'rssi' : int("{0:08b}".format(message[8])[:4],2),
	}

	data['id'] = (data['id1']+data['id2']+data['id3']).replace('0x','')

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'status': data['status'],
	'battery': data['battery'],
	'rssi': data['rssi']
	}
