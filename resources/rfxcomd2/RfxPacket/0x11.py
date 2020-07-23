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

logging.debug("Load decoder packet type 0x11 : Lighting2 (AC,HEU, Kambrook) ")

subtype = {
'0x00' : 'AC (KlikAanKlikUit,HomeEasyUK,Chacon,NEXA,Intertechno…)',
'0x01' : 'HomeEasy EU',
'0x02' : 'ANSLUT',
'0x03' : 'Kambrook RF3672 (Australia)',
}

def parse(message):
	logging.debug("Start decoding packet type 0x11")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(int("{0:08b}".format(message[4])[6:],2)),
	'filler1' : jeedom_utils.dec2hex(int("{0:08b}".format(message[4])[:6],2)),
    'id2' : jeedom_utils.dec2hex(message[5]),
	'id3' : jeedom_utils.dec2hex(message[6]),
	'id4' : jeedom_utils.dec2hex(message[7]),
	'unitcode' : jeedom_utils.dec2hex(message[8]),
	'cmnd' : jeedom_utils.dec2hex(message[9]),
	'level' : message[10],
	'filler2' : int("{0:08b}".format(message[11])[4:],2),
    'rssi' : int("{0:08b}".format(message[11])[:4],2),
	}

	data['id'] = (data['id1']+data['id2']+data['id3']+data['id4']).replace('0x','')

	if jeedom_utils.dec2hex(message[9]) == '0x00' :
		data['cmnd'] = 'Off'
	elif jeedom_utils.dec2hex(message[9]) == '0x01' :
		data['cmnd'] = 'On'
	elif jeedom_utils.dec2hex(message[9]) == '0x02' :
		data['cmnd'] = 'set level '
	elif jeedom_utils.dec2hex(message[9]) == '0x03' :
		data['cmnd'] = 'Group Off'
	elif jeedom_utils.dec2hex(message[9]) == '0x04' :
		data['cmnd'] = 'Group On'
	elif jeedom_utils.dec2hex(message[9]) == '0x05' :
		data['cmnd'] = 'Set group level'

	if data['subtype'] in subtype :
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'unitcode': data['unitcode'],
	'command': data['cmnd'],
	'dimlevel': (data['level']/15)*100,
	'rssi': data['rssi']
	}
