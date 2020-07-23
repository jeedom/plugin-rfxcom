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

logging.debug("Load decoder packet type 0x14 : Lighting5 ( LightwaveRF, Siemens, EMW100, BBSB, MDREMOTE,RSL2, OTIO, Livolo, RGB, Aoke relay, Eurodomest, RGB432W, Legrand,Avantek, IT, Kangtai)")

subtype = {
      "0x00" : "LightwaveRF, Siemens (AD protocol)",
      "0x01" : "EMW100 GAO/Everflourish (Transmit only)",
      "0x02" : "BBSB new types",
      "0x03" : "MDREMOTE 106 LED dimmer (Transmit only, received in X10 to get the ID)",
      "0x04" : "Conrad RSL2, OTIO",
      "0x05" : "Livolo Dimmer or On/Off 1-3",
      "0x06" : "RGB TRC02 (2 batt) (Transmit only, received in Type2-LightwaveRF to get the ID)",
      "0x07" : "Aoke Relay (Transmit only, can also be controlled by ARC)",
      "0x08" : "RGB TRC02_2 (3 batt) (Transmit only, received in Lighting4 to get the ID)",
      "0x09" : "Eurodomest (Transmit only)",
      "0x0A" : "Livolo 1-10",
      "0x0B" : "RGB432W (Transmit only, received in Lighting4 to get the ID)",
      "0x0C" : "MDREMOTE 107 LED dimmer (Transmit only, received in X10 to get the ID)",
      "0x0D" : "Legrand CAD",
      "0x0E" : "Avantek (Transmit only, received in Lighting4 to get the ID)",
      "0x0F" : "IT (FA500,PROmax…) (Transmit only)",
      "0x10" : "MDREMOTE 108 LED dimmer (Transmit only, received in Lighting4 to get the ID)",
      "0x11" : "Kangtai,Cotech"
    }

def parse(message):
	logging.debug("Start decoding packet type 0x14")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
    'id2' : jeedom_utils.dec2hex(message[5]),
	'id3' : jeedom_utils.dec2hex(message[6]),
	'unitcode' : message[7],
	'cmnd' : message[8],
	'level' : message[9],
	'filler2' : int("{0:08b}".format(message[10])[4:],2),
    'rssi' : int("{0:08b}".format(message[10])[:4],2),
	}

	data['id'] = (data['id1']+data['id2']+data['id3']).replace('0x','')

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'unitcode': data['unitcode'],
	'cmnd': data['cmnd'],
	'level': (data['level']/15)*100,
	'rssi': data['rssi']
	}
