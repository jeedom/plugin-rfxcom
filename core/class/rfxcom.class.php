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

/* * ***************************Includes********************************* */
require_once dirname(__FILE__) . '/../../../../core/php/core.inc.php';

class rfxcom extends eqLogic {
	/*     * *************************Attributs****************************** */

	/*     * ***********************Methode static*************************** */

	public static function createFromDef($_def) {
		if (config::byKey('autoDiscoverEqLogic', 'rfxcom') == 0) {
			return false;
		}
		config::save('autoDiscoverEqLogic', 0, 'rfxcom');
		event::add('jeedom::alert', array(
			'level' => 'warning',
			'page' => 'rfxcom',
			'message' => __('Nouveau module detecté', __FILE__),
		));
		sleep(2);
		$banId = explode(' ', config::byKey('banRfxId', 'rfxcom'));
		if (in_array($_def['id'], $banId)) {
			event::add('jeedom::alert', array(
				'level' => 'danger',
				'page' => 'rfxcom',
				'message' => __('Le module a un id banni. Inclusion impossible', __FILE__),
			));
			return false;
		}
		if (!isset($_def['packettype']) || !isset($_def['subtype']) || !isset($_def['id'])) {
			log::add('rfxcom', 'error', 'Information manquante pour ajouter l\'équipement : ' . print_r($_def, true));
			event::add('jeedom::alert', array(
				'level' => 'danger',
				'page' => 'rfxcom',
				'message' => __('Information manquante pour ajouter l\'équipement. Inclusion impossible', __FILE__),
			));
			return false;
		}
		$device = self::devicesParameters($_def['packettype']);

		if (count($device['subtype']) != 1 && !isset($device['subtype'][$_def['subtype']])) {
			log::add('rfxcom', 'info', 'Sous-type non trouvé : ' . print_r($_def, true) . ' dans : ' . print_r($device, true));
			event::add('jeedom::alert', array(
				'level' => 'danger',
				'page' => 'rfxcom',
				'message' => __('Aucun sous-type trouvé pour l\'équipement. Inclusion impossible', __FILE__),
			));
			return false;
		}
		$rfxcom = rfxcom::byLogicalId($_def['id'], 'rfxcom');
		if (!is_object($rfxcom)) {
			$eqLogic = new rfxcom();
			$eqLogic->setName($_def['id']);
		}
		$eqLogic->setLogicalId($_def['id']);
		$eqLogic->setEqType_name('rfxcom');
		$eqLogic->setIsEnable(1);
		$eqLogic->setIsVisible(1);
		$eqLogic->setConfiguration('device', $_def['packettype'] . '::' . $_def['subtype']);
		$eqLogic->save();
		$eqLogic->applyModuleConfiguration();
		event::add('jeedom::alert', array(
			'level' => 'warning',
			'page' => 'rfxcom',
			'message' => __('Module inclu avec succès', __FILE__),
		));
		sleep(2);
		return $eqLogic;
	}

	public static function devicesParameters($_device = '') {
		$path = dirname(__FILE__) . '/../config/devices';
		if (isset($_device) && $_device != '') {
			$files = ls($path, $_device . '.json', false, array('files', 'quiet'));
			if (count($files) == 1) {
				try {
					$content = file_get_contents($path . '/' . $files[0]);
					if (is_json($content)) {
						$deviceConfiguration = json_decode($content, true);
						return $deviceConfiguration[$_device];
					}
					return array();
				} catch (Exception $e) {
					return array();
				}
			}
		}
		$files = ls($path, '*.json', false, array('files', 'quiet'));
		$return = array();
		foreach ($files as $file) {
			try {
				$content = file_get_contents($path . '/' . $file);
				if (is_json($content)) {
					$return += json_decode($content, true);
				}
			} catch (Exception $e) {

			}
		}

		if (isset($_device) && $_device != '') {
			if (isset($return[$_device])) {
				return $return[$_device];
			}
			return array();
		}
		return $return;
	}

	public static function dependancy_info() {
		$return = array();
		$return['log'] = 'rfxcom_update';
		$return['progress_file'] = '/tmp/dependancy_rfxcom_in_progress';
		if (exec('sudo dpkg --get-selections | grep python-serial | grep install | wc -l') != 0) {
			$return['state'] = 'ok';
		} else {
			$return['state'] = 'nok';
		}
		return $return;
	}

	public static function is_valid_image($name) {
		if (file_exists(dirname(__FILE__) . '/../config/devices/' . $name . '.jpg')) {
			return $name . '.jpg';
		} else if (file_exists(dirname(__FILE__) . '/../config/devices/' . substr($name, 0, strpos($name, '_')) . '.jpg')) {
			return substr($name, 0, strpos($name, '_')) . '.jpg';
		} else {
			return false;
		}
	}

