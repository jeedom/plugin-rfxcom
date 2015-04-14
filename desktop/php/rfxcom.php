<?php
if (!isConnect('admin')) {
	throw new Exception('Error 401 Unauthorized');
}
sendVarToJS('eqType', 'rfxcom');
$eqLogics = eqLogic::byType('rfxcom');
sendVarToJS('marketAddr', config::byKey('market::address'));
?>

<div class="row row-overflow">
    <div class="col-lg-2 col-md-3 col-sm-4">
        <div class="bs-sidebar">
            <ul id="ul_eqLogic" class="nav nav-list bs-sidenav">
                <a class="btn btn-default eqLogicAction" style="width : 100%;margin-top : 5px;margin-bottom: 5px;" data-action="add"><i class="fa fa-plus-circle"></i> {{Ajouter}}</a>
                <li class="filter" style="margin-bottom: 5px;"><input class="filter form-control input-sm" placeholder="Rechercher" style="width: 100%"/></li>
                <?php
foreach ($eqLogics as $eqLogic) {
	echo '<li class="cursor li_eqLogic" data-eqLogic_id="' . $eqLogic->getId() . '"><a>' . $eqLogic->getHumanName(true) . '</a></li>';
}
?>
           </ul>
       </div>
   </div>

   <div class="col-lg-10 col-md-9 col-sm-8 eqLogicThumbnailDisplay" style="border-left: solid 1px #EEE; padding-left: 25px;">
    <legend>{{Mes équipements RFXcom}}
    </legend>
       <div class="eqLogicThumbnailContainer">
                 <div class="cursor eqLogicAction" data-action="add" style="background-color : #ffffff; height : 200px;margin-bottom : 10px;padding : 5px;border-radius: 2px;width : 160px;margin-left : 10px;" >
           <center>
            <i class="fa fa-plus-circle" style="font-size : 7em;color:#94ca02;"></i>
        </center>
        <span style="font-size : 1.1em;position:relative; top : 23px;word-break: break-all;white-space: pre-wrap;word-wrap: break-word;color:#94ca02"><center>Ajouter</center></span>
    </div>
     <div class="cursor" id="bt_getFromMarket" style="background-color : #ffffff; height : 200px;margin-bottom : 10px;padding : 5px;border-radius: 2px;width : 160px;margin-left : 10px;" >
       <center>
        <i class="fa fa-shopping-cart" style="font-size : 7em;color:#94ca02;"></i>
    </center>
    <span style="font-size : 1.1em;position:relative; top : 23px;word-break: break-all;white-space: pre-wrap;word-wrap: break-word;color:#94ca02"><center>Accéder au Market</center></span>
</div>
        <?php
foreach ($eqLogics as $eqLogic) {
	$device_id = substr($eqLogic->getConfiguration('device'), 0, strpos($eqLogic->getConfiguration('device'), ':'));
	echo '<div class="eqLogicDisplayCard cursor" data-eqLogic_id="' . $eqLogic->getId() . '" style="background-color : #ffffff; height : 200px;margin-bottom : 10px;padding : 5px;border-radius: 2px;width : 160px;margin-left : 10px;" >';
	echo "<center>";
	$urlPath = config::byKey('market::address') . '/market/rfxcom/images/' . $device_id . '.jpg';
	$urlPath2 = config::byKey('market::address') . '/market/rfxcom/images/' . $device_id . '_icon.png';
	$urlPath3 = config::byKey('market::address') . '/market/rfxcom/images/' . $device_id . '_icon.jpg';
	echo '<img class="lazy" src="plugins/rfxcom/doc/images/rfxcom_icon.png" data-original3="' . $urlPath3 . '" data-original2="' . $urlPath2 . '" data-original="' . $urlPath . '" height="105" width="95" />';
	echo "</center>";
	echo '<span style="font-size : 1.1em;position:relative; top : 15px;word-break: break-all;white-space: pre-wrap;word-wrap: break-word;"><center>' . $eqLogic->getHumanName(true, true) . '</center></span>';
	echo '</div>';
}
?>
  </div>
</div>

