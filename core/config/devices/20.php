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
    '20' => array(
        'name' => 'Sécurity 1',
        'subtype' => array(
            '00' => array(
                'name' => 'Securite',
                'category' => array('security' => 1),
                'commands' => array(
                    array('name' => 'Alerte', 'type' => 'info', 'subtype' => 'binary', 'isVisible' => 1, 'isHistorized' => 1, 'unite' => '', 'eventOnly' => 1,
                        'logicalId' => 'status', 'configuration' => array('returnStateTime' => '4', 'returnStateValue' => '0'), 'display' => array('invertBinary' => 1)
                    ),
                    array('name' => 'Signal', 'type' => 'info', 'subtype' => 'numeric', 'isVisible' => 0, 'isHistorized' => 0, 'unite' => '', 'eventOnly' => 1,
                        'logicalId' => 'signal'
                    ),
                )
            ),
            '03' => array(
                'name' => 'Securite',
                'category' => array('security' => 1),
                'commands' => array(
                    array('name' => 'Alerte', 'type' => 'info', 'subtype' => 'binary', 'isVisible' => 1, 'isHistorized' => 1, 'unite' => '', 'eventOnly' => 1,
                        'logicalId' => 'status', 'configuration' => array('returnStateTime' => '4', 'returnStateValue' => '0'), 'display' => array('invertBinary' => 1)
                    ),
                    array('name' => 'Signal', 'type' => 'info', 'subtype' => 'numeric', 'isVisible' => 0, 'isHistorized' => 0, 'unite' => '', 'eventOnly' => 1,
                        'logicalId' => 'signal'
                    ),
                )
            ),
            '06' => array(
                'name' => 'Securite',
                'category' => array('security' => 1),
                'commands' => array(
                    array('name' => 'Alerte', 'type' => 'info', 'subtype' => 'binary', 'isVisible' => 1, 'isHistorized' => 1, 'unite' => '', 'eventOnly' => 1,
                        'logicalId' => 'status', 'configuration' => array('returnStateTime' => '4', 'returnStateValue' => '0'), 'display' => array('invertBinary' => 1)
                    ),
                    array('name' => 'Signal', 'type' => 'info', 'subtype' => 'numeric', 'isVisible' => 0, 'isHistorized' => 0, 'unite' => '', 'eventOnly' => 1,
                        'logicalId' => 'signal'
                    ),
                )
            ),
            '08' => array(
                'name' => 'Securite',
                'category' => array('security' => 1),
                'commands' => array(
                    array('name' => 'Alerte', 'type' => 'info', 'subtype' => 'binary', 'isVisible' => 1, 'isHistorized' => 1, 'unite' => '', 'eventOnly' => 1,
                        'logicalId' => 'status', 'configuration' => array('returnStateTime' => '4', 'returnStateValue' => '0'), 'display' => array('invertBinary' => 1)
                    ),
                    array('name' => 'Signal', 'type' => 'info', 'subtype' => 'numeric', 'isVisible' => 0, 'isHistorized' => 0, 'unite' => '', 'eventOnly' => 1,
                        'logicalId' => 'signal'
                    ),
                    array('name' => 'Panic', 'type' => 'action', 'other' => 'numeric', 'isVisible' => 1, 'isHistorized' => 0, 'unite' => '', 'logicalId' => '08200306#ID#0600',
                        'display' => array(
                            'icon' => 'icon jeedom-alerte2'
                        )
                    ),
                )
            )
        )
    )
);
?>
