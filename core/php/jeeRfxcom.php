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

if (!jeedom::apiAccess(init('apikey'))) {
	connection::failed();
	echo 'Clef API non valide, vous n\'êtes pas autorisé à effectuer cette action (jeeRfxcom)';
	die();
}

if (isset($_GET['test'])) {
	echo 'OK';
	die();
}

if (!isset($_GET['id'])) {
	if (isset($_GET['housecode']) && isset($_GET['unitcode'])) {
		$_GET['id'] = $_GET['housecode'] . $_GET['unitcode'];
	} else {
		die();
	}
}

$rfxcom = rfxcom::byLogicalId($_GET['id'], 'rfxcom');
if (!is_object($rfxcom)) {
	$rfxcom = rfxcom::createFromDef($_GET);
	if (!is_object($rfxcom)) {
		log::add('rfxcom', 'debug', 'Aucun équipement trouvé pour : ' . secureXSS($_GET['id']));
		die();
	}
	event::add('jeedom::alert', array(
		'level' => 'warning',
		'page' => 'rfxcom',
		'message' => '',
	));
	event::add('rfxcom::includeDevice', $rfxcom->getId());
}

$convert = array(
	'alarm' => 1,
	'motion' => 1,
	'normal' => 0,
	'no_motion' => 0,
	'no' => 0,
	'arm' => 1,
	'arm_away' => 1,
	'disarm' => 0,
	'light_1_on' => 1,
	'light_1_off' => 0,
	'light_2_on' => 1,
	'light_2_off' => 0,
	'normal_delayed' => 0,
	'end_panic' => 0,
	'panic' => 1,
	'alarm_delayed' => 1,
	'light_detected' => 1,
	'dark_detected' => 0,
	'normal_tamper' => 0,
	'normal_delayed_tamper' => 1,
	'alarm_tamper' => 1,
	'motion_tamper' => 1,
	'no_motion_tamper' => 0,
);

$convert_logicalid = array(
	'arm' => 'arm',
	'disarm' => 'arm',
	'arm_away' => 'arm',
	'light_1_on' => 'light_1',
	'light_1_off' => 'light_1',
	'light_2_on' => 'light_2',
	'light_2_off' => 'light_2',
	'light_2_on' => 'light_2',
	'light_2_off' => 'light_2',
	'panic' => 'panic',
	'end_panic' => 'panic',
);

if (isset($_GET['time_between_message'])) {
	$rfxcom->setConfiguration('time_between_message', $_GET['time_between_message']);
	$rfxcom->save();
}

if ($_GET['packettype'] == 10 || $_GET['packettype'] == 11 || $_GET['packettype'] == 14 || $_GET['packettype'] == 15 || $_GET['packettype'] == 16 || $_GET['packettype'] == 17 || $_GET['packettype'] == 19) {
	$logicalId = (strpos($_GET['command'], 'Group') !== false) ? 'gr' : 'bt';
	$logicalId .= (isset($_GET['unitcode'])) ? $_GET['unitcode'] : '1';
	if (!isset($_GET['command'])) {
		$_GET['command'] = 'On';
	}
	if ($_GET['command'] == 'Group') {
		$value = $_GET['dimlevel'];
	} else {
		if ($_GET['command'] == 'On' || $_GET['command'] == 'Group_On') {
			$value = (isset($_GET['dimlevel'])) ? $_GET['dimlevel'] : 1;
		} else {
			$value = 0;
		}
	}
	$cmd = $rfxcom->getCmd('info', $logicalId);
	if (!is_object($cmd) && config::byKey('autoDiscoverEqLogic', 'rfxcom') != 0) {
		$cmd = new rfxcomCmd();
		$config = array(
			'name' => $logicalId,
			'type' => 'info',
			'subtype' => 'binary',
			'isVisible' => 1,
			'isHistorized' => 0,
			'unite' => '',
			'eventOnly' => 1,
			'logicalId' => $logicalId,
		);
		$cmd->setEqLogic_id($rfxcom->getId());
		utils::a2o($cmd, $config);
		$cmd->save();
	}
	if (is_object($cmd)) {
		$cmd->event($value);
	}

	$logicalId = "toggle_bt" . $_GET['unitcode'] . "_" . $_GET['command'];
	$cmd = $rfxcom->getCmd('info', $logicalId);
	if (is_object($cmd) == 1) {
		$cmd->event($cmd->execCmd() == 0 ? 1 : 0);
	}
}

if (isset($_GET['status']) && strpos($_GET['status'], 'Batlow') !== false) {
	$cmd = $rfxcom->getCmd('info', 'battery');
	if (is_object($cmd)) {
		$cmd->event(0);
		if ($rfxcom->getConfiguration('noBatterieCheck') != 1) {
			$rfxcom->batteryStatus(0);
		}
	}
	die();
}

if (isset($_GET['status']) && isset($convert_logicalid[strtolower(trim($_GET['status']))])) {
	$_GET[$convert_logicalid[strtolower(trim($_GET['status']))]] = trim($_GET['status']);
}

foreach ($rfxcom->getCmd('info') as $cmd) {
	$logicalId = $cmd->getLogicalId();
	if (isset($_GET[$logicalId])) {
		if ($logicalId == 'battery') {
			$batteryLevel = $_GET[$logicalId] * 10;
			if ($batteryLevel >= 90) {
				$batteryLevel = 100;
			}
			$cmd->event($batteryLevel);
			if ($rfxcom->getIsEnable() == 1 && $rfxcom->getConfiguration('noBatterieCheck', 0) != 1) {
				$rfxcom->batteryStatus($batteryLevel);
			}
		} elseif ($logicalId == 'signal') {
			$cmd->event($_GET[$logicalId]);
		} else {
			$value = trim($_GET[$logicalId]);
			if ($value == '$') {
				continue;
			}
			if (isset($convert[strtolower($value)])) {
				$value = $convert[strtolower($value)];
			}
			$cmd->event($value);
		}
	}
}