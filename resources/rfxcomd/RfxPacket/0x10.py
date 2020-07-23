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

logging.debug("Load decoder packet type 0x10 : Lighting1 (X10, ARC, ELRO, Waveman, EMW200, IMPULS,RisingSun, Philips, Energenie, GDR2, HQ, Oase)")

subtype =  {
      "0x00" : "X10 lighting",
      "0x01" : "ARC",
      "0x02" : "ELRO AB400D (Flamingo)",
      "0x03" : "Waveman",
      "0x04" : "Chacon EMW200",
      "0x05" : "IMPULS",
      "0x06" : "RisingSun",
      "0x07" : "Philips SBC",
      "0x08" : "Energenie ENER010",
      "0x09" : "Energenie 5-gang",
      "0x0A" : "COCO GDR2-2000R",
      "0x0B" : "HQ COCO-20",
      "0x0C" : "Oase Inscenio FM Master"
    }

def parse(message):
	logging.debug("Start decoding packet type 0x10")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'housecode' : message[4],
	'unitcode' : jeedom_utils.dec2hex(message[5]),
	'cmnd' : jeedom_utils.dec2hex(message[6]),
	'filler' : int("{0:08b}".format(message[7])[4:],2),
    'rssi' : int("{0:08b}".format(message[7])[:4],2),
	}

	data['id'] = (data['housecode']+data['unitcode']).replace('0x','')

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : packetype,
	'subtype' : data['subtype'],
	'id': data['id'],
	'housecode': data['housecode'],
	'unitcode': data['unitcode'],
	'cmnd': data['cmnd'],
	'rssi': data['rssi']
	}
