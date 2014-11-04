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
    '104' => array(
        'name' => 'Prise Rising Sun B',
        'subtype' => array(
            '01' => array(
                'name' => 'Defaut',
                'commands' => array(
                    array('name' => 'On B1', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061042010100'
                    ),
                    array('name' => 'Off B1', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061042010000'
                    ),
                    array('name' => 'On B2', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061042020100'
                    ),
                    array('name' => 'Off B2', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061042020000'
                    ),
                    array('name' => 'On B3', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061042030100'
                    ),
                    array('name' => 'Off B3', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061042030000'
                    ),
                    array('name' => 'On B4', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061042040100'
                    ),
                    array('name' => 'Off B4', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061042040000'
                    ),
                )
            ),
        )
    )
);
?>