<div class="col-lg-10 col-md-9 col-sm-8 eqLogic" style="border-left: solid 1px #EEE; padding-left: 25px;display: none;">
    <div class="row">
        <div class="col-sm-6">
            <form class="form-horizontal">
                <fieldset>
                    <legend><i class="fa fa-arrow-circle-left eqLogicAction cursor" data-action="returnToThumbnailDisplay"></i> {{Général}}
                        <i class='fa fa-cogs eqLogicAction pull-right cursor expertModeVisible' data-action='configure'></i>
                        <a class="btn btn-xs btn-default pull-right eqLogicAction" data-action="copy"><i class="fa fa-files-o"></i> {{Dupliquer}}</a>
                    </legend>
                    <div class="form-group">
                        <label class="col-sm-3 control-label">Nom de l'équipement RFXcom</label>
                        <div class="col-sm-4">
                            <input type="text" class="eqLogicAttr form-control" data-l1key="id" style="display : none;" />
                            <input type="text" class="eqLogicAttr form-control" data-l1key="name" placeholder="Nom de l'équipement RFXcom"/>
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="col-sm-3 control-label">ID</label>
                        <div class="col-sm-4">
                            <input type="text" class="eqLogicAttr form-control" data-l1key="logicalId" placeholder="Logical ID"/>
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="col-sm-3 control-label"></label>
                        <div class="col-sm-1">
                            <label class="checkbox-inline">
                                <input type="checkbox" class="eqLogicAttr" data-l1key="isEnable" checked/> Activer
                            </label>
                        </div>
                        <label class="col-sm-1 control-label"></label>
                        <div class="col-sm-1">
                            <label class="checkbox-inline">
                                <input type="checkbox" class="eqLogicAttr" data-l1key="isVisible" checked/> Visible
                            </label>
                        </div>
                    </div>
                    <div class="form-group">
                        <label class="col-sm-3 control-label" >Objet parent</label>
                        <div class="col-sm-4">
                            <select class="eqLogicAttr form-control" data-l1key="object_id">
                                <option value="">Aucun</option>
                                <?php
foreach (object::all() as $object) {
	echo '<option value="' . $object->getId() . '">' . $object->getName() . '</option>';
}
?>
                           </select>
                       </div>
                   </div>
                   <div class="form-group">
                    <label class="col-sm-3 control-label">Catégorie</label>
                    <div class="col-sm-9">
                        <?php
foreach (jeedom::getConfiguration('eqLogic:category') as $key => $value) {
	echo '<label class="checkbox-inline">';
	echo '<input type="checkbox" class="eqLogicAttr" data-l1key="category" data-l2key="' . $key . '" />' . $value['name'];
	echo '</label>';
}
?>

                   </div>
               </div>
               <div class="form-group expertModeVisible">
                <label class="col-sm-3 control-label">{{Ne pas vérifier la batterie}}</label>
                <div class="col-sm-1">
                    <input type="checkbox" class="eqLogicAttr" data-l1key="configuration" data-l2key="noBatterieCheck"/>
                </div>
            </div>
            <div class="form-group expertModeVisible">
                <label class="col-sm-3 control-label">{{Délai maximum autorisé entre 2 messages (min)}}</label>
                <div class="col-sm-4">
                    <input class="eqLogicAttr form-control" data-l1key="timeout" />
                </div>
            </div>
            <div class="form-group">
                <label class="col-sm-3 control-label">{{Commentaire}}</label>
                <div class="col-sm-8">
                    <textarea class="eqLogicAttr form-control" data-l1key="configuration" data-l2key="commentaire" ></textarea>
                </div>
            </div>
        </fieldset>
    </form>
</div>
<div class="col-sm-6">
    <form class="form-horizontal">
        <fieldset>
            <legend>Informations
                <a id="bt_changeBatteryTo" class="btn btn-default btn-xs pull-right"><i class="fa fa-bolt"></i> {{Récupérer ID (changement de pile)}}</a>
            </legend>
            <div class="form-group">
                <label class="col-sm-3 control-label">Equipement</label>
                <div class="col-sm-6">
                    <select class="eqLogicAttr form-control" data-l1key="configuration" data-l2key="device">
                        <option value="">Aucun</option>
                        <?php
