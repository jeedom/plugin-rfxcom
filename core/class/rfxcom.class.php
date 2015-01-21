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

    public static function slaveReload() {
        self::stopDeamon();
        self::runDeamon();
    }

    public static function start(){
        $port = config::byKey('port', 'rfxcom', 'none');
        if ($port != 'none') {
            if (file_exists(jeedom::getUsbMapping($port))) {
                if (!self::deamonRunning()) {
                    self::runDeamon();
                }
                message::removeAll('rfxcom', 'noSMSComPort');
            } else {
                log::add('rfxcom', 'error', __('Le port du SMS est vide ou n\'éxiste pas', __FILE__), 'noSMSComPort');
            }
        }
    }

    public static function cronDaily() {
        if (self::deamonRunning()) {
            self::stopDeamon();
            if (!self::deamonRunning()) {
                self::runDeamon();
            }
        }
        foreach (self::byType('rfxcom') as $eqLogic) {
            if ($eqLogic->getConfiguration('noBatterieCheck') != 1) {
                $cmd = $eqLogic->getCmd(null, 'battery');
                if (is_object($cmd)) {
                    $battery = $cmd->execCmd();
                    if (is_numeric($battery) && $battery !== '') {
                        $eqLogic->batteryStatus($battery);
                    }
                }
            }
        }
    }

    public static function cron() {
        $port = config::byKey('port', 'rfxcom', 'none');
        if ($port != 'none') {
            if (file_exists(jeedom::getUsbMapping($port))) {
                if (!self::deamonRunning()) {
                    self::runDeamon();
                }
                message::removeAll('rfxcom', 'noRfxComPort');
            } else {
                log::add('rfxcom', 'error', __('Le port du RFXcom est vide ou n\'existe pas', __FILE__), 'noRfxComPort');
            }
        }
    }


    public static function createFromDef($_def) {
        if (config::byKey('autoDiscoverEqLogic', 'rfxcom') == 0) {
            return false;
        }
        $banId = explode(' ', config::byKey('banRfxId', 'rfxcom'));
        if (in_array($_def['id'], $banId)) {
            return false;
        }
        if (!isset($_def['packettype']) || !isset($_def['subtype']) || !isset($_def['id'])) {
            log::add('rfxcom', 'error', 'Information manquante pour ajouter l\'équipement : ' . print_r($_def, true));
            return false;
        }
        $device = self::devicesParameters($_def['packettype']);

        if (count($device['subtype']) != 1 && !isset($device['subtype'][$_def['subtype']])) {
            log::add('rfxcom', 'info', 'Sous-type non trouvé : ' . print_r($_def, true) . ' dans : ' . print_r($device, true));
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

    public static function runDeamon($_debug = false) {
        log::add('rfxcom', 'info', 'Lancement du démon RFXcom');
        $port = jeedom::getUsbMapping(config::byKey('port', 'rfxcom'));
        if (@!file_exists($port)) {
            throw new Exception(__('Le port : ', __FILE__) . print_r($port,true) . __(' n\'éxiste pas', __FILE__));
        }
        $rfxcom_path = realpath(dirname(__FILE__) . '/../../ressources/rfxcmd');

        //Initialisation du fichier trigger
        if (config::byKey('jeeNetwork::mode') == 'slave') {
            $trigger = str_replace(array('#ip_master#', '#apikey#'), array(config::byKey('jeeNetwork::master::ip'), config::byKey('jeeNetwork::master::apikey')), file_get_contents($rfxcom_path . '/trigger_tmpl_remote.xml'));
        } else {
            $trigger = file_get_contents($rfxcom_path . '/trigger_tmpl.xml');
        }
        if (file_exists($rfxcom_path . '/trigger.xml')) {
            unlink($rfxcom_path . '/trigger.xml');
        }
        if (file_exists($rfxcom_path . '/trigger.xml')) {
            throw new Exception(__('Impossible de supprimer le fichier :', __FILE__) . $rfxcom_path . '/trigger.xml', 'cantWriteTriggerFile');
        }
        file_put_contents($rfxcom_path . '/trigger.xml', str_replace('#path#', $rfxcom_path . '/../../core/php/jeeRfxcom.php', $trigger));
        if (!file_exists($rfxcom_path . '/trigger.xml')) {
            throw new Exception(__('Impossible d\'écrire le fichier :', __FILE__) . $rfxcom_path . '/trigger.xml', 'cantWriteTriggerFile');
        }

        //Initialisation du fichier protocol
        $protocol = file_get_contents($rfxcom_path . '/protocol_tmpl.xml');
        if (file_exists($rfxcom_path . '/protocol.xml')) {
            unlink($rfxcom_path . '/protocol.xml');
        }
        if (file_exists($rfxcom_path . '/protocol.xml')) {
            throw new Exception(__('Impossible de supprimer le fichier :', __FILE__) . $rfxcom_path . '/protocol.xml', 'cantWriteProtcolFile');
        }
        $protocol_replace = array();
        for ($i = 0; $i < 24; $i++) {
            $protocol_replace['#state' . $i . '#'] = config::byKey('protocol::' . $i, 'rfxcom', 0);
            if ($protocol_replace['#state' . $i . '#'] === '') {
                $protocol_replace['#state' . $i . '#'] = 0;
            }
        }
        file_put_contents($rfxcom_path . '/protocol.xml', str_replace(array_keys($protocol_replace), array_values($protocol_replace), $protocol));
        if (!file_exists($rfxcom_path . '/protocol.xml')) {
            throw new Exception(__('Impossible d\'écrire le fichier :', __FILE__) . $rfxcom_path . '/protocol.xml', 'cantWriteProtcolFile');
        }

        if (file_exists($rfxcom_path . '/config.xml')) {
            unlink($rfxcom_path . '/config.xml');
        }
        $enable_logging = (config::byKey('enableLogging', 'rfxcom', 0) == 1) ? 'yes' : 'no';
        if (file_exists(log::getPathToLog('rfxcmd') . '.message')) {
            unlink(log::getPathToLog('rfxcmd') . '.message');
        }
        $replace_config = array(
            '#device#' => $port,
            '#serial_rate#' => config::byKey('serial_rate', 'rfxcom', 38400),
            '#socketport#' => config::byKey('socketport', 'rfxcom', 55000),
            '#log_path#' => log::getPathToLog('rfxcmd'),
            '#enable_log#' => $enable_logging,
            '#trigger_path#' => $rfxcom_path,
            '#protocol_path#' => $rfxcom_path,
            '#pid_path#' => '/tmp/rfxcom.pid'
            );
        if (config::byKey('jeeNetwork::mode') == 'slave') {
            $replace_config['#sockethost#'] = config::byKey('internalAddr', 'core', '127.0.0.1');
        } else {
            $replace_config['#sockethost#'] = '127.0.0.1';
        }
        $config = template_replace($replace_config, file_get_contents($rfxcom_path . '/config_tmpl.xml'));
        file_put_contents($rfxcom_path . '/config.xml', $config);
        chmod($rfxcom_path . '/trigger.xml', 0777);
        chmod($rfxcom_path . '/config.xml', 0777);
        if (!file_exists($rfxcom_path . '/config.xml')) {
            file_put_contents($rfxcom_path . '/config.xml', $config);
            chmod($rfxcom_path . '/config.xml', 0777);
        }
        if (!file_exists($rfxcom_path . '/config.xml')) {
            throw new Exception(__('Impossible de créer : ', __FILE__) . $rfxcom_path . '/config.xml');
        }
        $cmd = '/usr/bin/python ' . $rfxcom_path . '/rfxcmd.py -l -o ' . $rfxcom_path . '/config.xml';
        if ($_debug) {
            $cmd .= ' -D';
        }
        log::add('rfxcmd', 'info', 'Lancement démon rfxcmd : ' . $cmd);
        $result = exec($cmd . ' >> ' . log::getPathToLog('rfxcmd') . ' 2>&1 &');
        if (strpos(strtolower($result), 'error') !== false || strpos(strtolower($result), 'traceback') !== false) {
            log::add('rfxcom', 'error', $result);
            return false;
        }
        sleep(2);
        if (!self::deamonRunning()) {
            sleep(20);
            if (!self::deamonRunning()) {
                log::add('rfxcom', 'error', 'Impossible de lancer le démon RFXcom, vérifiez le log rfxcmd', 'unableStartDeamon');
                return false;
            }
        }
        message::removeAll('rfxcom', 'unableStartDeamon');
        log::add('rfxcom', 'info', 'Démon RFXcom lancé');
    }

    public static function deamonRunning() {
        $pid_file = '/tmp/rfxcom.pid';
        $rfxcom_path = realpath(dirname(__FILE__) . '/../../ressources/rfxcmd/rfxcmd.py');
        if (!file_exists($pid_file)) {
            exec("kill -9 `ps ax | grep '$rfxcom_path' | awk '{print $1}'` > /dev/null 2>&1");
            exec('fuser -k '.config::byKey('socketport', 'rfxcom', 55000).'/tcp > /dev/null 2>&1');
            exec('sudo fuser -k '.config::byKey('socketport', 'rfxcom', 55000).'/tcp > /dev/null 2>&1');
            return false;
        }
        $pid = trim(file_get_contents($pid_file));
        if(count(explode("\n", $pid)) != 1){
            exec("kill -9 `ps ax | grep '$rfxcom_path' | awk '{print $1}'` > /dev/null 2>&1");
            unlink($pid_file);
            return false;
        }
        if (posix_getsid($pid)) {
            return true;
        } 
        unlink($pid_file);
        return false;
    }

    public static function stopDeamon() {
        if (!self::deamonRunning()) {
            return true;
        }
        $pid_file = '/tmp/rfxcom.pid';
        if (!file_exists($pid_file)) {
            return true;
        }
        $pid = intval(trim(file_get_contents($pid_file)));
        posix_kill($pid, 15);
        if (self::deamonRunning()) {
            sleep(1);
            posix_kill($pid, 9);
        }
        if (self::deamonRunning()) {
            sleep(1);
            exec('kill -9 ' . $pid . ' > /dev/null 2>&1');
        }
        exec('fuser -k '.config::byKey('socketport', 'rfxcom', 55000).'/tcp > /dev/null 2>&1');
        exec('sudo fuser -k '.config::byKey('socketport', 'rfxcom', 55000).'/tcp > /dev/null 2>&1');
        return self::deamonRunning();
    }

    /*     * *************************MARKET**************************************** */

    public static function shareOnMarket(&$market) {
        $moduleFile = dirname(__FILE__) . '/../config/devices/' . $market->getLogicalId() . '.json';
        if (!file_exists($moduleFile)) {
            throw new Exception('Impossible de trouver le fichier de conf ' . $moduleFile);
        }
        $tmp = dirname(__FILE__) . '/../../../../tmp/' . $market->getLogicalId() . '.zip';
        if (file_exists($tmp)) {
            if (!unlink($tmp)) {
                throw new Exception(__('Impossible de supprimer : ', __FILE__) . $tmp . __('. Vérifiez les droits', __FILE__));
            }
        }
        if (!create_zip($moduleFile, $tmp)) {
            throw new Exception(__('Echec de création du zip. Répertoire source : ', __FILE__) . $moduleFile . __(' / Répertoire cible : ', __FILE__) . $tmp);
        }
        return $tmp;
    }

    public static function getFromMarket(&$market, $_path) {
        $cibDir = dirname(__FILE__) . '/../config/devices/';
        if (!file_exists($cibDir)) {
            throw new Exception(__('Impossible d\'installer la configuration du module le repertoire n\éxiste pas : ', __FILE__) . $cibDir);
        }
        $zip = new ZipArchive;
        if ($zip->open($_path) === TRUE) {
            $zip->extractTo($cibDir . '/');
            $zip->close();
        } else {
            throw new Exception('Impossible de décompresser le zip : ' . $_path);
        }
        $moduleFile = dirname(__FILE__) . '/../config/devices/' . $market->getLogicalId() . '.json';
        if (!file_exists($moduleFile)) {
            throw new Exception(__('Echec de l\'installation. Impossible de trouver le module ', __FILE__) . $moduleFile);
        }

        foreach (eqLogic::byTypeAndSearhConfiguration('rfxcom', $market->getLogicalId()) as $eqLogic) {
            $eqLogic->applyModuleConfiguration();
        }
    }

    public static function removeFromMarket(&$market) {
        $moduleFile = dirname(__FILE__) . '/../config/devices/' . $market->getLogicalId() . '.json';
        if (!file_exists($moduleFile)) {
            throw new Exception(__('Echec lors de la suppression. Impossible de trouver le module ', __FILE__) . $moduleFile);
        }
        if (!unlink($moduleFile)) {
            throw new Exception(__('Impossible de supprimer le fichier :  ', __FILE__) . $moduleFile . '. Veuillez vérifier les droits');
        }
    }

    public static function listMarketObject() {
        $return = array();
        foreach (rfxcom::devicesParameters() as $logical_id => $name) {
            $return[] = $logical_id;
        }
        return $return;
    }

    /*     * *********************Methode d'instance************************* */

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
                if ($liste_cmd->getLogicalId() == $command['logicalId']) {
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
        log::add('rfxcom', 'debug', 'Début fonction d\'envoi commandes rfxcom');
        if ($this->getType() == 'action') {
            $logicalId = $this->getEqlogic()->getLogicalId();
            $value = trim(str_replace("#ID#", $logicalId, $this->getLogicalId()));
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
    }

    /*     * **********************Getteur Setteur*************************** */
}

?>
