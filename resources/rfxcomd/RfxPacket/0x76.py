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
import shared

try:
	from jeedom.jeedom import *
except ImportError:
	print("Error: importing module jeedom.jeedom")
	sys.exit(1)

logging.debug("Load decoder packet type 0x76 : Weather stations (WEATHER1-WEATHER2)")

subtype = {
	"0x01" : "WEATHER1 is Alecto ACH2010 868MHz",
	"0x02" : "WEATHER2 is Alecto WS5500,WH2900,Ventus W830 868MHz",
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
    'directionhigh' :  int.from_bytes(message[6:8], byteorder="big"),
	'av_speedhigh' :  int.from_bytes(message[8:10], byteorder="big"),
	'gusthigh' :  int.from_bytes(message[10:12], byteorder="big"),
	'temperaturehigh' : message[12] << 8,
	'temperaturesign' : '' ,
	'temperaturelow' : message[13],
	'chillhigh' : message[14] << 8,
	'chillsign' : '' ,
	'chilllow' : message[15],
	'humidity' : message[16],
	'humidity_status' : message[17],
	'rainrate' :  int.from_bytes(message[18:19], byteorder="big"),
	'raintotal' :  int.from_bytes(message[20:23], byteorder="big"),
	'uv' : message[23],
	'solar' :  int.from_bytes(message[24:26], byteorder="big"),
	'baro' :  int.from_bytes(message[26:28], byteorder="big"),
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
	'gust': data['gust']*0.1,
	'av_speed': data['av_speed']*0.1,
	'direction': data['direction']*0.1,
	'humidity': data['humidity'],
	'humidity_status': data['humidity_status'],
	'uv': data['uv'],
	'rainrate': data['rainrate'],
	'raintotal': data['raintotal'],
	'baro': data['baro'],
	'solar': data['solar'],
	'forecast': data['forecast'],
	'battery': data['battery'],
	'rssi': data['rssi']
	}
