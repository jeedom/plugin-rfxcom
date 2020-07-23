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

logging.debug("Load decoder packet type 0x50 : Temperature sensors")

subtype = {
	"0x01" : "TEMP1 is THR128/138, THC138, Davis",
	"0x02" : "TEMP2 is THC238/268,THN132,THWR288,THRN122,THN122,AW129/131,THN129",
	"0x03" : "TEMP3 is THWR800",
	"0x04" : "TEMP4 is RTHN318",
	"0x05" : "TEMP5 is La Crosse TX2, TX3, TX4, TX17",
	"0x06" : "TEMP6 is TS15C. UPM temp only",
	"0x07" : "TEMP7 is Viking 02811/02813, Proove TSS330, 311346",
	"0x08" : "TEMP8 is La Crosse WS2300",
	"0x09" : "TEMP9 is Rubicson, Auriol Z31055B-TX, WSD10",
	"0x0A" : "TEMP10 is TFA 30.3133, 30.3056, 30.3160 pool sensor",
	"0x0B" : "TEMP11 is WT0122"
}

def parse(message):
	logging.debug("Start decoding packet type 0x50")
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
	'battery_level' : (int("{0:08b}".format(message[8])[4:],2)+1)*10,
    'rssi' : int("{0:08b}".format(message[9])[:4],2),
	}

	if "{0:08b}".format(message[6])[7] == 1 :
		data['temperaturesign'] = '-'
	data['temperature'] = data['temperaturesign'] + str((data['temperaturehigh'] + data['temperaturelow'])*0.1)
	data['id'] = (data['id1']+data['id2']).replace('0x','')

	if data['subtype'] in subtype:
		logging.debug("Subtype = "+subtype[data['subtype']])
	logging.debug("Data : "+str(data))

	return {
	'packettype' : data['packettype'],
	'subtype' : data['subtype'],
	'id': data['id'],
	'temperature': data['temperature'],
	'battery_level': data['battery_level'],
	'rssi': data['rssi']
	}
