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
    '106' => array(
        'name' => 'Prise Rising Sun D',
        'subtype' => array(
            '01' => array(
                'name' => 'Defaut',
                'commands' => array(
                    array('name' => 'On D1', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061044010100'
                    ),
                    array('name' => 'Off D1', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061044010000'
                    ),
                    array('name' => 'On D2', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061044020100'
                    ),
                    array('name' => 'Off D2', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061044020000'
                    ),
                    array('name' => 'On D3', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061044030100'
                    ),
                    array('name' => 'Off D3', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061044030000'
                    ),
                    array('name' => 'On D4', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061044040100'
                    ),
                    array('name' => 'Off D4', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061044040000'
                    ),
                )
            ),
        )
    )
);
?>
