# This file is part of Jeedom.
#
# Jeedom is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Jeedom is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Jeedom. If not, see <http://www.gnu.org/licenses/>.

import asyncio
import shared
import sys
import time
import traceback
import threading

from jeedomdaemon.base_config import BaseConfig
from jeedomdaemon.base_daemon import BaseDaemon

from jeedom.jeedom import jeedom_utils, jeedom_serial

class RFXComConfig(BaseConfig):
    def __init__(self):
        super().__init__()

        self.add_argument("--device", help="Device", type=str, default='auto')
        self.add_argument("--protocol", help="Protocol to enable", type=str, default=None)
        self.add_argument("--serialrate", help="Device serial rate", type=int, default=38400)

    @property
    def device(self):
        return str(self._args.device)

    @property
    def protocol(self):
        return str(self._args.protocol)

    @property
    def serialrate(self):
        return int(self._args.serialrate)

class RFXComDaemon(BaseDaemon):
    def __init__(self) -> None:
        self._config = RFXComConfig()
        super().__init__(self._config, self.on_start, self.on_message, self.on_stop)

        self._device = self._config.device
        if self._device == 'auto':
            self._device = jeedom_utils.find_tty_usb('0403','6001','rfx')
            if self._device is None:
                self._device = jeedom_utils.find_tty_usb('0403','6015','rfx')

        self._should_stop = False

    async def on_start(self):
        self._logger.debug("Start...")

        if self._device is None:
            self._logger.error('No device found')
            raise ValueError('No device found')

        self._logger.info('Find device : %s', self._device)

        self._serial = jeedom_serial(device=self._device, rate=self._config.serialrate, timeout=9)

        self._serial.open()

        threading.Thread(target=self.read_rfxcom,args=('read',), daemon=True).start()
        self._logger.debug('Read Device Thread Launched')

        await asyncio.sleep(1)
        self._logger.debug("Send rfxcomd_reset")
        self._serial.write(bytes.fromhex('0d00000000000000000000000000'))
        self._logger.debug("Sleep 1 sec")
        await asyncio.sleep(1)
        self._serial.flushInput()
        self._logger.debug("Send get status test")
        self._serial.write(bytes.fromhex('0d00000102000000000000000000'))
        shared.STATUS_PENDING = 1
        error_log = False
        while shared.STATUS_PENDING == 1:
            if (error_log) :
                await asyncio.sleep(1)
            else :
                error_log = True
                self._logger.error("Timeout waiting status, is your rfxcom firmware up to date ?")
        try:
            wantedprotocol = self.setprotocol(str.split(self._config.protocol, ','),1)
        except Exception as e:
            self._logger.error("Could not create protocol message: %s", e)
            self._logger.debug(traceback.format_exc())
            pass
        self._logger.debug("Protocol actually activated " + str(jeedom_utils.ByteToHex(shared.STATUS_PENDING)).replace(' ','')[14:22].lower())
        self._logger.debug("Actual Frequency " + str(jeedom_utils.ByteToHex(shared.STATUS_PENDING)).replace(' ','')[10:12])
        self._logger.debug("Wanted protocol " + wantedprotocol[14:22].lower())
        if (str(jeedom_utils.ByteToHex(shared.STATUS_PENDING)).replace(' ','')[14:22].lower() != wantedprotocol[14:22].lower()) or str(jeedom_utils.ByteToHex(shared.STATUS_PENDING)).replace(' ','')[10:12] != '53':
            self._logger.debug("Setting protocols as we need to change it")
            try:
                self.setprotocol(str.split(self._config.protocol, ','))
            except Exception as e:
                self._logger.error("Could not create protocol message")
                self._logger.debug(traceback.format_exc())
                pass
            shared.STATUS_PENDING = 2
            error_log = False
            while shared.STATUS_PENDING == 2:
                if (error_log) :
                    await asyncio.sleep(1)
                else :
                    error_log = True
                    self._logger.error("Timeout waiting status, is your rfxcom firmware up to date ?")
            self._logger.debug("Protocol actually activated " + str(jeedom_utils.ByteToHex(shared.STATUS_PENDING)).replace(' ','')[14:22].lower())
            self._logger.debug("Actual Frequency " + str(jeedom_utils.ByteToHex(shared.STATUS_PENDING)).replace(' ','')[10:12])
            self._logger.debug("Wanted protocol " + wantedprotocol[14:22].lower())
            if (str(jeedom_utils.ByteToHex(shared.STATUS_PENDING)).replace(' ','')[14:22].lower() != wantedprotocol[14:22].lower()) or str(jeedom_utils.ByteToHex(shared.STATUS_PENDING)).replace(' ','')[10:12] != '53':
                self._logger.error("Issue setting protocol or frequency maybe incompatible protocols choosen or too old firmware, shutdown")
        self._logger.debug("All is ok, sending start")
        self._serial.write(bytes.fromhex('0d00000207000000000000000000'))
        shared.STATUS_PENDING = 3
        while shared.STATUS_PENDING == 3:
            if (shared.PENDING_TIME + 59) > int(time.time()) :
                shared.PENDING_TIME = int(time.time())
            else :
                self._logger.error("Timeout waiting status, is your rfxcom firmware up to date ?")
                asyncio.create_task(self.stop())

    async def on_message(self, message: list):
        if message['cmd'] == 'add':
            self._logger.debug('Add device : %s', message['device'])
            if 'id' in message['device'] :
                shared.KNOWN_DEVICES[message['device']['id']] = message['device']['id']
        elif message['cmd'] == 'remove':
            self._logger.debug('Remove device : %s', message['device'])
            if 'id' in message['device'] and message['device']['id'] in shared.KNOWN_DEVICES :
                del shared.KNOWN_DEVICES[message['device']['id']]
        elif message['cmd'] == 'include_mode':
            if int(message['state']) == 1:
                self._logger.debug('Enter in include mode')
                shared.INCLUDE_MODE = True
            else :
                self._logger.debug('Leave in include mode')
                shared.INCLUDE_MODE = False
            self.create_task_send_to_jeedom({'include_mode' : message['state']})
        elif message['cmd'] == 'send':
            if isinstance(message['data'], list):
                for data in message['data']:
                    try:
                        self.send_rfxcom(data)
                    except Exception as e:
                        self._logger.error('Send command to rfxcom error : %s', e)
            else:
                try:
                    self.send_rfxcom(message['data'])
                except Exception as e:
                    self._logger.error('Send command to rfxcom error : %s', e)

    async def on_stop(self):
        self._should_stop = True
        self._serial.close()

    def read_rfxcom(self, name):
        time.sleep(0.02)
        while not self._should_stop:
            message = None
            byte = None
            try:
                byte = self._serial.read()
            except Exception as e:
                self._logger.error("Error in read_rfxcom: %s", e)
                if str(e) == '[Errno 5] Input/output error':
                    self._logger.error("Exit 1 because this exeption is fatal")
                    self._loop.create_task(self.stop())
                time.sleep(0.02)
                continue
            try:
                if byte != 0 and byte != None and len(byte) > 0:
                    message = byte + self._serial.readbytes(int.from_bytes(byte,'big'))
                    self._logger.debug("Message: " + str(jeedom_utils.ByteToHex(message)))
                    if jeedom_utils.dec2hex(message[0]) != "0x00":
                        if (len(message) - 1) == message[0]:
                            try:
                                self.decodePacket(message)
                            except Exception as e:
                                self._logger.error("Error: unrecognizable packet (" + jeedom_utils.ByteToHex(message) + ")"+' : '+str(e))
                                self._logger.debug(traceback.format_exc())
                        else:
                            self._logger.error("Error: Incoming packet not valid length (" + jeedom_utils.ByteToHex(message) + ")." )
            except OSError as e:
                self._logger.error("Error in read_rfxcom on decode message : " + str(jeedom_utils.ByteToHex(message))+" => "+str(e))
            time.sleep(0.02)
        self._logger.debug("Read Device Thread stopped")

    def setprotocol(self, protocol,nosend = 0):
        msg = []
        msg3 = []
        msg4 = []
        msg5 = []
        msg6 = []
        for i in range(33):
            if str(i) in protocol:
                msg.insert(i, 1)
            else:
                msg.insert(i, 0)
        msg3 = msg[0:8]
        msg4 = msg[8:16]
        msg5 = msg[16:24]
        msg6 = msg[24:32]
        try:
            msg3_bin = str(msg[0]) + str(msg[1]) + str(msg[2]) + str(msg[3]) + str(msg[4]) + str(msg[5]) + str(msg[6]) + str(msg[7])
            msg3_int = int(msg3_bin,2)
            msg3_hex = hex(msg3_int)[2:].zfill(2)
            msg4_bin = str(msg[8]) + str(msg[9]) + str(msg[10]) + str(msg[11]) + str(msg[12]) + str(msg[13]) + str(msg[14]) + str(msg[15])
            msg4_int = int(msg4_bin,2)
            msg4_hex = hex(msg4_int)[2:].zfill(2)
            msg5_bin = str(msg[16]) + str(msg[17]) + str(msg[18]) + str(msg[19]) + str(msg[20]) + str(msg[21]) + str(msg[22]) + str(msg[23])
            msg5_int = int(msg5_bin,2)
            msg5_hex = hex(msg5_int)[2:].zfill(2)
            msg6_bin = str(msg[24]) + str(msg[25]) + str(msg[26]) + str(msg[27]) + str(msg[28]) + str(msg[29]) + str(msg[30]) + str(msg[31])
            msg6_int = int(msg6_bin,2)
            msg6_hex = hex(msg6_int)[2:].zfill(2)
        except Exception as e:
            self._logger.error("Error: %s", e)
            sys.exit(1)
        self._logger.debug("msg3: %s / %s", msg3, msg3_hex)
        self._logger.debug("msg4: %s / %s", msg4, msg4_hex)
        self._logger.debug("msg5: %s / %s", msg5, msg5_hex)
        self._logger.debug("msg6: %s / %s", msg6, msg6_hex)
        command = "0d00000203531C%s%s%s%s000000" % (msg3_hex, msg4_hex, msg5_hex, msg6_hex)
        self._logger.debug("Command: %s" % command)
        if nosend == 0:
            self._logger.debug("Write it to serial")
            self._serial.write(bytes.fromhex(command))
        else:
            return command

    def send_rfxcom(self, message):
        if self.test_rfxcom(message):
            self._serial.flushOutput()
            self._serial.flushInput()
            self._logger.debug("Write message to serial port")
            self._serial.write(bytes.fromhex(message))
            self._logger.debug("Write message ok: %s", message)
        else:
            self._logger.error("Invalid message from socket.")

    def test_rfxcom(self, message):
        self._logger.debug("Test message: " + message)
        if len(message) % 2:
            self._logger.debug("Error: Packet length not even")
            return False
        if message == 0:
            self._logger.debug("Error: Packet first byte is 00")
            return False
        if not len(message) > 1:
            self._logger.debug("Error: Packet is not longer than one byte")
            return False
        return True

    def decodePacket(self, message):
        self._logger.debug("Decode : " + str(jeedom_utils.ByteToHex(message)))
        if not self.test_rfxcom(jeedom_utils.ByteToHex(message)):
            self._logger.error("The incoming message is invalid (" + jeedom_utils.ByteToHex(message) + ")")
        packetType = jeedom_utils.dec2hex(message[1])
        length = message[0]+1
        self._logger.debug("PacketType: %s", packetType)
        self._logger.debug("Length: %s", length)
        infos = None
        if 'RfxPacket.'+str(packetType) in sys.modules:
            infos = sys.modules['RfxPacket.'+str(packetType)].parse(message)
            if infos != None and 'id' in  infos:
                self._logger.debug("Decoded info : %s", infos)
                try:
                    if infos['id'] not in shared.KNOWN_DEVICES:
                        self._logger.debug("unknown device id : %s", infos['id'])
                        if not shared.INCLUDE_MODE:
                            return
                        self.create_task_send_to_jeedom({'include_mode' : 0})
                        shared.INCLUDE_MODE = False
                    self._logger.debug("Device is known id : %s", infos['id'])
                    key = 'devices::'+infos['id']+str(infos['packettype']).replace('0x','')
                    self.create_task_add_change(key,infos)
                except Exception as e:
                    self._logger.error('Error on send info to Jeedom : %s', e)
                    self._logger.debug(traceback.format_exc())
                    return
        else:
            self._logger.debug("No decoder found")
        return

daemon = RFXComDaemon()
from RfxPacket import * # keep import here due to usage of logging or daemon logs won't be visible
daemon.run()