	public static function dependancy_install() {
		log::remove('rfxcom_update');
		$cmd = 'sudo /bin/bash ' . dirname(__FILE__) . '/../../ressources/install.sh';
		$cmd .= ' >> ' . log::getPathToLog('rfxcom_update') . ' 2>&1 &';
		exec($cmd);
	}

	public static function deamon_info() {
		$return = array();
		$return['log'] = 'rfxcmd';
		$return['state'] = 'nok';
		$pid_file = '/tmp/rfxcom.pid';
		if (file_exists($pid_file)) {
			$pid = trim(file_get_contents($pid_file));
			if (is_numeric($pid) && posix_getsid($pid)) {
				$return['state'] = 'ok';
			} else {
				shell_exec('sudo rm -rf ' . $pid_file . ' 2>&1 > /dev/null;rm -rf ' . $pid_file . ' 2>&1 > /dev/null;');
			}
		}
		$return['launchable'] = 'ok';
		$port = config::byKey('port', 'rfxcom');
		if ($port != 'auto') {
			$port = jeedom::getUsbMapping($port);
			if (@!file_exists($port)) {
				$return['launchable'] = 'nok';
				$return['launchable_message'] = __('Le port n\'est pas configuré', __FILE__);
			}
			exec('sudo chmod 777 ' . $port . ' > /dev/null 2>&1');
		}
		return $return;
	}

	public static function deamon_start($_debug = false) {
		self::deamon_stop();
		$deamon_info = self::deamon_info();
		if ($deamon_info['launchable'] != 'ok') {
			throw new Exception(__('Veuillez vérifier la configuration', __FILE__));
		}
		log::remove('rfxcmd');
		$port = config::byKey('port', 'rfxcom');
		if ($port != 'auto') {
			$port = jeedom::getUsbMapping($port);
		}

		$rfxcom_path = realpath(dirname(__FILE__) . '/../../ressources/rfxcmd');

		//Initialisation du fichier protocol
		$protocol = file_get_contents($rfxcom_path . '/protocol_tmpl.xml');
		if (file_exists($rfxcom_path . '/protocol.xml')) {
			unlink($rfxcom_path . '/protocol.xml');
		}
		if (file_exists($rfxcom_path . '/protocol.xml')) {
			throw new Exception(__('Impossible de supprimer le fichier :', __FILE__) . $rfxcom_path . '/protocol.xml', 'cantWriteProtcolFile');
		}
		$protocol_replace = array();
		for ($i = 0; $i < 25; $i++) {
			$protocol_replace['#state' . $i . '#'] = config::byKey('protocol::' . $i, 'rfxcom');
			if ($protocol_replace['#state' . $i . '#'] === '') {
				$protocol_replace['#state' . $i . '#'] = 0;
			}
		}
		file_put_contents($rfxcom_path . '/protocol.xml', str_replace(array_keys($protocol_replace), array_values($protocol_replace), $protocol));
		if (!file_exists($rfxcom_path . '/protocol.xml')) {
			throw new Exception(__('Impossible d\'écrire le fichier :', __FILE__) . $rfxcom_path . '/protocol.xml', 'cantWriteProtcolFile');
		}

		if (file_exists('/tmp/config_rfxcom.xml')) {
			unlink('/tmp/config_rfxcom.xml');
		}
		$enable_logging = (config::byKey('enableLogging', 'rfxcom', 0) == 1) ? 'yes' : 'no';
		if (file_exists(log::getPathToLog('rfxcmd') . '.message')) {
			unlink(log::getPathToLog('rfxcmd') . '.message');
		}
		if (!file_exists(log::getPathToLog('rfxcmd') . '.message')) {
			touch(log::getPathToLog('rfxcmd') . '.message');
		}
		$replace_config = array(
			'#device#' => $port,
			'#serial_rate#' => config::byKey('serial_rate', 'rfxcom', 38400),
			'#socketport#' => config::byKey('socketport', 'rfxcom', 55000),
			'#log_path#' => log::getPathToLog('rfxcmd'),
			'#enable_log#' => $enable_logging,
			'#protocol_path#' => $rfxcom_path,
			'#pid_path#' => '/tmp/rfxcom.pid',
			'#repeat_message_time#' => config::byKey('repeatMessageTime', 'rfxcom', 9999999) * 60,
		);
		if (config::byKey('jeeNetwork::mode') == 'slave') {
			$replace_config['#sockethost#'] = network::getNetworkAccess('internal', 'ip', '127.0.0.1');
			$replace_config['#trigger_url#'] = config::byKey('jeeNetwork::master::ip') . '/plugins/rfxcom/core/php/jeeRfxcom.php';
			$replace_config['#apikey#'] = config::byKey('jeeNetwork::master::apikey');
		} else {
			$replace_config['#sockethost#'] = '127.0.0.1';
			$replace_config['#trigger_url#'] = network::getNetworkAccess('internal', 'proto:127.0.0.1:port:comp') . '/plugins/rfxcom/core/php/jeeRfxcom.php';
			$replace_config['#apikey#'] = config::byKey('api');
		}

		if (config::byKey('processRepeatMessage', 'rfxcom', 0) == 1) {
			$replace_config['#process_repeat_message#'] = 'yes';
		} else {
			$replace_config['#process_repeat_message#'] = 'no';
		}
		$config = template_replace($replace_config, file_get_contents($rfxcom_path . '/config_tmpl.xml'));
		file_put_contents('/tmp/config_rfxcom.xml', $config);
		chmod('/tmp/config_rfxcom.xml', 0777);
		if (!file_exists('/tmp/config_rfxcom.xml')) {
			throw new Exception(__('Impossible de créer : ', __FILE__) . '/tmp/config_rfxcom.xml');
		}
		$cmd = '/usr/bin/python ' . $rfxcom_path . '/rfxcmd.py -o /tmp/config_rfxcom.xml';
		if ($_debug) {
			$cmd .= ' -D';
		}
		log::add('rfxcmd', 'info', 'Lancement démon rfxcmd : ' . $cmd);
		$result = exec($cmd . ' >> ' . log::getPathToLog('rfxcmd') . ' 2>&1 &');
		if (strpos(strtolower($result), 'error') !== false || strpos(strtolower($result), 'traceback') !== false) {
			log::add('rfxcmd', 'error', $result);
			return false;
		}

		$i = 0;
		while ($i < 30) {
			$deamon_info = self::deamon_info();
			if ($deamon_info['state'] == 'ok') {
				break;
			}
			sleep(1);
			$i++;
		}
		if ($i >= 30) {
			log::add('rfxcmd', 'error', 'Impossible de lancer le démon RFXcom, vérifiez le log rfxcmd', 'unableStartDeamon');
			return false;
		}
		message::removeAll('rfxcom', 'unableStartDeamon');
		log::add('rfxcmd', 'info', 'Démon RFXcom lancé');
		return true;
	}

