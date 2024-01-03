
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

$("#md_changeBattery").dialog({
  closeText: '',
  autoOpen: false,
  modal: true,
  height: 400,
  width: 600,
  position: { my: 'center', at: 'center', of: window },
  open: function () {
    $("body").css({ overflow: 'hidden' });
  },
  beforeClose: function (event, ui) {
    $("body").css({ overflow: 'inherit' });
  }
});

$('#bt_changeBatteryTo').off('click').on('click', function () {
  $('#span_eqLogicFromId').value($('.eqLogicAttr[data-l1key=id]').value());
  $('#span_eqLogicFromName').value($('.eqLogicAttr[data-l1key=name]').value());
  $('#sel_eqLogicToId option').show();
  $('#sel_eqLogicToId option[value=' + $('.eqLogicAttr[data-l1key=id]').value() + ']').hide();
  $("#md_changeBattery").dialog('open');
});

$('#bt_cancelChangeBattery').off('click').on('click', function () {
  $("#md_changeBattery").dialog('close');
});

$('#bt_valideChangeBattery').off('click').on('click', function () {
  $("#md_changeBattery").dialog('close');
  $.ajax({
    type: "POST",
    url: "plugins/rfxcom/core/ajax/rfxcom.ajax.php",
    data: {
      action: "changeBattery",
      from: $('#span_eqLogicFromId').value(),
      to: $('#sel_eqLogicToId').value(),
    },
    dataType: 'json',
    error: function (request, status, error) {
      handleAjaxError(request, status, error);
    },
    success: function (data) {
      if (data.state != 'ok') {
        $('#div_alert').showAlert({ message: data.result, level: 'danger' });
        return;
      }
      var vars = getUrlVars();
      var url = 'index.php?';
      for (var i in vars) {
        if (i != 'id' && i != 'saveSuccessFull' && i != 'removeSuccessFull') {
          url += i + '=' + vars[i].replace('#', '') + '&';
        }
      }
      url += 'id=' + $('#sel_eqLogicToId').value();
      window.location.href = url;
    }
  });
});

$('#bt_healthrfx').off('click').on('click', function () {
  $('#md_modal').dialog({ title: "{{Santé Rfxcom}}" }).load('index.php?v=d&plugin=rfxcom&modal=health').dialog('open');
});

$('.eqLogicAttr[data-l1key=configuration][data-l2key=device]').off('change').on('change', function () {
  var instruction = $('.eqLogicAttr[data-l1key=configuration][data-l2key=device] option:selected').attr('data-instruction');
  $('#div_instruction').empty();
  if (instruction != '' && instruction != undefined) {
    $('#div_instruction').html('<div class="alert alert-info">' + instruction + '</div>');
  }
  if ($('.li_eqLogic.active').attr('data-eqlogic_id') != '' && $(this).value() != '') {
    var img = $('.eqLogicAttr[data-l1key=configuration][data-l2key=device] option:selected').attr('data-img')
    $('#img_device').attr("src", 'plugins/rfxcom/core/config/devices/' + img);
  } else {
    $('#img_device').attr("src", 'plugins/rfxcom/plugin_info/rfxcom_icon.png');
  }
});

$('body').off('change', '.cmd .cmdAttr[data-l1key=type]').on('change', '.cmd .cmdAttr[data-l1key=type]', function () {
  if ($(this).value() == 'action') {
    $(this).closest('.cmd').find('.cmdAttr[data-l1key=configuration][data-l2key=id]').show();
    $(this).closest('.cmd').find('.cmdAttr[data-l1key=configuration][data-l2key=group]').show();
    $(this).closest('.cmd').find('.cmdAttr[data-l1key=configuration][data-l2key=message]').show();
    $(this).closest('.cmd').find('.cmdAttr[data-l1key=logicalId]').hide();
  } else {
    $(this).closest('.cmd').find('.cmdAttr[data-l1key=configuration][data-l2key=id]').hide();
    $(this).closest('.cmd').find('.cmdAttr[data-l1key=configuration][data-l2key=group]').hide();
    $(this).closest('.cmd').find('.cmdAttr[data-l1key=configuration][data-l2key=message]').hide();
    $(this).closest('.cmd').find('.cmdAttr[data-l1key=logicalId]').show();
  }
});


