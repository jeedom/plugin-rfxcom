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

logging.debug("Load decoder packet type 0x76 : Weather stations (WEATHER1-WEATHER2)")

subtype = {
	"0x01" : "WEATHER1 is Alecto ACH2010 (868MHz)",
	"0x02" : "WEATHER2 is Alecto WS5500,WH2900,Ventus W830 (868MHz)",
	"0x03" : "WEATHER3 is ??"
}

def parse(message):
	logging.debug("Start decoding packet type 0x76")

	data = {
	'packetlen' : jeedom_utils.dec2hex(message[0]),
	'packettype' : jeedom_utils.dec2hex(message[1]),
	'subtype' : jeedom_utils.dec2hex(message[2]),
	'seqnbr' : jeedom_utils.dec2hex(message[3]),
	'id1' : jeedom_utils.dec2hex(message[4]),
	'id2' : jeedom_utils.dec2hex(message[5]),
    'directionhigh' : message[6],
	'directionlow' : message[7],
	'av_speedhigh' : message[8],
	'av_speedlow' : message[9],
	'gusthigh' : message[10],
	'gustlow' : message[11],
	'temperaturehigh' : message[12] << 8,
	'temperaturesign' : '' ,
	'temperaturelow' : message[13],
	'chillhigh' : message[14] << 8,
	'chillsign' : '' ,
	'chilllow' : message[15],
	'humidity' : message[16],
	'humidity_status' : message[17],
	'rainratehigh' : message[18],
	'rainratelow' : message[19],
	'raintotal1' : message[20],
	'raintotal2' : message[21],
	'raintotal3' : message[22],
	'uv' : message[23],
	'solarhigh' : message[24],
	'solarlow' : message[25],
	'barohigh' : message[26],
	'barolow' : message[27],
	'forecast' : message[28],
	'rfu1' : message[29],
	'rfu2' : message[30],
	'battery' : (int("{0:08b}".format(message[31])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[32])[:4],2),
	}

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': (data['id1']+data['id2']).replace('0x',''),
	'temperature': data['temperaturesign'] + str(round((data['temperaturehigh'] + data['temperaturelow'])*0.1,2)),
	'chill': data['chillsign'] + str(round((data['chillhigh'] + data['chilllow'])*0.1,2)),
	'gust': round((data['gusthigh'] + data['gustlow'])*0.1,2),
	'av_speed': round((data['av_speedhigh'] + data['av_speedlow'])*0.1,2),
	'direction': round((data['directionhigh'] + data['directionlow'])*0.1,2),
	'humidity': data['humidity'],
	'humidity_status': data['humidity_status'],
	'uv': data['uv'],
	'rainrate': data['rainratehigh'] + data['rainratelow'],
	'raintotal1': data['raintotal1'],
	'raintotal2': data['raintotal2'],
	'raintotal3': data['raintotal3'],
	'baro': data['barohigh'] + data['barolow'],
	'solar': data['solarhigh'] + data['solarlow'],
	'forecast': data['forecast'],
	'battery': data['battery'],
	'rssi': data['rssi']
	}
