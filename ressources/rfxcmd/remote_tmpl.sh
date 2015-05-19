#!/bin/bash
data=""
for var in "$@"
do
	data="${data}${var}&"
done	
curl -G -k -s "#ip_master#/plugins/rfxcom/core/php/jeeRfxcom.php" -d "apikey=#apikey#&${data}"
exit 0