	public static function deamon_stop() {
		$pid_file = '/tmp/rfxcom.pid';
		if (file_exists($pid_file)) {
			$pid = intval(trim(file_get_contents($pid_file)));
			system::kill($pid);
		}
		system::fuserk(config::byKey('socketport', 'rfxcom', 55000));
	}

/*     * *********************Methode d'instance************************* */

	public function preSave() {
		if ($this->getTimeout() !== '' && is_numeric($this->getTimeout()) && $this->getTimeout() > 0 && $this->getTimeout() < (config::byKey('repeatMessageTime', 'rfxcom', 0) + 1)) {
			$this->setTimeout(config::byKey('repeatMessageTime', 'rfxcom', 0) + 1);
		}
		if (config::byKey('repeatMessageTime', 'rfxcom', 0) == 0 && $this->getTimeout() != '') {
			$this->setTimeout('');
		}
	}

	public function preInsert() {
		if ($this->getLogicalId() == '') {
			for ($i = 0; $i < 20; $i++) {
				$logicalId = strtoupper(str_pad(dechex(mt_rand()), 8, '0', STR_PAD_LEFT));
				$result = eqLogic::byLogicalId($logicalId, 'rfxcom');
				if (!is_object($result)) {
					$this->setLogicalId($logicalId);
					break;
				}
			}
		}
	}

	public function postSave() {
		if ($this->getConfiguration('applyDevice') != $this->getConfiguration('device')) {
			$this->applyModuleConfiguration();
		}
	}

