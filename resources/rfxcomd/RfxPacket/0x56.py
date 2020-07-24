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

logging.debug("Load decoder packet type 0x56 : Wind sensors")

subtype = {
	"0x01" : "WIND1 is WTGR800",
	"0x02" : "WIND2 is WGR800",
	"0x03" : "WIND3 is STR918, WGR918, WGR928",
	"0x04" : "WIND4 is TFA/Honeywell TS805",
	"0x05" : "WIND5 is UPM WDS500, Davis",
	"0x06" : "WIND6 is WS2300",
	"0x07" : "WIND7 is Alecto WS4500, Auriol H13726, Hama EWS1500, Meteoscan W155/W160,Ventus WS155"
}

def parse(message):
	logging.debug("Start decoding packet type 0x56")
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
	'battery' : (int("{0:08b}".format(message[16])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[16])[:4],2),
	}

	if "{0:08b}".format(message[12])[7] == 1 :
		data['temperaturesign'] = '-'
	if "{0:08b}".format(message[14])[7] == 1 :
		data['chillsign'] = '-'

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
	'battery': data['battery'],
	'rssi': data['rssi']
	}
