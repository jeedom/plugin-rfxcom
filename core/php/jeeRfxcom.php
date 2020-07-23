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
		if (!isset($datas['id'])) {
			if (isset($datas['housecode']) && isset($datas['unitcode'])) {
				$datas['id'] = $datas['housecode'] . $datas['unitcode'];
			} else {
				continue;
			}
		}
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
		if (!$rfxcom->getIsEnable()) {
			continue;
		}
		if (in_array($datas['packettype'],array('0x10','0x11','0x12','0x14','0x19','0x1C'))) {
			$logicalId = 'bt';
			$value = $datas['cmnd'];
			if(in_array($datas['packettype'],array('0x11')) && isset($datas['cmnd']) && in_array($datas['cmnd'],array(3,4))){
				$logicalId = 'gr';
				$value = $datas['level'];
			}
			if(isset($datas['unitcode'])){
				$logicalId .= $datas['unitcode'];
			}elseif(isset($datas['channel'])){
				$logicalId .= $datas['channel'];
			}else{
				$logicalId .= '1';
			}
			if(isset($datas['groupcode'])){
				$logicalId .= '_'.$datas['groupcode'];
			}
			$cmd = $rfxcom->getCmd('info', $logicalId);
			if (!is_object($cmd)) {
				$cmd = new rfxcomCmd();
				$config = array(
					'name' => $logicalId,
					'type' => 'info',
					'subtype' => 'numeric',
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
			if ($logicalId == 'battery') {
				$rfxcom->batteryStatus($datas[$logicalId]);
			}
			$cmd->event($datas[$logicalId]);
		}
	}
}
