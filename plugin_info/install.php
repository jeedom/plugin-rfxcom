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

require_once dirname(__FILE__) . '/../../../core/php/core.inc.php';

function rfxcom_install() {
	if (config::byKey('api::rfxcom::mode') == '') {
		config::save('api::rfxcom::mode', 'localhost');
	}
}

function rfxcom_update() {
	if (config::byKey('api::rfxcom::mode') == '') {
		config::save('api::rfxcom::mode', 'localhost');
	}
	foreach (eqLogic::byType('rfxcom') as $eqLogic) {
		foreach ($eqLogic->getCmd('action') as $cmd) {
			if($cmd->getLogicalId() == '' && $cmd->getConfiguration('logicalId') == '' || $cmd->getConfiguration('message') != '' ){
				continue;
			}
			if($cmd->getLogicalId() != ''){
				$cmd->setConfiguration('message',$cmd->getLogicalId());
			}
			if($cmd->getConfiguration('logicalId') != ''){
				$cmd->setConfiguration('message',$cmd->getConfiguration('logicalId'));
			}
			$cmd->setConfiguration('logicalId','');
			$cmd->setLogicalId('');
			$cmd->save(true);
		}
		foreach ($eqLogic->getCmd('info') as $cmd) {
			if(in_array($cmd->getLogicalId(),array('battery','signal'))){
				$cmd->remove();
			}
		}
	}
}

function rfxcom_remove() {
	
}

?>
