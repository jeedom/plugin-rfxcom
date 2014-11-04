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
    '101' => array(
        'name' => 'RTS Store Somfy',
        'subtype' => array(
            '01' => array(
                'name' => 'Defaut',
                'commands' => array(
                    array('name' => 'Programme', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0, 
                        'logicalId' => '0C1A0000#ID#0700000000'
                    ),
                    array('name' => 'Monter', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1, 
                        'logicalId' => '0C1A0000#ID#0100000000'
                    ),
                    array('name' => 'Descendre', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1, 
                        'logicalId' => '0C1A0000#ID#0300000000'
                    ),
                     array('name' => 'Stop', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0C1A0000#ID#0000000000'
                    ),
                )
            ),
        )
    )
);
?>