$("#table_cmd").sortable({ axis: "y", cursor: "move", items: ".cmd", placeholder: "ui-state-highlight", tolerance: "intersect", forcePlaceholderSize: true });


function addCmdToTable(_cmd) {
  if (!isset(_cmd)) {
    var _cmd = { configuration: {} };
  }
  var tr = '<tr class="cmd" data-cmd_id="' + init(_cmd.id) + '">';
  tr += '<td>';
  tr += '<div class="input-group">'
  tr += '<input class="cmdAttr form-control input-sm roundedLeft" data-l1key="name" placeholder="{{Nom de la commande}}">'
  tr += '<span class="input-group-btn"><a class="cmdAction btn btn-sm btn-default" data-l1key="chooseIcon" title="{{Choisir une icône}}"><i class="fas fa-icons"></i></a></span>'
  tr += '<span class="cmdAttr input-group-addon roundedRight" data-l1key="display" data-l2key="icon" style="font-size:19px;padding:0 5px 0 0!important;"></span>'
  tr += '</div>'
  tr += '<select class="cmdAttr form-control input-sm" data-l1key="value" style="display:none;margin-top:5px;" title="{{Commande info liée}}">'
  tr += '<option value="">{{Aucune}}</option>'
  tr += '</select>'
  tr += '</td>';
  tr += '<td>';
  tr += '<input class="cmdAttr form-control input-sm" data-l1key="id" style="display : none;">';
  tr += '<span class="type" type="' + init(_cmd.type) + '">' + jeedom.cmd.availableType() + '</span>';
  tr += '<span class="subType" subType="' + init(_cmd.subType) + '"></span>';
  tr += '</td>';
  tr += '<td><input class="cmdAttr form-control input-sm" data-l1key="logicalId" style="width : 70%; display : inline-block;" placeholder="{{Commande}}">';
  tr += '<input class="cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="message" style="width : 70%;" placeholder="{{Commande}}">';

  tr += '<input class="cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="id" placeholder="{{ID}}" style="margin-top : 5px;margin-right:2px;width:24%;display:inline-block;">';
  tr += ' <input class="cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="group" style="width : 20%; display : inline-block;" placeholder="{{Groupe}}">';
  tr += '</td>';
  tr += '<td>';

  tr += '<input class="cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="returnStateValue" placeholder="{{Valeur retour d\'état}}" style="width:48%;display:inline-block;">';
  tr += '<input class="cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="returnStateTime" placeholder="{{Durée avant retour d\'état (min)}}" style="width:48%;display:inline-block;margin-left:2px;">';
  tr += '<select class="cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="updateCmdId" style="display : none;" title="Commande d\'information à mettre à jour">';
  tr += '<option value="">Aucune</option>';
  tr += '</select>';
  tr += '<input class="cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="updateCmdToValue" placeholder="Valeur de l\'information" style="display : none;margin-top : 5px;">';
  tr += '</td>';
  tr += '<td>';
  tr += '<label class="checkbox-inline"><input type="checkbox" class="cmdAttr" data-l1key="isVisible" checked/>{{Afficher}}</label> '
  tr += '<label class="checkbox-inline"><input type="checkbox" class="cmdAttr" data-l1key="isHistorized" checked/>{{Historiser}}</label> '
  tr += '<label class="checkbox-inline"><input type="checkbox" class="cmdAttr" data-l1key="display" data-l2key="invertBinary"/>{{Inverser}}</label> '
  tr += '<div style="margin-top:7px;">'
  tr += '<input class="tooltips cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="minValue" placeholder="{{Min}}" title="{{Min}}" style="width:30%;max-width:80px;display:inline-block;margin-right:2px;">'
  tr += '<input class="tooltips cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="maxValue" placeholder="{{Max}}" title="{{Max}}" style="width:30%;max-width:80px;display:inline-block;margin-right:2px;">'
  tr += '<input class="tooltips cmdAttr form-control input-sm" data-l1key="unite" placeholder="Unité" title="{{Unité}}" style="width:30%;max-width:80px;display:inline-block;margin-right:2px;">'
  tr += '<input class="tooltips cmdAttr form-control input-sm" data-l1key="configuration" data-l2key="listValue" placeholder="{{Liste de valeur|texte séparé par ;}}" title="{{Liste}}">';
  tr += '</div>'
  tr += '</td>';
  tr += '<td>';
  tr += '<span class="cmdAttr" data-l1key="htmlstate"></span>';
  tr += '</td>';
  tr += '<td>';
  if (is_numeric(_cmd.id)) {
    tr += '<a class="btn btn-default btn-xs cmdAction" data-action="configure"><i class="fas fa-cogs"></i></a> ';
    tr += '<a class="btn btn-default btn-xs cmdAction" data-action="test"><i class="fas fa-rss"></i> {{Tester}}</a>';
  }
  tr += '<i class="fas fa-minus-circle pull-right cmdAction cursor" data-action="remove" title="{{Supprimer la commande}}"></i></td>'
  tr += '</tr>';
  $('#table_cmd tbody').append(tr);
  var tr = $('#table_cmd tbody tr').last();
  jeedom.eqLogic.buildSelectCmd({
    id: $('.eqLogicAttr[data-l1key=id]').value(),
    filter: { type: 'info' },
    error: function (error) {
      $('#div_alert').showAlert({ message: error.message, level: 'danger' });
    },
    success: function (result) {
      tr.find('.cmdAttr[data-l1key=value]').append(result);
      tr.find('.cmdAttr[data-l1key=configuration][data-l2key=updateCmdId]').append(result);
      tr.setValues(_cmd, '.cmdAttr');
      jeedom.cmd.changeType(tr, init(_cmd.subType));
    }
  });
}