foreach (rfxcom::devicesParameters() as $packettype => $info) {
	$instruction = '';
	if (isset($info['instruction'])) {
		$instruction = $info['instruction'];
	}
	foreach ($info['subtype'] as $subtype => $subInfo) {
		echo '<option value="' . $packettype . '::' . $subtype . '" data-instruction="' . $instruction . '">' . $info['name'] . ' - ' . $subInfo['name'] . '</option>';
	}
}
?>
                  </select>
              </div>
              <div class="col-sm-3">
                <a class="btn btn-warning" id="bt_shareOnMarket"><i class="fa fa-cloud-upload"></i> {{Partager}}</a>
            </div>
        </div>
        <div class="form-group expertModeVisible">
            <label class="col-sm-3 control-label">{{Envoyer une configuration}}</label>
            <div class="col-sm-3">
                <input id="bt_uploadConfEnocean" type="file" name="file" data-url="plugins/enocean/core/ajax/rfxcom.ajax.php?action=uploadConfRfxcom">
            </div>
        </div>
        <div id="div_instruction"></div>
        <div class="form-group expertModeVisible">
          <label class="col-sm-3 control-label">{{Création}}</label>
          <div class="col-sm-3">
            <span class="eqLogicAttr label label-default tooltips" data-l1key="configuration" data-l2key="createtime" title="{{Date de création de l'équipement}}"></span>
        </div>
        <label class="col-sm-3 control-label">{{Communication}}</label>
        <div class="col-sm-3">
            <span class="eqLogicAttr label label-default tooltips" data-l1key="status" data-l2key="lastCommunication" title="{{Date de dernière communication}}"></span>
        </div>
    </div>
    <div class="form-group expertModeVisible">
        <label class="col-sm-3 control-label">{{Délai entre 2 messages}}</label>
        <div class="col-sm-2">
            <span class="eqLogicAttr label label-default tooltips" data-l1key="configuration" data-l2key="time_between_message" title="{{Attention ceci est la valeur réel du temps entre les 2 derniers messages du capteurs et peut ne pas correspondre à la valeur des remontées dans Jeedom en fonction des paramètres de configuration du plugin}}"></span> s
        </div>
        <label class="col-sm-1 control-label">{{Batterie}}</label>
        <div class="col-sm-2">
            <span class="eqLogicAttr label label-default tooltips" data-l1key="configuration" data-l2key="batteryStatus"></span> %
        </div>
        <label class="col-sm-1 control-label">{{Statut}}</label>
        <div class="col-sm-2">
            <span class="eqLogicAttr label label-default tooltips" data-l1key="status" data-l2key="state"></span>
        </div>
    </div>
    <center>
        <img src="core/img/no_image.gif" data-original=".jpg" id="img_device" class="img-responsive" style="max-height : 250px;"/>
    </center>
</fieldset>
</form>
</div>
</div>

<legend>Commandes</legend>


<a class="btn btn-success btn-sm cmdAction" data-action="add"><i class="fa fa-plus-circle"></i> Ajouter une commande</a><br/><br/>
<table id="table_cmd" class="table table-bordered table-condensed">
    <thead>
        <tr>
            <th style="width: 300px;">Nom</th>
            <th style="width: 130px;" class="expertModeVisible">Type</th>
            <th class="expertModeVisible">Logical ID (info) ou Commande brute (action)</th>
            <th >Paramètres</th>
            <th style="width: 100px;">Options</th>
            <th></th>
        </tr>
    </thead>
    <tbody>

    </tbody>
</table>

<form class="form-horizontal">
    <fieldset>
        <div class="form-actions">
            <a class="btn btn-danger eqLogicAction" data-action="remove"><i class="fa fa-minus-circle"></i> Supprimer</a>
            <a class="btn btn-success eqLogicAction" data-action="save"><i class="fa fa-check-circle"></i> Sauvegarder</a>
        </div>
    </fieldset>
</form>

</div>
</div>

<div title="{{Changement de batterie}}" id="md_changeBattery">
    <div class="alert alert-danger">
        {{Attention le changement de batterie va copier l'ID de votre equipement source vers l'ID de votre équipement cible. Et surtout <strong>SUPPRIMER</strong> votre équipement source}}
    </div>
    <form class="form-horizontal">
        <fieldset>
          <div class="form-group">
            <label class="col-sm-3 control-label">{{Source}}</label>
            <div class="col-sm-3">
                <span id="span_eqLogicFromName" class="label label-primary"></span>
                <span id="span_eqLogicFromId" style="display : none;"></span>
            </div>
        </div>
        <div class="form-group">
            <label class="col-sm-3 control-label">{{Cible}}</label>
            <div class="col-sm-7">
             <select id="sel_eqLogicToId" class="form-control">
                 <option value="">{{Aucune}}</option>
                 <?php
foreach (eqLogic::byType('rfxcom') as $eqLogic) {
	echo '<option value="' . $eqLogic->getId() . '">' . $eqLogic->getHumanName() . '</option>';
}
?>
           </select>
       </div>
   </div>

</fieldset>
</form>
<a class="btn btn-success pull-right" id="bt_valideChangeBattery"><i class="fa fa-check"></i> {{Valider}}</a>
<a class="btn btn-danger pull-right" id="bt_cancelChangeBattery"><i class="fa fa-times"></i> {{Annuler}}</a>
</div>

<?php include_file('desktop', 'rfxcom', 'js', 'rfxcom');?>
<?php include_file('core', 'plugin.template', 'js');?>
