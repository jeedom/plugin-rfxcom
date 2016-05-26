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
include_file('core', 'authentification', 'php');
if (!isConnect()) {
	include_file('desktop', '404', 'php');
	die();
}
?>
<form class="form-horizontal">
    <fieldset>
        <legend><i class="fa fa-list-alt"></i> {{Général}}</legend>
        <?php if (config::byKey('jeeNetwork::mode') == 'master') {?>
            <div class="form-group">
                <label class="col-sm-4 control-label">{{Bannir les IDs suivants}}</label>
                <div class="col-sm-8">
                    <textarea class="configKey form-control" data-l1key="banRfxId" rows="3"/>
                </div>
            </div>
            <?php }
?>
            <legend><i class="icon loisir-darth"></i> {{Démon local}}</legend>
            <div class="form-group">
                <label class="col-sm-4 control-label">{{Port RFXcom}}</label>
                <div class="col-sm-4">
                    <select class="configKey form-control" data-l1key="port">
                        <option value="none">{{Aucun}}</option>
                        <option value="auto">{{Auto}}</option>
                        <?php
foreach (jeedom::getUsbMapping() as $name => $value) {
	echo '<option value="' . $name . '">' . $name . ' (' . $value . ')</option>';
}
foreach (ls('/dev/', 'tty*') as $value) {
	echo '<option value="/dev/' . $value . '">/dev/' . $value . '</option>';
}
?>
                   </select>
               </div>
           </div>
        <div class="form-group">
            <label class="col-sm-4 control-label">{{Vitesse de communication (bauds)}}</label>
            <div class="col-sm-2">
                <select class="configKey form-control" data-l1key="serial_rate" >
                    <option value="38400">38400</option>
                    <option value="4800">4800</option>
                </select>
            </div>
        </div>
        <div class="form-group expertModeVisible">
            <label class="col-sm-4 control-label">{{Port socket interne (modification dangereuse : entrer la même valeur sur tous les Jeedom déportés avec RFXcom)}}</label>
            <div class="col-sm-2">
                <input class="configKey form-control" data-l1key="socketport" value='55000' />
            </div>
        </div>
        <div class="form-group">
            <label class="col-sm-4 control-label">{{Protocoles}}</label>
            <div class="col-sm-2">
                <a class="btn btn-default" id="bt_manageRfxComProtocole" ><i class="fa fa-cogs"></i> {{Gestion des protocoles RFXcom}}</a>
            </div>
        </div>
    </fieldset>
</form>

<?php
if (config::byKey('jeeNetwork::mode') == 'master') {
	foreach (jeeNetwork::byPlugin('rfxcom') as $jeeNetwork) {
		?>
        <form class="form-horizontal slaveConfig" data-slave_id="<?php echo $jeeNetwork->getId(); ?>">
            <fieldset>
                <legend>{{Démon sur l'esclave}} <?php echo $jeeNetwork->getName() ?></legend>
                <div class="form-group">
                    <label class="col-lg-4 control-label">{{Port RFXcom}}</label>
                    <div class="col-lg-4">
                        <select class="slaveConfigKey form-control" data-l1key="port">
                            <option value="none">{{Aucun}}</option>
                            <option value="auto">{{Auto}}</option>
                            <?php
foreach ($jeeNetwork->sendRawRequest('jeedom::getUsbMapping') as $name => $value) {
			echo '<option value="' . $name . '">' . $name . ' (' . $value . ')</option>';
		}
		?>
                     </select>
                 </div>
             </div>
        <div class="form-group expertModeVisible">
            <label class="col-lg-4 control-label">{{Port socket interne (modification dangereuse, doit etre le meme surtout les esclaves)}}</label>
            <div class="col-lg-2">
                <input class="slaveConfigKey form-control" data-l1key="socketport" value='55000' />
            </div>
        </div>
        <div class="form-group">
            <label class="col-sm-4 control-label">{{Protocoles}}</label>
            <div class="col-sm-2">
                <a class="btn btn-default bt_manageRfxComProtocole"><i class="fa fa-cogs"></i> {{Gestion des protocoles RFXCOM}}</a>
            </div>
        </div>
        <div class="form-group">
            <label class="col-sm-4 control-label">{{Vitesse du port}}</label>
            <div class="col-sm-2">
                <select class="slaveConfigKey form-control" data-l1key="serial_rate" >
                    <option value="38400">38400</option>
                    <option value="4800">4800</option>
                </select>
            </div>
        </div>
    </fieldset>
</form>

<?php
}
}
?>

<script>
    $('.bt_manageRfxComProtocole').on('click', function () {
       var slave_id = $(this).closest('.slaveConfig').attr('data-slave_id');
       $('#md_modal2').dialog({title: "{{Gestion des protocoles RFXCOM}}"});
       $('#md_modal2').load('index.php?v=d&plugin=rfxcom&modal=manage.protocole&slave_id='+slave_id).dialog('open');
   });

    $('#bt_manageRfxComProtocole').on('click', function () {
        $('#md_modal2').dialog({title: "{{Gestion des protocoles RFXCOM}}"});
        $('#md_modal2').load('index.php?v=d&plugin=rfxcom&modal=manage.protocole').dialog('open');
    });
</script>
