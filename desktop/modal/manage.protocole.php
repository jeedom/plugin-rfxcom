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


if (!isConnect('admin')) {
    throw new Exception('401 Unauthorized');
}
include_file('3rdparty', 'jquery.tablesorter/theme.bootstrap', 'css');
include_file('3rdparty', 'jquery.tablesorter/jquery.tablesorter.min', 'js');
include_file('3rdparty', 'jquery.tablesorter/jquery.tablesorter.widgets.min', 'js');
?>
<div id='div_rfxProtocoleAlert' style="display: none;"></div>
<a class="btn btn-success btn-xs pull-right" id="bt_saveRfxProtocole"><i class="fa fa-check-circle"></i> Enregistrer</a><br/><br/>

<div class="alert alert-info">{{Attention à ne pas activer tous les protocoles en même, certain sont incompatible entre ou peuvent diminuer les performances d'autres protocoles}}</div>

<table id="table_rfxcomProtocole" class="table table-bordered table-condensed tablesorter">
    <thead>
        <tr>
            <th>{{Protocole}}</th>
            <th>{{Nom}}</th>
            <th>{{Actif}}</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>0</td>
            <td>Undecoded</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::0" /></td>
        </tr>
        <tr>
            <td>1</td>
            <td>RFU</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::1" /></td>
        </tr>
        <tr>
            <td>2</td>
            <td>Byron SX</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::2" /></td>
        </tr>
        <tr>
            <td>3</td>
            <td>RSL</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::3" /></td>
        </tr>
        <tr>
            <td>4</td>
            <td>Lightning4</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::4" /></td>
        </tr>
        <tr>
            <td>5</td>
            <td>FineOffset / Viking</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::5" /></td>
        </tr>
        <tr>
            <td>6</td>
            <td>Rubicson</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::6" /></td>
        </tr>
        <tr>
            <td>7</td>
            <td>AE Blyss</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::7" /></td>
        </tr>
        <tr>
            <td>8</td>
            <td>Blinds T1/T2/T3/T4</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::8" /></td>
        </tr>
        <tr>
            <td>9</td>
            <td>Blinds T0</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::9" /></td>
        </tr>
        <tr>
            <td>10</td>
            <td>ProGuard</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::10" /></td>
        </tr>
        <tr>
            <td>11</td>
            <td>FS20</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::11" /></td>
        </tr>
        <tr>
            <td>12</td>
            <td>La Crosse</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::12" /></td>
        </tr>
        <tr>
            <td>13</td>
            <td>Hideki / UPM</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::13" /></td>
        </tr>
        <tr>
            <td>14</td>
            <td>AD Lightwave RF</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::14" /></td>
        </tr>
        <tr>
            <td>15</td>
            <td>Mertik</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::15" /></td>
        </tr>
        <tr>
            <td>16</td>
            <td>Visonic</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::16" /></td>
        </tr>
        <tr>
            <td>17</td>
            <td>ATI</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::17" /></td>
        </tr>
        <tr>
            <td>18</td>
            <td>Oregon Scientific</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::18" /></td>
        </tr>
        <tr>
            <td>19</td>
            <td>Meiantech</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::19" /></td>
        </tr>
        <tr>
            <td>20</td>
            <td>HomeEasy EU</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::20" /></td>
        </tr>
        <tr>
            <td>21</td>
            <td>AC</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::21" /></td>
        </tr>
        <tr>
            <td>22</td>
            <td>ARC</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::22" /></td>
        </tr>
        <tr>
            <td>23</td>
            <td>X10</td>
            <td><input type="checkbox" class="configKey" data-l1key="protocol::23" /></td>
        </tr>
    </tbody>
</table>

<script>
    initTableSorter();

    jeedom.config.load({
        configuration: $('#table_rfxcomProtocole').getValues('.configKey')[0],
        plugin: 'rfxcom',
        error: function (error) {
            $('#div_rfxProtocoleAlert').showAlert({message: error.message, level: 'danger'});
        },
        success: function (data) {
            $('#table_rfxcomProtocole').setValues(data, '.configKey');
            modifyWithoutSave = false;
        }
    });


    $("#bt_saveRfxProtocole").on('click', function (event) {
        $.hideAlert();
        jeedom.config.save({
            configuration: $('#table_rfxcomProtocole').getValues('.configKey')[0],
            plugin: 'rfxcom',
            error: function (error) {
                $('#div_rfxProtocoleAlert').showAlert({message: error.message, level: 'danger'});
            },
            success: function () {
                $('#div_rfxProtocoleAlert').showAlert({message: '{{Sauvegarde réussie. Le démon va etre relancé}}', level: 'success'});
                $.ajax({// fonction permettant de faire de l'ajax
                    type: "POST", // methode de transmission des données au fichier php
                    url: "plugins/rfxcom/core/ajax/rfxcom.ajax.php", // url du fichier php
                    data: {
                        action: "stopDeamon",
                    },
                    dataType: 'json',
                    error: function (request, status, error) {
                        handleAjaxError(request, status, error);
                    },
                    success: function (data) { // si l'appel a bien fonctionné
                        if (data.state != 'ok') {
                            $('#div_alert').showAlert({message: data.result, level: 'danger'});
                            return;
                        }
                    }
                });
                jeedom.config.load({
                    configuration: $('#table_rfxcomProtocole').getValues('.configKey')[0],
                    plugin: 'rfxcom',
                    error: function (error) {
                        $('#div_alert').showAlert({message: error.message, level: 'danger'});
                    },
                    success: function (data) {
                        $('#table_rfxcomProtocole').setValues(data, '.configKey');
                        modifyWithoutSave = false;
                    }
                });
            }
        });
    });
</script>

