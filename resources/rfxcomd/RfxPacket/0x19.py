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

logging.debug("Load decoder packet type 0x19 : Blinds1 (RollerTrol,Hasta,A-OK,Raex, Media Mount, DC)")

subtype = {
      "0x00" : "BlindsT0 = Bofu, RollerTrol, Hasta new, Louvolite (receive with BlindsT0 enabled, only in Type2)",
      "0x01" : "BlindsT1 = Hasta old (receive with BlindsTx enabled)",
      "0x02" : "BlindsT2 = A-OK RF01 (receive with BlindsTx enabled)",
      "0x04" : "BlindsT4 = Raex YR1326 (receive with BlindsTx enabled only in Type2)",
      "0x05" : "BlindsT5 = Media Mount (not received)",
      "0x03" : "BlindsT3 = A-OK AC114/AC123/Motorlux (receive with BlindsTx enabled)",
      "0x06" : "BlindsT6 = DC106/Rohrmotor24-RMF/Yooda/Dooya/ ESMO/Brel/Quitidom",
      "0x07" : "BlindsT7 = Forest (not received)",
      "0x08" : "BlindsT8 = Chamberlain CS4330CN (not received)",
      "0x09" : "BlindsT9 = Sunpery/BTX (not received)",
      "0x0A" : "BlindsT10 = Dolat DLM-1, Topstar (not received)",
      "0x0B" : "BlindsT11 = ASP (receive with BlindsTx enabled)",
      "0x0C" : "BlindsT12 = Confexx CNF24-2435 (not received)",
      "0x0D" : "BlindsT13 = Screenline (not received)",
      "0x0E" : "BlindsT14 = Hualite (receive with BlindsTx enabled)",
      "0x0F" : "BlindsT15 = Motostar (not received)",
      "0x10" : "BlindsT16 = Zemismart (not received)",
      "0x11" : "BlindsT17 = Gaposa (receive with BlindsTx enabled)",
      "0x12" : "BlindsT18 = Cherubini (receive with BlindsTx enabled)"
    }

def parse(message):
	logging.debug("Start decoding packet type 0x19")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
    'id2' : jeedom_utils.dec2hex(message[5]),
	'id2' : jeedom_utils.dec2hex(message[6]),
	'unitcode' : int("{0:08b}".format(message[7])[4:],2),
	'id4' : jeedom_utils.dec2hex(int("{0:08b}".format(message[7])[:4],2)),
	'cmnd' : message[8],
	'filler' : int("{0:08b}".format(message[9])[4:],2),
    'rssi' : int("{0:08b}".format(message[9])[:4],2),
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
	'rssi': data['rssi']
	}
