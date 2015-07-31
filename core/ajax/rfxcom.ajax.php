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

try {
	require_once dirname(__FILE__) . '/../../../../core/php/core.inc.php';
	include_file('core', 'authentification', 'php');

	if (!isConnect('admin')) {
		throw new Exception('401 Unauthorized');
	}

	if (init('action') == 'restartDeamon') {
		config::save('allowStartDeamon', 1, 'rfxcom');
		$port = config::byKey('port', 'rfxcom', 'none');
		if ($port == 'none') {
			ajax::success();
		}
		rfxcom::stopDeamon();
		if (rfxcom::deamonRunning()) {
			throw new Exception(__('Impossible d\'arrêter le démon', __FILE__));
		}
		log::clear('rfxcmd');
		rfxcom::runDeamon(init('debug', 0));
		ajax::success();
	}

	if (init('action') == 'stopDeamon') {
		rfxcom::stopDeamon();
		if (rfxcom::deamonRunning()) {
			throw new Exception(__('Impossible d\'arrêter le démon', __FILE__));
		}
		config::save('allowStartDeamon', 0, 'rfxcom');
		ajax::success();
	}

	if (init('action') == 'restartSlaveDeamon') {
		if (config::byKey('jeeNetwork::mode') == 'master') {
			$jeeNetwork = jeeNetwork::byId(init('id'));
			if (!is_object($jeeNetwork)) {
				throw new Exception(__('Impossible de trouver l\'esclave : ', __FILE__) . init('id'));
			}
			$jeeNetwork->sendRawRequest('restartDeamon', array('plugin' => 'rfxcom', 'debug' => init('debug', 0)));
		}
		ajax::success();
	}

	if (init('action') == 'stopSlaveDeamon') {
		if (config::byKey('jeeNetwork::mode') == 'master') {
			$jeeNetwork = jeeNetwork::byId(init('id'));
			if (!is_object($jeeNetwork)) {
				throw new Exception(__('Impossible de trouver l\'esclave : ', __FILE__) . init('id'));
			}
			$jeeNetwork->sendRawRequest('stopDeamon', array('plugin' => 'rfxcom'));
		}
		ajax::success();
	}

	if (init('action') == 'changeBattery') {
		if (init('from') == init('to')) {
			throw new Exception(__('La source ne peut etre la cible', __FILE__));
		}
		$from = rfxcom::byId(init('from'));
		if (!is_object($from)) {
			throw new Exception(__('Equipement source non trouvé', __FILE__));
		}
		$to = rfxcom::byId(init('to'));
		if (!is_object($to)) {
			throw new Exception(__('Equipement cible non trouvé', __FILE__));
		}
		$to->setLogicalId($from->getLogicalId());
		$to->save();
		$from->remove();
		ajax::success();
	}

	throw new Exception('Aucune méthode correspondante');
	/*     * *********Catch exeption*************** */
} catch (Exception $e) {
	ajax::error(displayExeption($e), $e->getCode());
}
?>
