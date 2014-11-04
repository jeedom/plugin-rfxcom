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
    '5C' => array(
        'name' => 'Courant',
        'subtype' => array(
            '01' => array(
                'name' => 'Capteur de puissance',
                'commands' => array(
                    array('name' => 'Facteur de puissance', 'type' => 'info', 'subtype' => 'numeric', 'isVisible' => 1, 'isHistorized' => 1, 'unite' => '', 'eventOnly' => 1,
                        'logicalId' => 'powerfactor'
                    ),
                    array('name' => 'Frequence', 'type' => 'info', 'subtype' => 'numeric', 'isVisible' => 1, 'isHistorized' => 1, 'unite' => 'hz', 'eventOnly' => 1,
                        'logicalId' => 'frequency'
                    ),
                    array('name' => 'Voltage', 'type' => 'info', 'subtype' => 'numeric', 'isVisible' => 1, 'isHistorized' => 1, 'unite' => 'V', 'eventOnly' => 1,
                        'logicalId' => 'voltage'
                    ),
                    array('name' => 'Courant', 'type' => 'info', 'subtype' => 'numeric', 'isVisible' => 1, 'isHistorized' => 1, 'unite' => 'A', 'eventOnly' => 1,
                        'logicalId' => 'current'
                    ),
                    array('name' => 'Puissance', 'type' => 'info', 'subtype' => 'numeric', 'isVisible' => 1, 'isHistorized' => 1, 'unite' => 'W', 'eventOnly' => 1,
                        'logicalId' => 'instantpower'
                    ),
                    array('name' => 'Consommation', 'type' => 'info', 'subtype' => 'numeric', 'isVisible' => 1, 'isHistorized' => 1, 'unite' => 'kWh', 'eventOnly' => 1,
                        'logicalId' => 'totalusage'
                    ),
                    array('name' => 'Signal', 'type' => 'info', 'subtype' => 'numeric', 'isVisible' => 0, 'isHistorized' => 0, 'unite' => '', 'eventOnly' => 1,
                        'logicalId' => 'signal'
                    ),
                )
            ),
        ),
    ),
);
