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

logging.debug("Load decoder packet type 0x55 : Rain sensors")

subtype = {
	"0x01" : "RAIN1 is RGR126/682/918/928",
	"0x02" : "RAIN2 is PCR800",
	"0x03" : "RAIN3 is TFA/Honeywell TS906",
	"0x04" : "RAIN4 is UPM RG700",
	"0x05" : "RAIN5 is WS2300",
	"0x06" : "RAIN6 is La Crosse TX5",
	"0x07" : "RAIN7 is Alecto WS4500, Auriol H13726, Hama EWS1500, Meteoscan W155/W160, Ventus WS155",
	"0x08" : "RAIN8 is Davis",
	"0x09" : "RAIN9 is TFA 30.3233.01"
}

def parse(message):
	logging.debug("Start decoding packet type 0x55")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
	'id2' : jeedom_utils.dec2hex(message[5]),
    'rainratehigh' : message[6],
	'rainratelow' : message[7],
	'raintotal1' : message[8],
	'raintotal2' : message[9],
	'raintotal3' : message[10],
	'battery_level' : (int("{0:08b}".format(message[11])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[11])[:4],2),
	}

	if "{0:08b}".format(message[6])[7] == 1 :
		data['temperaturesign'] = '-'
	data['temperature'] = data['temperaturesign'] + str((data['temperaturehigh'] + data['temperaturelow'])*0.1)
	data['baro'] = data['baro1'] + data['baro2']
	data['id'] = (data['id1']+data['id2']).replace('0x','')

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'rainratehigh': data['rainratehigh'],
	'rainratelow': data['rainratelow'],
	'raintotal1': data['raintotal1'],
	'raintotal2': data['raintotal2'],
	'raintotal3': data['raintotal3'],
	'battery_level': data['battery_level'],
	'rssi': data['rssi']
	}
