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

logging.debug("Load decoder packet type 0x17 : Fan (Siemens SF01, Itho, LucciAir, SEAV,Westinghouse,Casafan,FT1211R,Novy)")

subtype = {
      "0x00" : "Siemens/Wave Design SF01 - LF959RA50/LF259RB50/LF959RB50 extractor hood (+receive)",
      "0x01" : "Itho CVE RFT (868MHz)",
      "0x02" : "Lucci Air fan",
      "0x03" : "SEAV TXS4",
      "0x04" : "Westinghouse 7226640",
      "0x05" : "Lucci Air DC",
      "0x06" : "Casafan",
      "0x07" : "FT1211R fan controller",
      "0x08" : "Falmec",
      "0x09" : "Lucci Air DCII",
      "0x0A" : "Itho CVE ECO RFT (868MHz + receive)",
      "0x0B" : "Novy"
    }

def parse(message):
	logging.debug("Start decoding packet type 0x17")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
    'id2' : jeedom_utils.dec2hex(message[5]),
	'id2' : jeedom_utils.dec2hex(message[6]),
	'cmnd' : message[7],
	'filler' : int("{0:08b}".format(message[8])[4:],2),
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
	'cmnd': data['cmnd'],
	'rssi': data['rssi']
	}
