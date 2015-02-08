#!/bin/bash
data=""
for var in "$@"
do
	data="${data}${var}&"
done	
curl -G -s "#ip_master#/plugins/rfxcom/core/php/jeeRfxcom.php" -d "apikey=#apikey#" --data-urlencode "${data}" &
exit 0