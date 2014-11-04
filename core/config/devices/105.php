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
    '105' => array(
        'name' => 'Prise Rising Sun C',
        'subtype' => array(
            '01' => array(
                'name' => 'Defaut',
                'commands' => array(
                    array('name' => 'On C1', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061043010100'
                    ),
                    array('name' => 'Off C1', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061043010000'
                    ),
                    array('name' => 'On C2', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061043020100'
                    ),
                    array('name' => 'Off C2', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061043020000'
                    ),
                    array('name' => 'On C3', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061043030100'
                    ),
                    array('name' => 'Off C3', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061043030000'
                    ),
                    array('name' => 'On C4', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 0,
                        'logicalId' => '0710061043040100'
                    ),
                    array('name' => 'Off C4', 'type' => 'action', 'subtype' => 'other', 'isVisible' => 1,
                        'logicalId' => '0710061043040000'
                    ),
                )
            ),
        )
    )
);
?>
