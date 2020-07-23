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
	'id3' : jeedom_utils.dec2hex(message[6]),
	'id4' : jeedom_utils.dec2hex(message[7]),
	'id5' : jeedom_utils.dec2hex(message[8]),
	'id6' : jeedom_utils.dec2hex(message[9]),
	'id7' : jeedom_utils.dec2hex(message[10]),
	'id8' : jeedom_utils.dec2hex(message[11]),
	'id9' : jeedom_utils.dec2hex(message[12]),
	'id10' : jeedom_utils.dec2hex(message[13]),
	'id11' : jeedom_utils.dec2hex(message[14]),
	'id12' : jeedom_utils.dec2hex(message[15]),
	'id13' : jeedom_utils.dec2hex(message[16]),
	'id14' : jeedom_utils.dec2hex(message[17]),
	'id15' : jeedom_utils.dec2hex(message[18]),
	'id16' : jeedom_utils.dec2hex(message[19]),
	'id17' : jeedom_utils.dec2hex(message[20]),
	'id18' : jeedom_utils.dec2hex(message[21]),
	'id19' : jeedom_utils.dec2hex(message[22]),
	'id20' : jeedom_utils.dec2hex(message[23]),
	'id21' : jeedom_utils.dec2hex(message[24]),
	'id22' : jeedom_utils.dec2hex(message[25]),
	'id23' : jeedom_utils.dec2hex(message[26]),
	'id24' : jeedom_utils.dec2hex(message[27]),
	'battery' : int("{0:08b}".format(message[28])[4:],2),
    'rssi' : int("{0:08b}".format(message[28])[:4],2),
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return None
