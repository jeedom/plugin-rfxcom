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

logging.debug("Load decoder packet type 0x52 : Temperature and humidity sensors")

subtype = {
'0x01' : 'TH1 is THGN122/123, THGN132, THGR122/228/238/268',
'0x02' : 'TH2 is THGR810, THGN800, THGN801',
'0x03' : 'TH3 is RTGR328, THGN318, RTGR368, RTGR383',
'0x04' : 'TH4 is THGR328',
'0x05' : 'TH5 is WTGR800',
'0x06' : 'TH6 is THGR918/928, THGRN228, THGN500',
'0x07' : 'TH7 is TFA TS34C/Cresta/Honeywell TS33C',
'0x08' : 'TH8 is WT260,WT260H,WT440H,WT450,WT450H',
'0x09' : 'TH9 is Viking 02035,02038 (02035 has no humidity), Proove TSS320, 311501',
'0x0A' : 'TH10 is Rubicson,IW008T,TX95,Xiron-EN6,WH5',
'0x0B' : 'TH11 is EW109, SL109',
'0x0C' : 'TH12 is Imagintronix/Opus XT300 Soil sensor',
'0x0D' : 'TH13 is Alecto WS1700 and compatibles',
'0x0E' : 'TH14 is Alecto WS3500, WS4500, Auriol H13726, Hama EWS1500, Meteoscan W155/W160,Ventus WS155',
}

def parse(message):
	logging.debug("Start decoding packet type 0x52")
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
	'humidity_status' : '',
	'battery_level' : (int("{0:08b}".format(message[10])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[10])[:4],2),
	}

	if jeedom_utils.dec2hex(message[9]) == '0x00' :
		data['humidity_status'] = 'normal'
	elif jeedom_utils.dec2hex(message[9]) == '0x01' :
		data['humidity_status'] = 'comfort'
	elif jeedom_utils.dec2hex(message[9]) == '0x02' :
		data['humidity_status'] = 'dry'
	elif jeedom_utils.dec2hex(message[9]) == '0x03' :
		data['humidity_status'] = 'wet'

	if "{0:08b}".format(message[6])[7] == 1 :
		data['temperaturesign'] = '-'
	data['temperature'] = data['temperaturesign'] + str((data['temperaturehigh'] + data['temperaturelow'])*0.1)
	data['id'] = (data['id1']+data['id2']).replace('0x','')

	if data['subtype'] in subtype :
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))
	
	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'temperature': data['temperature'],
	'humidity': data['humidity'],
	'humidity_status': data['humidity_status'],
	'battery_level': data['battery_level'],
	'rssi': data['rssi']
	}