	public function applyModuleConfiguration() {
		$this->setConfiguration('applyDevice', $this->getConfiguration('device'));
		$this->save();
		if ($this->getConfiguration('device') == '') {
			return true;
		}
		$device_type = explode('::', $this->getConfiguration('device'));
		$packettype = $device_type[0];
		$subtype = $device_type[1];
		$device = self::devicesParameters($packettype);
		if (!is_array($device)) {
			return true;
		}
		if (isset($device['id_size']) && is_numeric($device['id_size']) && strlen($this->getLogicalId()) > $device['id_size']) {
			$this->setLogicalId(substr($this->getLogicalId(), 0, $device['id_size']));
		}
		if (!isset($device['subtype'][$subtype])) {
			if (count($device['subtype']) != 1) {
				return true;
			}
			$device = reset($device['subtype']);
		} else {
			$device = $device['subtype'][$subtype];
		}
		if (isset($device['configuration'])) {
			foreach ($device['configuration'] as $key => $value) {
				$this->setConfiguration($key, $value);
			}
		}

		if (isset($device['category'])) {
			foreach ($device['category'] as $key => $value) {
				$this->setCategory($key, $value);
			}
		}
		$cmd_order = 0;
		$link_cmds = array();
		$link_actions = array();
		foreach ($device['commands'] as $command) {
			$cmd = null;
			foreach ($this->getCmd() as $liste_cmd) {
				if (isset($command['logicalId']) && $liste_cmd->getLogicalId() == $command['logicalId']) {
					$cmd = $liste_cmd;
					break;
				}
			}
			try {
				if ($cmd == null || !is_object($cmd)) {
					$cmd = new rfxcomCmd();
					$cmd->setOrder($cmd_order);
					$cmd->setEqLogic_id($this->getId());
				} else {
					$command['name'] = $cmd->getName();
					if (isset($command['display'])) {
						unset($command['display']);
					}
				}
				utils::a2o($cmd, $command);
				$cmd->save();
				if (isset($command['value'])) {
					$link_cmds[$cmd->getId()] = $command['value'];
				}
				if (isset($command['configuration']) && isset($command['configuration']['updateCmdId'])) {
					$link_actions[$cmd->getId()] = $command['configuration']['updateCmdId'];
				}
				$cmd_order++;
			} catch (Exception $exc) {

			}
		}

		if (count($link_cmds) > 0) {
			foreach ($this->getCmd() as $eqLogic_cmd) {
				foreach ($link_cmds as $cmd_id => $link_cmd) {
					if ($link_cmd == $eqLogic_cmd->getName()) {
						$cmd = cmd::byId($cmd_id);
						if (is_object($cmd)) {
							$cmd->setValue($eqLogic_cmd->getId());
							$cmd->save();
						}
					}
				}
			}
		}
		if (count($link_actions) > 0) {
			foreach ($this->getCmd() as $eqLogic_cmd) {
				foreach ($link_actions as $cmd_id => $link_action) {
					if ($link_action == $eqLogic_cmd->getName()) {
						$cmd = cmd::byId($cmd_id);
						if (is_object($cmd)) {
							$cmd->setConfiguration('updateCmdId', $eqLogic_cmd->getId());
							$cmd->save();
						}
					}
				}
			}
		}

		$this->save();
	}

/*     * **********************Getteur Setteur*************************** */
}

class rfxcomCmd extends cmd {
	/*     * *************************Attributs****************************** */

	/*     * ***********************Methode static*************************** */

	/*     * *********************Methode d'instance************************* */

	public function execute($_options = null) {
		if ($this->getType() != 'action') {
			return;
		}
		$eqLogic = $this->getEqlogic();
		$logicalId = ($this->getConfiguration('id') != '') ? $this->getConfiguration('id') : $eqLogic->getLogicalId();
		$value = $this->getLogicalId();
		if (preg_match("/.*chacon\(([0-9]*),([0-9]*)\).*/i", $value, $matches)) {
			$value = "0B11002F#ID##BTN##VALUE#0F70";
			$value = trim(str_replace("#BTN#", $matches[1], $value));
			$value = trim(str_replace("#VALUE#", $matches[2], $value));
		}
		$value = trim(str_replace("#ID#", $logicalId, $value));
		$value = trim(str_replace("#GROUP#", $this->getConfiguration('group'), $value));
		if (strpos($value, '#SeqNbr#') !== false) {
			$seqNbr = $this->getConfiguration('SeqNbr', 17);
			if ($seqNbr > 255) {
				$seqNbr = 16;
			}
			$this->setConfiguration('SeqNbr', $seqNbr + 1);
			$this->save();
			$value = trim(str_replace("#seqNbr#", dechex($seqNbr), $value));
		}
		switch ($this->getSubType()) {
			case 'slider':
				$value = str_replace('#slider#', strtoupper(dechex(intval($_options['slider']))), $value);
				break;
			case 'color':
				$value = str_replace('#color#', $_options['color'], $value);
				break;
		}
		$values = explode('&&', $value);
		if (config::byKey('jeeNetwork::mode') == 'master') {
			foreach (jeeNetwork::byPlugin('rfxcom') as $jeeNetwork) {
				foreach ($values as $value) {
					$socket = socket_create(AF_INET, SOCK_STREAM, 0);
					socket_connect($socket, $jeeNetwork->getRealIp(), config::byKey('socketport', 'rfxcom', 55000));
					socket_write($socket, trim($value), strlen(trim($value)));
					socket_close($socket);
				}
				sleep(1);
			}
		}
		if (config::byKey('port', 'rfxcom', 'none') != 'none') {
			foreach ($values as $value) {
				$socket = socket_create(AF_INET, SOCK_STREAM, 0);
				socket_connect($socket, '127.0.0.1', config::byKey('socketport', 'rfxcom', 55000));
				socket_write($socket, trim($value), strlen(trim($value)));
				socket_close($socket);
			}
		}
		log::add('rfxcom', 'debug', 'Début fonction d\'envoi commandes rfxcom');
	}

	/*     * **********************Getteur Setteur*************************** */
}

?>
