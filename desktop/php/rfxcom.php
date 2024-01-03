<?php
if (!isConnect('admin')) {
	throw new Exception('Error 401 Unauthorized');
}
$plugin = plugin::byId('rfxcom');
sendVarToJS('eqType', $plugin->getId());
$eqLogics = eqLogic::byType($plugin->getId());
function sortByOption($a, $b) {
	return strcmp($a['name'], $b['name']);
}
if (config::byKey('include_mode', 'rfxcom', 0) == 1) {
	echo '<div class="alert jqAlert alert-warning" id="div_inclusionAlert" style="margin : 0px 5px 15px 15px; padding : 7px 35px 7px 15px;">{{Vous etes en mode inclusion. Recliquez sur le bouton d\'inclusion pour sortir de ce mode}}</div>';
} else {
	echo '<div id="div_inclusionAlert"></div>';
}
?>

<div class="row row-overflow">
	<div class="col-xs-12 eqLogicThumbnailDisplay">
		<legend><i class="fas fa-cog"></i> {{Gestion}}</legend>
		<div class="eqLogicThumbnailContainer">
			<div class="cursor eqLogicAction logoPrimary" data-action="add">
				<i class="fas fa-plus-circle"></i>
				<br />
				<span>{{Ajouter}}</span>
			</div>
			<?php
			if (config::byKey('include_mode', 'rfxcom', 0) == 1) {
				echo '<div class="cursor changeIncludeState include card logoSecondary" data-mode="1" data-state="0">';
				echo '<i class="fas fa-sign-in-alt fa-rotate-90"></i>';
				echo '<br/>';
				echo '<span>{{Arrêter inclusion}}</span>';
				echo '</div>';
			} else {
				echo '<div class="cursor changeIncludeState include card logoSecondary" data-mode="1" data-state="1">';
				echo '<i class="fas fa-sign-in-alt fa-rotate-90"></i>';
				echo '<br/>';
				echo '<span>{{Mode inclusion}}</span>';
				echo '</div>';
			}
			?>
			<div class="cursor eqLogicAction logoSecondary" data-action="gotoPluginConf">
				<i class="fas fa-wrench"></i>
				<br />
				<span>{{Configuration}}</span>
			</div>
			<div class="cursor logoSecondary" id="bt_healthrfx">
				<i class="fas fa-medkit"></i>
				<br />
				<span>{{Santé}}</span>
			</div>
		</div>
		<legend><i class="fas fa-table"></i> {{Mes équipements RFXcom}}</legend>
		<div class="input-group" style="margin:5px;">
			<input class="form-control roundedLeft" placeholder="{{Rechercher}}" id="in_searchEqlogic" />
			<div class="input-group-btn">
				<a id="bt_resetSearch" class="btn" style="width:30px"><i class="fas fa-times"></i></a>
				<a class="btn roundedRight hidden" id="bt_pluginDisplayAsTable" data-coreSupport="1" data-state="0"><i class="fas fa-grip-lines"></i></a>
			</div>
		</div>
		<div class="eqLogicThumbnailContainer">
			<?php
			foreach ($eqLogics as $eqLogic) {
				$opacity = ($eqLogic->getIsEnable()) ? '' : 'disableCard';
				echo '<div class="eqLogicDisplayCard cursor ' . $opacity . '" data-eqLogic_id="' . $eqLogic->getId() . '" >';
				if ($eqLogic->getConfiguration('device') != "") {
					if (rfxcom::getImgFilePath($eqLogic->getConfiguration('device')) !== false) {
						echo '<img class="lazy" src="plugins/rfxcom/core/config/devices/' . rfxcom::getImgFilePath($eqLogic->getConfiguration('device')) . '"/>';
					} else {
						echo '<img src="' . $plugin->getPathImgIcon() . '" />';
					}
				} else {
					echo '<img src="' . $plugin->getPathImgIcon() . '" />';
				}
				echo "<br/>";
				echo '<span class="name">' . $eqLogic->getHumanName(true, true) . '</span>';
				echo '<span class="hiddenAsCard displayTableRight hidden">';
				echo ($eqLogic->getIsVisible() == 1) ? '<i class="fas fa-eye" title="{{Equipement visible}}"></i>' : '<i class="fas fa-eye-slash" title="{{Equipement non visible}}"></i>';
				echo '</span>';
				echo '</div>';
			}
			?>
		</div>
	</div>

	<div class="col-xs-12 eqLogic" style="display: none;">
		<div class="input-group pull-right" style="display:inline-flex">
			<span class="input-group-btn">
				<a class="btn btn-default btn-sm eqLogicAction roundedLeft" data-action="configure"><i class="fas fa-cogs"></i> {{Configuration avancée}}</a><a class="btn btn-default btn-sm eqLogicAction" data-action="copy"><i class="fas fa-copy"></i> {{Dupliquer}}</a><a class="btn btn-sm btn-success eqLogicAction" data-action="save"><i class="fas fa-check-circle"></i> {{Sauvegarder}}</a><a class="btn btn-danger btn-sm eqLogicAction roundedRight" data-action="remove"><i class="fas fa-minus-circle"></i> {{Supprimer}}</a>
			</span>
		</div>
		<ul class="nav nav-tabs" role="tablist">
			<li role="presentation"><a class="eqLogicAction cursor" aria-controls="home" role="tab" data-action="returnToThumbnailDisplay"><i class="fas fa-arrow-circle-left"></i></a></li>
			<li role="presentation" class="active"><a href="#eqlogictab" aria-controls="home" role="tab" data-toggle="tab"><i class="fas fa-tachometer-alt"></i> {{Equipement}}</a></li>
			<li role="presentation"><a href="#commandtab" aria-controls="profile" role="tab" data-toggle="tab"><i class="fas fa-list"></i> {{Commandes}}</a></li>
		</ul>
		<div class="tab-content" style="height:calc(100% - 50px);overflow:auto;overflow-x: hidden;">
			<div role="tabpanel" class="tab-pane active" id="eqlogictab">
				<form class="form-horizontal">
					<fieldset>
						<div class="col-sm-6">
							<legend><i class="fas fa-wrench"></i> {{Paramètres généraux}}</legend>
							<div class="form-group">
								<label class="col-sm-4 control-label">{{Nom de l'équipement}}</label>
								<div class="col-sm-6">
									<input type="text" class="eqLogicAttr form-control" data-l1key="id" style="display: none;" />
									<input type="text" class="eqLogicAttr form-control" data-l1key="name" placeholder="Nom de l'équipement" />
								</div>
							</div>
							<div class="form-group">
								<label class="col-sm-4 control-label">{{Objet parent}}</label>
								<div class="col-sm-6">
									<select class="eqLogicAttr form-control" data-l1key="object_id">
										<option value="">Aucun</option>
										<?php
										$options = '';
										foreach ((jeeObject::buildTree(null, false)) as $object) {
											$options .= '<option value="' . $object->getId() . '">' . str_repeat('&nbsp;&nbsp;', $object->getConfiguration('parentNumber')) . $object->getName() . '</option>';
										}
										echo $options;
										?>
									</select>
								</div>
							</div>
							<div class="form-group">
								<label class="col-sm-4 control-label">{{Catégorie}}</label>
								<div class="col-sm-8">
									<?php
									foreach (jeedom::getConfiguration('eqLogic:category') as $key => $value) {
										echo '<label class="checkbox-inline">';
										echo '<input type="checkbox" class="eqLogicAttr" data-l1key="category" data-l2key="' . $key . '" />' . $value['name'];
										echo '</label>';
									}
									?>
								</div>
							</div>
							<div class="form-group">
								<label class="col-sm-4 control-label">{{Options}}</label>
								<div class="col-sm-6">
									<label class="checkbox-inline"><input type="checkbox" class="eqLogicAttr" data-l1key="isEnable" checked>{{Activer}}</label>
									<label class="checkbox-inline"><input type="checkbox" class="eqLogicAttr" data-l1key="isVisible" checked>{{Visible}}</label>
								</div>
							</div>

							<legend><i class="fas fa-cogs"></i> {{Paramètres spécifiques}}</legend>
							<div class="form-group">
								<label class="col-sm-4 control-label">{{ID}}</label>
								<div class="col-sm-6">
									<input type="text" class="eqLogicAttr form-control" data-l1key="logicalId" placeholder="Logical ID" />
								</div>
							</div>
							<div class="form-group">
								<label class="col-sm-4 control-label">{{Batterie}}</label>
								<div class="col-sm-6">
									<label class="checkbox-inline"><input type="checkbox" class="eqLogicAttr" data-l1key="configuration" data-l2key="noBatterieCheck" />{{Ne pas verifier la batterie}}</label>
								</div>
							</div>
							<div class="form-group">
								<label class="col-sm-4 control-label">{{Autoriser seulement les type (ex  : 0x56,0x55)}}</label>
								<div class="col-sm-6">
									<input class="eqLogicAttr form-control" data-l1key="configuration" data-l2key="packettype::allow" />
								</div>
							</div>

						</div>
						<div class="col-sm-6">
							<legend><i class="fas fa-info"></i> {{Informations}}</legend>
							<div class="form-group">
								<label class="col-sm-4 control-label">{{Changement de pile}}</label>
								<div class="col-sm-6">
									<a id="bt_changeBatteryTo" class="btn btn-default"><i class="fa fa-bolt"></i> {{Récupérer ID}}</a>
								</div>
							</div>
							<div class="form-group">
								<label class="col-sm-4 control-label">{{Equipement}}</label>
								<div class="col-sm-6">
									<select class="eqLogicAttr form-control" data-l1key="configuration" data-l2key="device">
										<option value="">{{Aucun}}</option>
										<?php
										foreach (rfxcom::devicesParameters() as $id => $info) {
											if (!isset($info['name'])) {
												continue;
											}
											if (isset($info['instruction'])) {
												echo '<option value="' . $id . '" data-img="' . rfxcom::getImgFilePath($id) . '" data-instruction="' . $info['instruction'] . '">' . $info['name'] . '</option>';
											} else {
												echo '<option value="' . $id . '" data-img="' . rfxcom::getImgFilePath($id) . '">' . $info['name'] . '</option>';
											}
										}
										?>
									</select>
								</div>
							</div>
							<div id="div_instruction"></div>
							<center>
								<img src="plugins/rfxcom/plugin_info/rfxcom_icon.png" data-original=".jpg" id="img_device" class="img-responsive" style="max-height : 250px;" onerror="this.src='plugins/rfxcom/plugin_info/rfxcom_icon.png'" />
							</center>

						</div>
					</fieldset>
				</form>
			</div>
			<div role="tabpanel" class="tab-pane" id="commandtab">

				<a class="btn btn-success btn-sm cmdAction pull-right" data-action="add" style="margin-top:5px;"><i class="fas fa-plus-circle"></i> {{Ajouter une commande}}</a><br /><br />
				<table id="table_cmd" class="table table-bordered table-condensed">
					<thead>
						<tr>
							<th style="width: 300px;">{{Nom}}</th>
							<th style="width: 130px;">{{Type}}</th>
							<th>{{Logical ID}}</th>
							<th>{{Paramètres}}</th>
							<th style="width:300px;">{{Options}}</th>
							<th>{{Etat}}</th>
							<th style="min-width:80px;width:140px;">{{Actions}}</th>
						</tr>
					</thead>
					<tbody>

					</tbody>
				</table>

			</div>
		</div>

	</div>
</div>

<div title="{{Changement de batterie}}" id="md_changeBattery">
	<div class="alert alert-danger">
		{{Attention le changement de batterie va copier l'ID de votre équipement source vers l'ID de votre équipement cible. Et surtout <strong>SUPPRIMER</strong> votre équipement source}}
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
	<a class="btn btn-success pull-right" id="bt_valideChangeBattery"><i class="fas fa-check"></i> {{Valider}}</a>
	<a class="btn btn-danger pull-right" id="bt_cancelChangeBattery"><i class="fas fa-times"></i> {{Annuler}}</a>
</div>

<?php include_file('desktop', 'rfxcom', 'js', 'rfxcom'); ?>
<?php include_file('core', 'plugin.template', 'js'); ?>