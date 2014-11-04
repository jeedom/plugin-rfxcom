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

global $deviceConfiguration;
$deviceConfiguration = array(
    '102' => array(
        'name' => 'Prise Blyss',
        'subtype' => array(
            '01' => array(
                'name' => 'Defaut',
                'commands' => array(
                    array('name' => 'On', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0B150000#ID#0300000000',
                        'updateCmdId' => 'Etat',
                        'updateCmdToValue' => '1',
                    ),
                    array('name' => 'Off', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0B150000#ID#0301000000',
                        'updateCmdId' => 'Etat',
                        'updateCmdToValue' => '0',
                    ),
                    array('name' => 'Etat', 'type' => 'info', 'subtype' => 'binary', 'isVisible' => 1, 'isHistorized' => 0, 'unite' => '', 'eventOnly' => 1,
                    ),
                )
            ),
        )
    )
);
?>
