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
		config::save('port', 'none', 'rfxcom');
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

	if (init('action') == 'uploadConfRfxcom') {
		$uploaddir = dirname(__FILE__) . '/../config';
		if (!file_exists($uploaddir)) {
			mkdir($uploaddir);
		}
		$uploaddir .= '/devices/';
		if (!file_exists($uploaddir)) {
			mkdir($uploaddir);
		}
		if (!file_exists($uploaddir)) {
			throw new Exception(__('Répertoire d\'upload non trouvé : ', __FILE__) . $uploaddir);
		}
		if (!isset($_FILES['file'])) {
			throw new Exception(__('Aucun fichier trouvé. Vérifier paramètre PHP (post size limit)', __FILE__));
		}
		if (filesize($_FILES['file']['tmp_name']) > 2000000) {
			throw new Exception(__('Le fichier est trop gros (miximum 2mo)', __FILE__));
		}
		if (!is_json(file_get_contents($_FILES['file']['tmp_name']))) {
			throw new Exception(__('Le fichier json est invalide', __FILE__));
		}
		if (!move_uploaded_file($_FILES['file']['tmp_name'], $uploaddir . '/' . $_FILES['file']['name'])) {
			throw new Exception(__('Impossible de déplacer le fichier temporaire', __FILE__));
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
