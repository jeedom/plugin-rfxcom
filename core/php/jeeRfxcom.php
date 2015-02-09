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

if ((php_sapi_name() != 'cli' || isset($_SERVER['REQUEST_METHOD']) || !isset($_SERVER['argc'])) && (config::byKey('api') != init('apikey') && init('apikey') != '') ) {
    connection::failed();
    echo 'Clef API non valide, vous n\'êtes pas autorisé à effectuer cette action (jeeZwave)';
    die();
}

if (isset($argv)) {
    foreach ($argv as $arg) {
        $argList = explode('=', $arg);
        if (isset($argList[0]) && isset($argList[1])) {
            $_GET[$argList[0]] = $argList[1];
        }
    }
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
        log::add('rfxcom', 'debug', 'Aucun équipement trouvé pour : ' . $_GET['id']);
        die();
    }
}

$convert = array(
    'panic' => 1,
    'alarm' => 1,
    'motion' => 1,
    'normal' => 0,
    'no motion' => 0,
    'no' => 0,
    'arm' => 1,
    'disarm' => 0,
    );

if ($_GET['packettype'] == 10 || $_GET['packettype'] == 11 || $_GET['packettype'] == 15 || $_GET['packettype'] == 16 || $_GET['packettype'] == 17 || $_GET['packettype'] == 19) {
    $logicalId = ($_GET['command'] == 'Group') ? 'gr' : 'bt';
    $logicalId .= (isset($_GET['unitcode'])) ? $_GET['unitcode'] : '1';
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
            'logicalId' => $logicalId
            );
        $cmd->setEqLogic_id($rfxcom->getId());
        utils::a2o($cmd, $config);
        $cmd->save();
    }
    if (is_object($cmd)){
        $cmd->event($value);
    }
}

if(isset($_GET['status']) && strpos($_GET['status'], 'Batlow') !== false){
    $cmd = $rfxcom->getCmd('info','battery');
    if(is_object($cmd)){
        $cmd->event(0);
        if ($rfxcom->getConfiguration('noBatterieCheck') != 1) {
            $rfxcom->batteryStatus(0);
        }
    }
    die();
}

foreach ($rfxcom->getCmd('info') as $cmd) {
    $logicalId = $cmd->getLogicalId();
    if (isset($_GET[$logicalId])) {
        if ($logicalId == 'battery') {
            if ($cmd->execCmd(null, 2) !== $cmd->formatValue($_GET[$logicalId] * 10)) {
                $cmd->setCollectDate('');
                $cmd->event($_GET[$logicalId] * 10);
            }
        } elseif ($logicalId == 'signal') {
            if ($cmd->execCmd(null, 2) !== $cmd->formatValue($_GET[$logicalId])) {
                $cmd->setCollectDate('');
                $cmd->event($_GET[$logicalId]);
            }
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