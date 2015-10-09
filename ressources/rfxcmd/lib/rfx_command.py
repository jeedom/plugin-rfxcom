#!/usr/bin/python
# coding=UTF-8

# ------------------------------------------------------------------------------
#	
#	RFX_COMMAND.PY
#	
#	2013 Sebastian Sjoholm, sebastian.sjoholm@gmail.com
#
#	All credits for this code goes to the stackoverflow.com and posting;
#	http://stackoverflow.com/questions/16542422/asynchronous-subprocess-with-timeout
#
#	Author: epicbrew
#	
#	This program is free software: you can redistribute it and/or modify
#	it under the terms of the GNU General Public License as published by
#	the Free Software Foundation, either version 3 of the License, or
#	(at your option) any later version.
#	
#	This program is distributed in the hope that it will be useful,
#	but WITHOUT ANY WARRANTY; without even the implied warranty of
#	MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#	GNU General Public License for more details.
#	
#	You should have received a copy of the GNU General Public License
#	along with this program.  If not, see <http://www.gnu.org/licenses/>.
#	
#	Website
#	http://code.google.com/p/rfxcmd/
#
#	$Rev: 464 $
#	$Date: 2013-05-01 22:41:36 +0200 (Wed, 01 May 2013) $
#
# ------------------------------------------------------------------------------

# --------------------------------------------------------------------------
import requests
import logging
import subprocess
import threading

logger = logging.getLogger('rfxcmd')

class Command(object):
	def __init__(self, url,data):
		self.url = url
		self.data = data
		self.process = None
	
	def run(self, timeout):
		def target():
			logger.debug("Send data to jeedom : "+self.url+' => '+str(self.data))
			requests.get(self.url, params=self.data,timeout= (0.5,float(timeout)),verify=False)
			
		thread = threading.Thread(target=target)
		thread.start()

# ----------------------------------------------------------------------------
