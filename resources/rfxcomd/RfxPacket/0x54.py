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

logging.debug("Load decoder packet type 0x54 : Temperature, humidity and barometric sensors")

subtype = {
	"0x01" : "THB1 is BTHR918, BTHGN129",
	"0x02" : "THB2 is BTHR918N, BTHR968"
}

def parse(message):
	logging.debug("Start decoding packet type 0x54")
	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
	'id2' : jeedom_utils.dec2hex(message[5]),
    'temperaturehigh' : message[6] << 8,
	'temperaturesign' : '' ,
	'temperaturelow' : message[7],
	'humidity' : message[8],
	'humidity_status' : message[9],
	'baro1' : message[10],
	'baro2' : message[11],
	'forecast' : message[12],
	'battery_level' : (int("{0:08b}".format(message[13])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[13])[:4],2),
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
	'temperature': data['temperature'],
	'humidity': data['humidity'],
	'humidity_status': data['humidity_status'],
	'baro': data['baro'],
	'forecast': data['forecast'],
	'battery_level': data['battery_level'],
	'rssi': data['rssi']
	}
