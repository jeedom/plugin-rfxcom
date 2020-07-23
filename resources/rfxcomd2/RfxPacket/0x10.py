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

subtype = {
'0x00' : 'X10 lighting',
'0x01' : 'ARC',
'0x02' : 'ELRO AB400D (Flamingo)',
'0x03' : 'Waveman',
'0x04' : 'Chacon EMW200',
'0x05' : 'IMPULS',
'0x06' : 'RisingSun',
'0x07' : 'Philips SBC',
'0x08' : 'Energenie ENER010',
'0x09' : 'Energenie 5-gang',
'0x0A' : 'COCO GDR2-2000R',
'0x0B' : 'HQ COCO-20',
'0x0C' : 'Oase Inscenio FM Master',
}

def parse(message):
	logging.debug("Start decoding packet type 0x10")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'housecode' : jeedom_utils.dec2hex(message[4]),
	'unitcode' : jeedom_utils.dec2hex(message[5]),
	'cmnd' : jeedom_utils.dec2hex(message[6]),
	'filler' : int("{0:08b}".format(message[7])[4:],2),
    'rssi' : int("{0:08b}".format(message[7])[:4],2),
	}

	if data['housecode'] == '0x41' :
		data['housecode'] = 'A'
	elif data['housecode'] == '0x42' :
		data['housecode'] = 'B'
	elif data['housecode'] == '0x43' :
		data['housecode'] = 'C'
	elif data['housecode'] == '0x44' :
		data['housecode'] = 'D'
	elif data['housecode'] == '0x45' :
		data['housecode'] = 'E'
	elif data['housecode'] == '0x46' :
		data['housecode'] = 'F'
	elif data['housecode'] == '0x47' :
		data['housecode'] = 'G'
	elif data['housecode'] == '0x48' :
		data['housecode'] = 'H'
	elif data['housecode'] == '0x49' :
		data['housecode'] = 'I'
	elif data['housecode'] == '0x4A' :
		data['housecode'] = 'J'
	elif data['housecode'] == '0x4B' :
		data['housecode'] = 'K'
	elif data['housecode'] == '0x4C' :
		data['housecode'] = 'L'
	elif data['housecode'] == '0x4D' :
		data['housecode'] = 'M'
	elif data['housecode'] == '0x4E' :
		data['housecode'] = 'N'
	elif data['housecode'] == '0x4F' :
		data['housecode'] = 'O'
	elif data['housecode'] == '0x50' :
		data['housecode'] = 'P'

	data['id'] = (data['housecode']+data['unitcode']).replace('0x','')

	if data['cmnd'] == '0x00' :
		data['cmnd'] = 'Off'
	elif data['cmnd'] == '0x01' :
		data['cmnd'] = 'On'
	elif data['cmnd'] == '0x02' :
		data['cmnd'] = 'Dim'
	elif data['cmnd'] == '0x03' :
		data['cmnd'] = 'Bright'
	elif data['cmnd'] == '0x04' :
		data['cmnd'] = 'Program'
	elif data['cmnd'] == '0x05' :
		data['cmnd'] = 'All/group Off'
	elif data['cmnd'] == '0x06' :
		data['cmnd'] = 'All/group On'
	elif data['cmnd'] == '0x07' :
		data['cmnd'] = 'Chime'
	elif data['cmnd'] == '0xFF' :
		data['cmnd'] = 'Illegal cmnd received'

	if data['subtype'] in subtype :
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'unitcode': data['unitcode'],
	'command': data['cmnd'],
	'rssi': data['rssi']
	}
