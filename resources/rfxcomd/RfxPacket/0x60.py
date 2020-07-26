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

logging.debug("Load decoder packet type 0x60 : CARTELECTRONIC")

subtype = {
	"0x01" : "TIC",
	"0x02" : "Encoder",
	"0x03" : "Linky"
}

def parse(message):
	logging.debug("Start decoding packet type 0x60")
	if jeedom_utils.dec2hex(message[2]) == '0x01' :
		return parse_0x01(message)
	if jeedom_utils.dec2hex(message[2]) == '0x02' :
		return parse_0x02(message)
	if jeedom_utils.dec2hex(message[2]) == '0x03' :
		return parse_0x03(message)
	return None

def parse_0x01(message):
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
    'contract_type' : message[9],
	'counter1_0' : message[10],
	'counter1_1' : message[11],
	'counter1_2' : message[12],
	'counter1_3' : message[13],
	'counter2_0' : message[14],
	'counter2_1' : message[15],
	'counter2_2' : message[16],
	'counter2_3' : message[17],
	'power_H' : message[18],
	'power_L' : message[19],
	'state' : message[20],
	'battery' : (int("{0:08b}".format(message[21])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[21])[:4],2),
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': (data['id1']+data['id2']+data['id3']+data['id4']+data['id5']).replace('0x',''),
	'counter1': data['counter1_0']+data['counter1_1']+data['counter1_2']+data['counter1_3'],
	'counter2': data['counter2_0']+data['counter2_1']+data['counter2_2']+data['counter2_3'],
	'power': (data['power_H']+data['power_L']),
	'state': data['state'],
	'contract_type': data['contract_type'],
	'battery': data['battery'],
	'rssi': data['rssi']
	}

def parse_0x02(message):
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
	'id2' : jeedom_utils.dec2hex(message[5]),
	'id3' : jeedom_utils.dec2hex(message[6]),
	'id4' : jeedom_utils.dec2hex(message[7]),
	'counter1_0' : message[8],
	'counter1_1' : message[9],
	'counter1_2' : message[10],
	'counter1_3' : message[11],
	'counter2_0' : message[12],
	'counter2_1' : message[13],
	'counter2_2' : message[14],
	'counter2_3' : message[15],
	'state' : message[16],
	'battery' : (int("{0:08b}".format(message[17])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[17])[:4],2),
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': (data['id1']+data['id2']+data['id3']+data['id4']).replace('0x',''),
	'counter1': data['counter1_0']+data['counter1_1']+data['counter1_2']+data['counter1_3'],
	'counter2': data['counter2_0']+data['counter2_1']+data['counter2_2']+data['counter2_3'],
	'state': data['state'],
	'battery': data['battery'],
	'rssi': data['rssi']
	}

def parse_0x03(message):
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
	'id2' : jeedom_utils.dec2hex(message[5]),
	'id3' : jeedom_utils.dec2hex(message[6]),
	'id4' : jeedom_utils.dec2hex(message[7]),
	'runidx_0' : message[8],
    'runidx_1' : message[9],
	'runidx_2' : message[10],
	'runidx_3' : message[11],
	'prodidx1_0' : message[12],
	'prodidx1_1' : message[13],
	'prodidx1_2' : message[14],
	'prodidx1_3' : message[15],
	'rfu' : message[16],
	'av_voltage' : message[17],
	'power_H' : message[18],
	'power_L' : message[19],
	'state' : message[20],
	'battery' : (int("{0:08b}".format(message[21])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[21])[:4],2),
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': (data['id1']+data['id2']+data['id3']+data['id4']).replace('0x',''),
	'runidx': data['runidx_0']+data['runidx_1']+data['runidx_2']+data['runidx_3'],
	'prodidx1': data['prodidx1_0']+data['prodidx1_1']+data['prodidx1_2']+data['prodidx1_3'],
	'power': (data['power_H']+data['power_L']),
	'state': data['state'],
	'av_voltage': data['av_voltage']+200,
	'battery': data['battery'],
	'rssi': data['rssi']
	}