$('.changeIncludeState').off('click').on('click', function () {
  var el = $(this);
  jeedom.config.save({
    plugin: 'rfxcom',
    configuration: { autoDiscoverEqLogic: el.attr('data-state') },
    error: function (error) {
      $('#div_alert').showAlert({ message: error.message, level: 'danger' });
    },
    success: function () {
      if (el.attr('data-state') == 1) {
        $.hideAlert();
        $('.changeIncludeState').attr('data-state', 0);
        $('.changeIncludeState.card span').text('{{Arrêter l\'inclusion}}');
        $('#div_inclusionAlert').showAlert({ message: '{{Vous êtes en mode inclusion. Recliquez sur le bouton d\'inclusion pour sortir de ce mode}}', level: 'warning', ttl: 0 });
      } else {
        $.hideAlert();
        $('.changeIncludeState').attr('data-state', 1);
        $('.changeIncludeState.card span').text('{{Mode inclusion}}');
        $('#div_inclusionAlert').hideAlert();
      }
    }
  });
  $.ajax({
    type: "POST",
    url: "plugins/rfxcom/core/ajax/rfxcom.ajax.php",
    data: {
      action: "changeIncludeState",
      state: $(this).attr('data-state')
    },
    dataType: 'json',
    error: function (request, status, error) {
      handleAjaxError(request, status, error);
    },
    success: function (data) {
      if (data.state != 'ok') {
        $('#div_alert').showAlert({ message: data.result, level: 'danger' });
        return;
      }
    }
  });
});



$('body').off('rfxcom::include_mode').on('rfxcom::include_mode', function (_event, _options) {
  if (_options['state'] == 1) {
    if ($('.include').attr('data-state') != 0) {
      $.hideAlert();
      $('.include').attr('data-state', 0);
      $('.include.card span').text('{{Arrêter l\'inclusion}}');
      $('#div_inclusionAlert').showAlert({ message: '{{Vous etes en mode inclusion. Recliquez sur le bouton d\'inclusion pour sortir de ce mode}}', level: 'warning', ttl: 0 });
    }
  } else if ($('.include').attr('data-state') != 1) {
    $.hideAlert();
    $('.include').attr('data-state', 1);
    $('.include.card span').text('{{Mode inclusion}}');
  }
});

$('body').off('rfxcom::includeDevice').on('rfxcom::includeDevice', function (_event, _options) {
  if (modifyWithoutSave) {
    $('#div_inclusionAlert').showAlert({ message: '{{Un périphérique vient d\'être inclu/exclu. Veuillez réactualiser la page}}', level: 'warning' });
  } else {
    if (_options == '') {
      window.location.reload();
    } else {
      window.location.href = 'index.php?v=d&p=rfxcom&m=rfxcom&id=' + _options;
    }
  }
});
