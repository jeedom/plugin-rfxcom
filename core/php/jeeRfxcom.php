<?php

/* This file is part of Jeedom.
*
* Jeedom is free software: you can redistribute it and/or modify
* it under the terms of the GNU General Public License as published by
* the Free Software Foundation, either version 3 of the License, or
* (at your option) any later version.
*
* Jeedom is distributed in the hope that it will be useful,
* but WITHOUT ANY WARRANTY; without even the implied warranty of
* MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
* GNU General Public License for more details.
*
* You should have received a copy of the GNU General Public License
* along with Jeedom. If not, see <http://www.gnu.org/licenses/>.
*/
require_once dirname(__FILE__) . "/../../../../core/php/core.inc.php";
if (!jeedom::apiAccess(init('apikey'), 'rfxcom')) {
	echo __('Vous n\'etes pas autorisé à effectuer cette action', __FILE__);
	die();
}
if (isset($_GET['test'])) {
	echo 'OK';
	die();
}
$result = json_decode(file_get_contents("php://input"), true);

log::add('rfxcom','debug',json_encode($result));
if (!is_array($result)) {
	die();
}

if (isset($result['include_mode'])) {
	config::save('include_mode', $result['include_mode'], 'rfxcom');
	event::add('rfxcom::include_mode', array('state' => $result['include_mode']));
	die();
}

if (isset($result['devices'])) {
	foreach ($result['devices'] as $key => $datas) {
		$rfxcom = rfxcom::byLogicalId($datas['id'], 'rfxcom');
		if (!is_object($rfxcom)) {
			$rfxcom = rfxcom::createFromDef($datas);
			if (!is_object($rfxcom)) {
				log::add('rfxcom', 'debug', __('Aucun équipement trouvé pour : ', __FILE__) . secureXSS($datas['id']));
				continue;
			}
			event::add('jeedom::alert', array(
				'level' => 'warning',
				'page' => 'rfxcom',
				'message' => '',
			));
			event::add('rfxcom::includeDevice', $rfxcom->getId());
		}
		if($rfxcom->getConfiguration('device') == '' && $rfxcom->getConfiguration('device') != $datas['packettype']){
			$rfxcom->setConfiguration('device',$datas['packettype']);
			$rfxcom->save();
		}
		if (!$rfxcom->getIsEnable()) {
			continue;
		}
		if($rfxcom->getConfiguration('packettype::allow') != '' && strpos($rfxcom->getConfiguration('packettype::allow'),$datas['packettype']) === false){
			continue;
		}
		
		if (isset($datas['unitcode'])) {
			$subtype = 'numeric';
			$logicalId = 'bt';
			$value = $datas['cmnd'];
			if($datas['packettype'] == '0x11'){
				$subtype = 'binary';
				if(isset($datas['cmnd'])){
					if(in_array($datas['cmnd'],array(3,4,5))){
						$logicalId = 'gr';
					}
					if(in_array($datas['cmnd'],array(2,5))){
						$subtype = 'numeric';
						$value = $datas['level'];
					}else if($datas['cmnd'] == 3){
						$value = 0;
					}else if($datas['cmnd'] == 4){
						$value = 1;
					}
				}
			}else	if($datas['packettype'] == '0x14'){
				if(isset($datas['cmnd'])){
					if(in_array($datas['cmnd'],array(10))){
						$value = $datas['level'];
					}
				}
			}else	if($datas['packettype'] == '0x1C'){
				if(isset($datas['cmnd'])){
					if(in_array($datas['cmnd'],array(3))){
						$value = $datas['level'];
					}
					if(in_array($datas['cmnd'],array(8))){
						$value = '#'.$datas['R'].$datas['G'].$datas['B'];
					}
				}
			}
			$logicalId .= (isset($datas['unitcode'])) ? $datas['unitcode'] : '1';
			if(isset($datas['groupcode'])){
				$logicalId .= '_'.$datas['groupcode'];
			}
			$cmd = $rfxcom->getCmd('info', $logicalId);
			if (!is_object($cmd)) {
				$cmd = new rfxcomCmd();
				$config = array(
					'name' => $logicalId,
					'type' => 'info',
					'subtype' => $subtype,
					'isVisible' => 1,
					'isHistorized' => 0,
					'logicalId' => $logicalId,
					'eqLogic_id' => $rfxcom->getId(),
					'configuration' => array(
						'repeatEventManagement' => 'always'
					)
				);
				utils::a2o($cmd, $config);
				$cmd->save();
			}
			if (is_object($cmd)) {
				$cmd->event($value);
			}
		}
		
		foreach ($rfxcom->getCmd('info') as $cmd) {
			$logicalId = $cmd->getLogicalId();
			if (!isset($datas[$logicalId])) {
				continue;
			}
			$cmd->event($datas[$logicalId]);
		}
		if(isset($datas['battery'])){
			$rfxcom->batteryStatus($datas['battery']*10+10);
		}
	}
}
