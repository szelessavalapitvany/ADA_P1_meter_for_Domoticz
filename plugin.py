"""
ADA P1 meter python plugin for Domoticz
Author: szelessavmuhely.hu,
Version: 1.3.0 (2026-12-15)

<plugin key="ADA_P1_METER" name="ADA P1 meter - ADA P1 Bridge" author="szelessavmuhely.hu" version="1.3.0">
    <description><h2>ADA P1 meter - ADA P1 Bridge</h2><br/></description>
    <params>
        <param field="Address" label="Domoticz IP Address" width="200px" required="true" default="127.0.0.1"/>
        <param field="Port" label="Port" width="40px" required="true" default="8080"/>
        <param field="Username" label="Username" width="200px" required="false" default=""/>
        <param field="Password" label="Password" width="200px" required="false" default=""/>
        <param field="Mode1" label="Local IP Address" width="200px" required="true" default="" />
        <param field="Mode2" label="Local Port" width="200px" required="true" default="8989" />
		<param field="Mode3" label="Data interval - Frissités" width="200px">
			<options>
				<option label="10 seconds" value="10"/>
				<option label="20 seconds" value="20"/>
				<option label="30 seconds" value="30"/>
				<option label="1 minute" value="60" default="true"/>
				<option label="2 minutes" value="120"/>
				<option label="3 minutes" value="180"/>
				<option label="4 minutes" value="240"/>
				<option label="5 minutes" value="300"/>
			</options>
		</param>
		<param field="Mode4" label="Debug" width="75px">
			<options>
				<option label="True" value="Debug"/>
				<option label="False" value="Normal"  default="true" />
			</options>
		</param>
	</params>
</plugin>
"""
import Domoticz
import json
from urllib import parse, request
from datetime import datetime, timedelta
import time
import math
import base64
import itertools
import re
import os
import heapq

class deviceparam:

	def __init__(self, unit, nvalue, svalue):
		self.unit = unit
		self.nvalue = nvalue
		self.svalue = svalue

class switchparam:

	def __init__(self, idx, command):
		self.idx = idx
		self.command = command

class TranslationLoader:

	def __init__(self, language="en"):
		self.translations = self.load_translations(language)
		if not self.translations:
			Domoticz.Debug("An error occurred while loading the translations! | Hiba történt a fordítások betöltésekor!")
			self.translations = self.load_translations("en") 

	def load_translations(self, language):
		file_path = os.path.join(Parameters["HomeFolder"], f'ada_translate_{language}.json')
		try:
			with open(file_path, 'r', encoding='utf-8') as file:
				return json.load(file)
		except (FileNotFoundError, json.JSONDecodeError) as e:
			Domoticz.Debug(f"Error loading the file '{file_path}' | Hiba a(z) '{file_path}' fájl betöltésekor: {e}")
			return {} 

	def t(self, text):
		return self.translations.get(text, text)  # If there is no translation, it returns with the original text

class BasePlugin:

	def __init__(self):

		self.debug = True
		self.encoded_json = None
		return


	def onStart(self):

		self.location = Settings["Location"].split(";")
		
		self.tl = TranslationLoader(Parameters["Language"])

		self.dataIntervalCount = 0

		# Initialize energy balance calculation | Energiamérleg-számítás inicializálása
		self.energyBalance = {}
		self.energyBalanceSettings = None
		self.energyBalanceRetryAt = 0
		self.energyBalanceReady = False
		self.energyForecast = {}
		
		if Parameters["Mode4"] == "Debug":
			Domoticz.Debugging(1)
			DumpConfigToLog()
		
		# Accept data intervals between 10 seconds and 5 minutes | 10 másodperc és 5 perc közötti frissítési időköz elfogadása
		if 10 <= int(Parameters["Mode3"]) <= 300:
			self.dataInterval = int(Parameters["Mode3"])
		else:
			# Otherwise, use 60 seconds | Egyébként 60 másodperc használata
			self.dataInterval = 60

		devicecreated = []
		if 1 not in Devices:
			Domoticz.Device(Name=self.tl.t("Total imported energy"), Unit=1, Type=113, Subtype=0, Used=1).Create()
			devicecreated.append(deviceparam(1, 0, "0"))
		if 2 not in Devices:
			Domoticz.Device(Name=self.tl.t("Total exported energy"), Unit=2, Type=113, Subtype=0, Used=1).Create()
			devicecreated.append(deviceparam(2, 0, "0"))
		if 3 not in Devices:
			Domoticz.Device(Name=self.tl.t("Total active energy"), Unit=3, Type=113, Subtype=0, Used=1).Create()
			devicecreated.append(deviceparam(3, 0, "0"))
		if 4 not in Devices:
			Domoticz.Device(Name=self.tl.t("Imported energy tariff 1"), Unit=4, Type=113, Subtype=0, Used=1).Create()
			devicecreated.append(deviceparam(4, 0, "0"))
		if 5 not in Devices:
			Domoticz.Device(Name=self.tl.t("Imported energy tariff 2"), Unit=5, Type=113, Subtype=0, Used=1).Create()
			devicecreated.append(deviceparam(5, 0, "0"))
		if 6 not in Devices:
			Domoticz.Device(Name=self.tl.t("Imported energy tariff 3"), Unit=6, Type=113, Subtype=0, Used=1).Create()
			devicecreated.append(deviceparam(6, 0, "0"))
		if 7 not in Devices:
			Domoticz.Device(Name=self.tl.t("Imported energy tariff 4"), Unit=7, Type=113, Subtype=0, Used=1).Create()
			devicecreated.append(deviceparam(7, 0, "0"))
		if 8 not in Devices:
			Domoticz.Device(Name=self.tl.t("Exported energy tariff 1"), Unit=8, Type=113, Subtype=0, Used=1).Create()
			devicecreated.append(deviceparam(8, 0, "0"))
		if 9 not in Devices:
			Domoticz.Device(Name=self.tl.t("Exported energy tariff 2"), Unit=9, Type=113, Subtype=0, Used=1).Create()
			devicecreated.append(deviceparam(9, 0, "0"))
		if 10 not in Devices:
			Domoticz.Device(Name=self.tl.t("Exported energy tariff 3"), Unit=10, Type=113, Subtype=0, Used=1).Create()
			devicecreated.append(deviceparam(10, 0, "0"))
		if 11 not in Devices:
			Domoticz.Device(Name=self.tl.t("Exported energy tariff 4"), Unit=11, Type=113, Subtype=0, Used=1).Create()
			devicecreated.append(deviceparam(11, 0, "0"))
		if 12 not in Devices:
			Domoticz.Device(Name=self.tl.t("Reactive imported energy"), Unit=12, Type=243, Subtype=31, Options={"Custom": "1;kVArh"}, Used=1).Create()
			devicecreated.append(deviceparam(12, 0, "0"))
		if 13 not in Devices:
			Domoticz.Device(Name=self.tl.t("Reactive exported energy"), Unit=13, Type=243, Subtype=31, Options={"Custom": "1;kVArh"}, Used=1).Create()
			devicecreated.append(deviceparam(13, 0, "0"))
		if 14 not in Devices:
			Domoticz.Device(Name=self.tl.t("Reactive energy QI"), Unit=14, Type=243, Subtype=31, Options={"Custom": "1;kVArh"}, Used=1).Create()
			devicecreated.append(deviceparam(14, 0, "0"))
		if 15 not in Devices:
			Domoticz.Device(Name=self.tl.t("Reactive energy QII"), Unit=15, Type=243, Subtype=31, Options={"Custom": "1;kVArh"}, Used=1).Create()
			devicecreated.append(deviceparam(15, 0, "0"))
		if 16 not in Devices:
			Domoticz.Device(Name=self.tl.t("Reactive energy QIII"), Unit=16, Type=243, Subtype=31, Options={"Custom": "1;kVArh"}, Used=1).Create()
			devicecreated.append(deviceparam(16, 0, "0"))
		if 17 not in Devices:
			Domoticz.Device(Name=self.tl.t("Reactive energy QIV"), Unit=17, Type=243, Subtype=31, Options={"Custom": "1;kVArh"}, Used=1).Create()
			devicecreated.append(deviceparam(17, 0, "0"))
		if 18 not in Devices:
			Domoticz.Device(Name=self.tl.t("Instantaneous imported power"), Unit=18, Type=243, Subtype=31, Options={"Custom": "1;kW"}, Used=1).Create()
			devicecreated.append(deviceparam(18, 0, "0"))
		if 19 not in Devices:
			Domoticz.Device(Name=self.tl.t("Instantaneous exported power"), Unit=19, Type=243, Subtype=31, Options={"Custom": "1;kW"}, Used=1).Create()
			devicecreated.append(deviceparam(19, 0, "0"))
		if 20 not in Devices:
			Domoticz.Device(Name=self.tl.t("Imported power L1"), Unit=20, Type=243, Subtype=31, Options={"Custom": "1;kW"}, Used=1).Create()
			devicecreated.append(deviceparam(20, 0, "0"))
		if 21 not in Devices:
			Domoticz.Device(Name=self.tl.t("Imported power L2"), Unit=21, Type=243, Subtype=31, Options={"Custom": "1;kW"}, Used=1).Create()
			devicecreated.append(deviceparam(21, 0, "0"))
		if 22 not in Devices:
			Domoticz.Device(Name=self.tl.t("Imported power L3"), Unit=22, Type=243, Subtype=31, Options={"Custom": "1;kW"}, Used=1).Create()
			devicecreated.append(deviceparam(22, 0, "0"))
		if 23 not in Devices:
			Domoticz.Device(Name=self.tl.t("Exported power L1"), Unit=23, Type=243, Subtype=31, Options={"Custom": "1;kW"}, Used=1).Create()
			devicecreated.append(deviceparam(23, 0, "0"))
		if 24 not in Devices:
			Domoticz.Device(Name=self.tl.t("Exported power L2"), Unit=24, Type=243, Subtype=31, Options={"Custom": "1;kW"}, Used=1).Create()
			devicecreated.append(deviceparam(24, 0, "0"))
		if 25 not in Devices:
			Domoticz.Device(Name=self.tl.t("Exported power L3"), Unit=25, Type=243, Subtype=31, Options={"Custom": "1;kW"}, Used=1).Create()
			devicecreated.append(deviceparam(25, 0, "0"))

		# Instantaneous reactive power by quadrant (kVAr) | Pillanatnyi meddő teljesítmény negyedek szerint (kVAr)
		if 26 not in Devices:
			Domoticz.Device(Name=self.tl.t("Reactive power QI"), Unit=26, Type=243, Subtype=31, Options={"Custom": "1;kVAr"}, Used=1).Create()
			devicecreated.append(deviceparam(26, 0, "0"))
		if 27 not in Devices:
			Domoticz.Device(Name=self.tl.t("Reactive power QII"), Unit=27, Type=243, Subtype=31, Options={"Custom": "1;kVAr"}, Used=1).Create()
			devicecreated.append(deviceparam(27, 0, "0"))
		if 28 not in Devices:
			Domoticz.Device(Name=self.tl.t("Reactive power QIII"), Unit=28, Type=243, Subtype=31, Options={"Custom": "1;kVAr"}, Used=1).Create()
			devicecreated.append(deviceparam(28, 0, "0"))
		if 29 not in Devices:
			Domoticz.Device(Name=self.tl.t("Reactive power QIV"), Unit=29, Type=243, Subtype=31, Options={"Custom": "1;kVAr"}, Used=1).Create()
			devicecreated.append(deviceparam(29, 0, "0"))

		# Phase voltage (V) | Fázisfeszültség (V)
		if 30 not in Devices:
			Domoticz.Device(Name=self.tl.t("Voltage L1"), Unit=30, Type=243, Subtype=8, Used=1).Create()
			devicecreated.append(deviceparam(30, 0, "0"))
		if 31 not in Devices:
			Domoticz.Device(Name=self.tl.t("Voltage L2"), Unit=31, Type=243, Subtype=8, Used=1).Create()
			devicecreated.append(deviceparam(31, 0, "0"))
		if 32 not in Devices:
			Domoticz.Device(Name=self.tl.t("Voltage L3"), Unit=32, Type=243, Subtype=8, Used=1).Create()
			devicecreated.append(deviceparam(32, 0, "0"))

		# Phase current (A) | Fázisáramerősség (A)
		if 33 not in Devices:
			Domoticz.Device(Name=self.tl.t("Current L1"), Unit=33, Type=243, Subtype=23, Used=1).Create()
			devicecreated.append(deviceparam(33, 0, "0"))
		if 34 not in Devices:
			Domoticz.Device(Name=self.tl.t("Current L2"), Unit=34, Type=243, Subtype=23, Used=1).Create()
			devicecreated.append(deviceparam(34, 0, "0"))
		if 35 not in Devices:
			Domoticz.Device(Name=self.tl.t("Current L3"), Unit=35, Type=243, Subtype=23, Used=1).Create()
			devicecreated.append(deviceparam(35, 0, "0"))

		# Reactive phase current (A) | Meddő fázisáramerősség (A)
		if 36 not in Devices:
			Domoticz.Device(Name=self.tl.t("Current Bl1"), Unit=36, Type=243, Subtype=23, Used=1).Create()
			devicecreated.append(deviceparam(36, 0, "0"))
		if 37 not in Devices:
			Domoticz.Device(Name=self.tl.t("Current Bl2"), Unit=37, Type=243, Subtype=23, Used=1).Create()
			devicecreated.append(deviceparam(37, 0, "0"))
		if 38 not in Devices:
			Domoticz.Device(Name=self.tl.t("Current Bl3"), Unit=38, Type=243, Subtype=23, Used=1).Create()
			devicecreated.append(deviceparam(38, 0, "0"))
		if 39 not in Devices:
			Domoticz.Device(Name=self.tl.t("Network frequency"), Unit=39, Type=243, Subtype=31, Options={"Custom": "1;Hz"}, Used=1).Create()
			devicecreated.append(deviceparam(39, 0, "0"))
		if 40 not in Devices:
			Domoticz.Device(Name=self.tl.t("Power factor"), Unit=40, Type=243, Subtype=31, Options={"Custom": "1;cos φ"}, Used=1).Create()
			devicecreated.append(deviceparam(40, 0, "0"))
		if 41 not in Devices:
			Domoticz.Device(Name=self.tl.t("Power factor L1"), Unit=41, Type=243, Subtype=31, Options={"Custom": "1;cos φ"}, Used=1).Create()
			devicecreated.append(deviceparam(41, 0, "0"))
		if 42 not in Devices:
			Domoticz.Device(Name=self.tl.t("Power factor L2"), Unit=42, Type=243, Subtype=31, Options={"Custom": "1;cos φ"}, Used=1).Create()
			devicecreated.append(deviceparam(42, 0, "0"))
		if 43 not in Devices:
			Domoticz.Device(Name=self.tl.t("Power factor L3"), Unit=43, Type=243, Subtype=31, Options={"Custom": "1;cos φ"}, Used=1).Create()
			devicecreated.append(deviceparam(43, 0, "0"))
		if 44 not in Devices:
			Domoticz.Device(Name=self.tl.t("Meter serial number"), Unit=44, Type=243, Subtype=19, Used=1).Create()
			devicecreated.append(deviceparam(44, 0, "0"))
		if 45 not in Devices:
			Domoticz.Device(Name=self.tl.t("Circuit breaker status"), Unit=45, Type=244, Subtype=73, Switchtype=0, Image=9, Used=1).Create()
			devicecreated.append(deviceparam(45, 0, "0"))
		if 46 not in Devices:
			Domoticz.Device(Name=self.tl.t("Active tariff"), Unit=46, Type=243, Subtype=19, Used=1).Create()
			devicecreated.append(deviceparam(46, 0, "-"))
			self.addfavorite(Devices[46].ID)
		# Electricity consumption and settlement settings | Villamosenergia-fogyasztás és elszámolási beállítások
		if 47 not in Devices:
			Domoticz.Device(Name=self.tl.t("Current - daily consumption"), Unit=47, Type=250, Subtype=1, Used=1).Create()
			devicecreated.append(deviceparam(47, 0, "0;0;0;0;0;0"))
			self.addfavorite(Devices[47].ID)
		if 48 not in Devices:
			Domoticz.Device(Name=self.tl.t("Electricity settlement month"), Unit=48, Type=242, Subtype=1, Image=21, Options={"ValueStep": "1", "ValueMin": "1", "ValueMax": "12", "ValueUnit": self.tl.t("month")}, Used=1).Create()
			devicecreated.append(deviceparam(48, 0, "7"))
		if 49 not in Devices:
			Domoticz.Device(Name=self.tl.t("Electricity settlement day"), Unit=49, Type=242, Subtype=1, Image=21, Options={"ValueStep": "1", "ValueMin": "1", "ValueMax": "31", "ValueUnit": self.tl.t("day")}, Used=1).Create()
			devicecreated.append(deviceparam(49, 0, "15"))
		# Electricity energy balance | Villamosenergia-mérleg
		if 50 not in Devices:
			Domoticz.Device(Name=self.tl.t("Electricity monthly balance"), Unit=50, Type=243, Subtype=31, Options={"Custom": "1;kWh"}, Used=1).Create()
			devicecreated.append(deviceparam(50, 0, "0"))
			self.addfavorite(Devices[50].ID)
		if 51 not in Devices:
			Domoticz.Device(Name=self.tl.t("Electricity annual balance"), Unit=51, Type=243, Subtype=31, Options={"Custom": "1;kWh"}, Used=1).Create()
			devicecreated.append(deviceparam(51, 0, "0"))
			self.addfavorite(Devices[51].ID)
		# Estimated annual electricity balance | Becsült éves villamosenergia-egyenleg
		if 52 not in Devices:
			Domoticz.Device(Name=self.tl.t("Estimated annual electricity balance"), Unit=52, Type=243, Subtype=31, Options={"Custom": "1;kWh"}, Used=1).Create()
			devicecreated.append(deviceparam(52, 0, "0"))
			self.addfavorite(Devices[52].ID)
		for device in devicecreated:
			Devices[device.unit].Update(nValue=device.nvalue, sValue=device.svalue)

		self.energyBalanceReady = True

	def onStop(self):
		Domoticz.Debugging(0)

	def onCommand(self, Unit, Command, Level, Color):
		if Unit not in (48, 49):
			return
		try:
			value = int(float(Level))
			if not 1 <= value <= (12 if Unit == 48 else 31):
				return
		except (ValueError, TypeError, OverflowError):
			return
		Devices[Unit].Update(nValue=0, sValue=str(value))

	def onHeartbeat(self):

		self.dataIntervalCount += 10

		#------- Collect data | Adatok lekérése -------
		if ( self.dataIntervalCount >= self.dataInterval ):
			self.dataIntervalCount = 0
			self.readMeter()
		
		return

	def WriteLog(self, message, level="Normal"):

		if (self.loglevel == "Verbose" and level == "Verbose") or level == "Status":
			if self.statussupported:
				Domoticz.Status(message)
			else:
				Domoticz.Log(message)
		elif level == "Normal":
			Domoticz.Log(message)

	def addfavorite(self, deviceidx):

		idx = deviceidx
		DomoticzAPI("idx={}&isfavorite=1&param=makefavorite&type=command".format(idx))

	def removefavorite(self, deviceidx):

		idx = deviceidx
		DomoticzAPI("idx={}&isfavorite=0&param=makefavorite&type=command".format(idx))

	def readMeter(self):
		data = P1API()
		if not data:
			return
		self.onMessage(data, "200", "")
		self.refreshEnergyBalance(data)
		return False

	def onMessage(self, data, status, extra):
		import_kwh = self._f(data, 'active_import_energy_total')
		export_kwh = self._f(data, 'active_export_energy_total')
		Devices[1].Update(0, f"{import_kwh:.3f}")
		Devices[2].Update(0, f"{export_kwh:.3f}")
		Devices[3].Update(0, f"{import_kwh - export_kwh:.3f}")
		Devices[4].Update(0, f"{self._f(data,'active_import_energy_tariff_1')}")
		Devices[5].Update(0, f"{self._f(data,'active_import_energy_tariff_2')}")
		Devices[6].Update(0, f"{self._f(data,'active_import_energy_tariff_3')}")
		Devices[7].Update(0, f"{self._f(data,'active_import_energy_tariff_4')}")
		Devices[8].Update(0, f"{self._f(data,'active_export_energy_tariff_1')}")
		Devices[9].Update(0, f"{self._f(data,'active_export_energy_tariff_2')}")
		Devices[10].Update(0, f"{self._f(data,'active_export_energy_tariff_3')}")
		Devices[11].Update(0, f"{self._f(data,'active_export_energy_tariff_4')}")
		# --- Reactive energy (kVArh) | Meddő energiák (kVArh) ---
		Devices[12].Update(0, f"{self._f(data,'reactive_import_energy')}")
		Devices[13].Update(0, f"{self._f(data,'reactive_export_energy')}")
		Devices[14].Update(0, f"{self._f(data,'reactive_energy_qi')}")
		Devices[15].Update(0, f"{self._f(data,'reactive_energy_qii')}")
		Devices[16].Update(0, f"{self._f(data,'reactive_energy_qiii')}")
		Devices[17].Update(0, f"{self._f(data,'reactive_energy_qiv')}")

		# --- Instantaneous active power (kW) | Pillanatnyi hatásos teljesítmények (kW) ---
		Devices[18].Update(0, f"{self._f(data,'instantaneous_power_import')}")
		Devices[19].Update(0, f"{self._f(data,'instantaneous_power_export')}")

		Devices[20].Update(0, f"{self._f(data,'instantaneous_power_import_l1')}")
		Devices[21].Update(0, f"{self._f(data,'instantaneous_power_import_l2')}")
		Devices[22].Update(0, f"{self._f(data,'instantaneous_power_import_l3')}")

		Devices[23].Update(0, f"{self._f(data,'instantaneous_power_export_l1')}")
		Devices[24].Update(0, f"{self._f(data,'instantaneous_power_export_l2')}")
		Devices[25].Update(0, f"{self._f(data,'instantaneous_power_export_l3')}")

		# --- Instantaneous reactive power | Pillanatnyi meddő teljesítmény ---
		Devices[26].Update(0, f"{self._f(data,'instantaneous_reactive_power_qi')}")
		Devices[27].Update(0, f"{self._f(data,'instantaneous_reactive_power_qii')}")
		Devices[28].Update(0, f"{self._f(data,'instantaneous_reactive_power_qiii')}")
		Devices[29].Update(0, f"{self._f(data,'instantaneous_reactive_power_qiv')}")

		# --- Voltages | Feszültségek ---
		Devices[30].Update(0, f"{self._f(data,'voltage_phase_l1')}")
		Devices[31].Update(0, f"{self._f(data,'voltage_phase_l2')}")
		Devices[32].Update(0, f"{self._f(data,'voltage_phase_l3')}")

		# --- Currents | Áramok ---
		Devices[33].Update(0, f"{self._f(data,'current_phase_l1')}")
		Devices[34].Update(0, f"{self._f(data,'current_phase_l2')}")
		Devices[35].Update(0, f"{self._f(data,'current_phase_l3')}")

		Devices[36].Update(0, f"{self._f(data,'current_phase_Bl1')}")
		Devices[37].Update(0, f"{self._f(data,'current_phase_Bl2')}")
		Devices[38].Update(0, f"{self._f(data,'current_phase_Bl3')}")

		# --- Frequency | Frekvencia ---
		Devices[39].Update(0, f"{self._f(data,'frequency')}")

		# --- Power factors | Teljesítménytényezők ---
		Devices[40].Update(0, f"{self._f(data,'power_factor')}")
		Devices[41].Update(0, f"{self._f(data,'power_factor_l1')}")
		Devices[42].Update(0, f"{self._f(data,'power_factor_l2')}")
		Devices[43].Update(0, f"{self._f(data,'power_factor_l3')}")

		# --- Meter serial number | Mérő sorozatszáma ---
		Devices[44].Update(0, self._s(data,'meter_serial_number'))

		# --- Circuit breaker | Kismegszakító ---
		cb = self._s(data,'circuit_breaker_status')
		if cb == "ON":
			Devices[45].Update(1, "On")
		else:
			Devices[45].Update(0, "Off")

		# --- Active tariff (selector) | Aktív tarifa (választó) ---
		tariff = data.get("current_tariff", "----")

		tariff_text = {
			"0001": "0001",
			"0002": "0002",
			"0003": "0003",
			"0004": "0004"
		}.get(tariff, tariff)

		Devices[46].Update(0, tariff_text)

		import_t1_f = int((self._f(data, "active_import_energy_tariff_1") or 0.0) * 1000)
		import_t2_f = int((self._f(data, "active_import_energy_tariff_2") or 0.0) * 1000)
		export_t1_f = int((self._f(data, "active_export_energy_tariff_1") or 0.0) * 1000)
		export_t2_f = int((self._f(data, "active_export_energy_tariff_2") or 0.0) * 1000)
		import_w_i = int(round(self._f(data, "instantaneous_power_import") * 1000))
		export_w_i = int(round(self._f(data, "instantaneous_power_export") * 1000))
		sValue = f"{import_t1_f};{import_t2_f};{export_t1_f};{export_t2_f};{import_w_i};{export_w_i}"
		Devices[47].Update(0, sValue)
		if Parameters["Mode4"] == "Debug":
			Domoticz.Debug(f"[P1 DEBUG] imp={import_t1_f}+{import_t2_f}, exp={export_t1_f}+{export_t2_f}, Wimp={import_w_i}, Wexp={export_w_i}")

	def _f(self, data, key, default=0.0):
		try:
			val = data.get(key, default)
			if val in ("", None):
				return default
			return float(val)
		except Exception:
			return default

	def _s(self, data, key, default=""):
		val = data.get(key, default)
		if val in (None, ""):
			return default
		return str(val)

	def numStr(self, s, decimals=0):
		try:
			return f"{float(s):.{decimals}f}"
		except:
			return "0"

	def getSettlementStart(self, date, month, day):

		# Normalize settlement settings | Elszámolási beállítások normalizálása
		month = max(1, min(12, int(float(month))))
		day = max(1, min(31, int(float(day))))

		def settlementDate(year):

			# Determine the last day of the selected month | A kiválasztott hónap utolsó napjának meghatározása
			if month == 12:
				next_month = datetime(year + 1, 1, 1)
			else:
				next_month = datetime(year, month + 1, 1)

			last_day = (next_month - timedelta(days=1)).day

			return datetime(year, month, min(day, last_day)).date()

		# Determine the current settlement period | Aktuális elszámolási időszak meghatározása
		start = settlementDate(date.year)

		if date < start:
			start = settlementDate(date.year - 1)

		return start

	def loadEnergyBalance(self):
		today = datetime.now().date()
		monthly_start = today.replace(day=1)
		annual_start = self.getSettlementStart(today, Devices[48].sValue, Devices[49].sValue)
		monthly_total = [0] * 4
		annual_total = [0] * 4
		today_base = None
		source_idx = Devices[47].ID
		seen = set()
		for year in range(min(monthly_start, annual_start).year, today.year + 1):
			data = DomoticzAPI(f"type=command&param=graph&sensor=counter&idx={source_idx}&range=year&actyear={year}")
			if not data:
				Domoticz.Error("Unable to load energy balance | Energiamérleg betöltése sikertelen")
				return False
			for row in data.get("result", []):
				try:
					date = datetime.strptime(row["d"], "%Y-%m-%d").date()
					if date.year != year or not min(monthly_start, annual_start) <= date <= today:
						continue
					if date in seen:
						raise ValueError("Duplicate date")
					seen.add(date)
					base = [int(round(float(row[key]) * 1000)) for key in ("c1", "c3", "c2", "c4")]
					if min(base) < 0:
						raise ValueError("Negative meter reading")
					if date == today:
						today_base = base
						continue
					values = [int(round(float(row[key]) * 1000)) for key in ("v1", "v2", "r1", "r2")]
					if min(values) < 0:
						raise ValueError("Negative consumption")
					if date >= monthly_start:
						monthly_total = [a + b for a, b in zip(monthly_total, values)]
					if date >= annual_start:
						annual_total = [a + b for a, b in zip(annual_total, values)]
				except (KeyError, ValueError, TypeError, OverflowError) as e:
					Domoticz.Error(f"Invalid energy balance record | Érvénytelen energiamérleg-bejegyzés: {e}")
					return False
		if today_base is None:
			Domoticz.Debug("Daily baseline unavailable | Napi kezdőérték nem elérhető")
			return False
		self.energyBalance[47] = {"date": today, "monthly_total": monthly_total, "annual_total": annual_total, "today_base": today_base, "annual_start": annual_start}
		return True

	def getHistoricalDailyBalance(self, date, history):
		# Same calendar day in the previous three years | Azonos naptári nap az előző három évben
		values = []
		for offset in (1, 2, 3):
			year = date.year - offset
			try:
				historical_date = date.replace(year=year)
				if historical_date in history:
					values.append(history[historical_date])
			except ValueError:
				# February 29 interpolation | Február 29. interpolációja
				before = date.replace(year=year, day=28)
				after = before + timedelta(days=1)
				if before in history and after in history:
					values.append((history[before] + history[after]) / 2.0)
		weights = {1: (1.0,), 2: (0.7, 0.3), 3: (0.5, 0.3, 0.2)}
		if not values:
			return None, 0
		return sum(value * weight for value, weight in zip(values, weights[len(values)])), len(values)

	def prepareEnergyForecast(self, today, annual_start):
		settings = tuple(int(float(Devices[unit].sValue)) for unit in (48, 49))
		key = (today, annual_start, settings, Devices[47].ID)
		if self.energyForecast.get("key") == key:
			return

		# Next settlement date, including short months | Következő fordulónap, rövid hónapokkal is
		annual_end = self.getSettlementStart(datetime(annual_start.year + 1, 12, 31).date(), *settings)
		history = {}
		failed_years = []
		for year in range(today.year - 3, today.year + 1):
			data = DomoticzAPI(f"type=command&param=graph&sensor=counter&idx={Devices[47].ID}&range=year&actyear={year}")
			if not isinstance(data, dict):
				failed_years.append(year)
				continue
			seen = set()
			for row in data.get("result", []) or []:
				try:
					date = datetime.strptime(row["d"], "%Y-%m-%d").date()
					if date.year != year or date >= today:
						continue
					if date in seen:
						history.pop(date, None)
						continue
					seen.add(date)
					values = [float(row[name]) for name in ("v1", "v2", "r1", "r2")]
					counters = [float(row[name]) for name in ("c1", "c2", "c3", "c4")]
					if any(not math.isfinite(value) or value < 0 for value in values + counters):
						continue
					history[date] = (sum(values[2:]) - sum(values[:2]))
				except (KeyError, ValueError, TypeError, OverflowError):
					continue

		# Weighted forecast for each remaining full day | Hátralévő teljes napok súlyozott becslése
		historical_balance = 0.0
		year_counts = {0: 0, 1: 0, 2: 0, 3: 0}
		date = today + timedelta(days=1)
		while date < annual_end:
			value, count = self.getHistoricalDailyBalance(date, history)
			year_counts[count] += 1
			if value is not None:
				historical_balance += value
			date += timedelta(days=1)
		current_values = [value for date, value in history.items() if annual_start <= date < today]
		today_estimate, today_years = self.getHistoricalDailyBalance(today, history)
		self.energyForecast = {
			"key": key, "annual_end": annual_end,
			"historical_balance": historical_balance,
			"missing_days": year_counts[0],
			"current_total": sum(current_values),
			"current_days": len(current_values),
			"today_estimate": today_estimate
		}
		Domoticz.Debug(f"Forecast period: {today} - {annual_end} | Előrejelzési időszak: {today} - {annual_end}")
		Domoticz.Debug(f"Historical records: {len(history)}, failed years: {failed_years} | Történeti rekordok: {len(history)}, sikertelen évek: {failed_years}")
		Domoticz.Debug(f"Forecast days (50/30/20%): {year_counts[3]}, (70/30%): {year_counts[2]}, (100%): {year_counts[1]}, fallback: {year_counts[0]} | Becsült napok (50/30/20%): {year_counts[3]}, (70/30%): {year_counts[2]}, (100%): {year_counts[1]}, átlagalapú: {year_counts[0]}")
		Domoticz.Debug(f"Historical remaining balance: {historical_balance:.3f} kWh, today historical years: {today_years} | Hátralévő történeti egyenleg: {historical_balance:.3f} kWh, tárgynap történeti évei: {today_years}")

	def updateEnergyForecast(self, annual_balance, daily, annual_start):
		now = datetime.now()
		self.prepareEnergyForecast(now.date(), annual_start)
		cache = self.energyForecast
		# Use actual local day length, including DST | A helyi nap tényleges hossza, óraátállítással
		day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
		day_end = day_start + timedelta(days=1)
		elapsed = (now.timestamp() - day_start.timestamp()) / (day_end.timestamp() - day_start.timestamp())
		remaining = 1.0 - elapsed
		daily_balance = (sum(daily[2:]) - sum(daily[:2])) / 1000.0
		measured_days = cache["current_days"] + elapsed
		measured_balance = cache["current_total"] + daily_balance
		# Missing calendar days use the actual measured-day average | Hiányzó napok becslése a mért napok átlagából
		daily_average = measured_balance / measured_days if measured_days > 0 else 0.0
		today_estimate = cache["today_estimate"]
		if today_estimate is None:
			today_estimate = daily_average
		estimated_balance = annual_balance + cache["historical_balance"] + cache["missing_days"] * daily_average + today_estimate * remaining
		if not math.isfinite(estimated_balance):
			raise ValueError("Invalid forecast value")
		Devices[52].Update(0, f"{estimated_balance:.3f}")
		Domoticz.Debug(f"Estimated annual electricity balance: {estimated_balance:.3f} kWh, fallback daily average: {daily_average:.3f} kWh | Becsült éves villamosenergia-egyenleg: {estimated_balance:.3f} kWh, átlagalapú napi becslés: {daily_average:.3f} kWh")

	def readBalanceCounters(self, data):
		result = DomoticzAPI(f"type=command&param=getdevices&rid={Devices[47].ID}")
		try:
			info = result["result"][0]
			if str(info.get("LastUpdate", ""))[:10] != datetime.now().date().isoformat():
				return {}
			parts = str(info["Data"]).split(";")
			if len(parts) != 6:
				raise ValueError("Invalid P1 data")
			values = [int(value) for value in parts[:4]]
			if min(values) < 0:
				raise ValueError("Negative meter reading")
			return {47: values}
		except (KeyError, IndexError, TypeError, ValueError, OverflowError) as e:
			Domoticz.Debug(f"Current meter unavailable | Aktuális mérőállás nem elérhető: {e}")
			return {}

	def updateEnergyBalance(self, counters):

		today = datetime.now().date()

		# Check calculation cache availability | Számítási gyorsítótár ellenőrzése
		if not getattr(self, "energyBalance", None):
			return False

		updated = False

		# Electricity energy calculation | Villamosenergia-számítás
		if 47 in counters and 47 in self.energyBalance:

			cache = self.energyBalance[47]

			if cache["date"] == today:

				current = counters[47]

				# Calculate today's consumption | Mai fogyasztás kiszámítása
				daily = [
					a - b for a, b in zip(current, cache["today_base"])
				]

				# Allow a one-Wh counter discrepancy | Egy Wh mérőállás-eltérés megengedése
				if min(daily) >= -1:

					daily = [max(0, value) for value in daily]

					# Calculate monthly and annual electricity totals | Havi és éves villamosenergia-összesítés
					monthly = [
						a + b for a, b in zip(cache["monthly_total"], daily)
					]

					annual = [
						a + b for a, b in zip(cache["annual_total"], daily)
					]

					# Calculate energy balance in kWh | Energiamérleg kiszámítása kWh-ban
					monthly_balance = (
						sum(monthly[2:]) - sum(monthly[:2])
					) / 1000.0

					annual_balance = (
						sum(annual[2:]) - sum(annual[:2])
					) / 1000.0

					# Update energy balance devices | Energiamérleg-eszközök frissítése
					Devices[50].Update(0, f"{monthly_balance:.3f}")
					Devices[51].Update(0, f"{annual_balance:.3f}")

					updated = True

					# Keep forecast failures independent of the existing balance | Az előrejelzés hibája ne érintse a meglévő egyenleget
					if 52 in Devices:
						try:
							self.updateEnergyForecast(annual_balance, daily, cache["annual_start"])
						except Exception as e:
							Domoticz.Error(f"Energy forecast error | Energiamérleg-előrejelzési hiba: {e}")

				else:

					Domoticz.Error("Invalid electricity counter difference | Érvénytelen villamosenergia-mérőállás-különbség")

		return updated

	def refreshEnergyBalance(self, data):

		if not self.energyBalanceReady:
			return

		now = datetime.now()
		today = now.date()
		timestamp = time.monotonic()

		# Allow the daily database aggregation to finish | A napi adatbázis-összesítés befejezésének megvárása
		if now.hour == 0 and now.minute < 15:
			return

		# Read current settlement settings | Aktuális elszámolási beállítások lekérése
		settings = tuple(
			int(float(Devices[unit].sValue))
			for unit in (48, 49)
		)

		# Invalidate the cache when settlement settings change | Gyorsítótár érvénytelenítése az elszámolási beállítások változásakor
		if self.energyBalanceSettings != settings:
			self.energyBalanceSettings = settings
			self.energyBalance = {}
			self.energyBalanceRetryAt = 0

		# Refresh the calculation cache on a new day | Számítási gyorsítótár frissítése új nap kezdetén
		if any(cache["date"] != today for cache in self.energyBalance.values()):
			self.energyBalance = {}
			self.energyBalanceRetryAt = 0

		# Check required calculation baselines | Szükséges számítási alapok ellenőrzése
		counters = self.readBalanceCounters(data)
		required_sources = list(counters)

		reload_required = any(
			unit not in self.energyBalance
			or self.energyBalance[unit]["date"] != today
			for unit in required_sources
		)

		# Load calculation baselines when required | Számítási alapok betöltése szükség esetén
		if reload_required:

			if timestamp >= self.energyBalanceRetryAt:

				self.loadEnergyBalance()
				self.energyBalanceRetryAt = time.monotonic() + 300

		# Update current energy balance devices | Aktuális energiamérleg-eszközök frissítése
		self.updateEnergyBalance(counters)

global _plugin
_plugin = BasePlugin()


def onStart():
	global _plugin
	_plugin.onStart()


def onStop():
	global _plugin
	_plugin.onStop()


def onCommand(Unit, Command, Level, Color):
	global _plugin
	_plugin.onCommand(Unit, Command, Level, Color)


def onHeartbeat():
	global _plugin
	_plugin.onHeartbeat()

# Plugin utility functions

def P1API():
	resultJson = None
	url = "http://{}:{}/json".format(Parameters["Mode1"], Parameters["Mode2"])
	Domoticz.Debug("Calling ADA P1 API: {}".format(url))
	try:
		with request.urlopen(request.Request(url), timeout=5) as response:
			if response.status == 200:
				resultJson = json.loads(response.read().decode('utf-8'))
			else:
				Domoticz.Error("ADA P1 API: http error = {}".format(response.status))
	except Exception as e:
		Domoticz.Error("ADA P1 API error: {}".format(e))
	return resultJson

def DomoticzAPI(APICall):

	resultJson = None
	url = "http://{}:{}/json.htm?{}".format(Parameters["Address"], Parameters["Port"], parse.quote(APICall, safe="&="))
	Domoticz.Debug("Calling Domoticz API | Domoticz API hívása: {}".format(url))
	try:
		req = request.Request(url)
		if Parameters["Username"] != "":
			Domoticz.Debug("Adding authentication for user | Hitelesítés hozzáadása a felhasználóhoz: {}".format(Parameters["Username"]))
			credentials = ('%s:%s' % (Parameters["Username"], Parameters["Password"]))
			encoded_credentials = base64.b64encode(credentials.encode('utf-8'))
			req.add_header('Authorization', 'Basic %s' % encoded_credentials.decode("ascii"))

		response = request.urlopen(req, timeout=5)
		if response.status == 200:
			resultJson = json.loads(response.read().decode('utf-8'))
			if resultJson["status"] != "OK":
				Domoticz.Error("Domoticz API returned an error | A Domoticz API hibát adott vissza, állapot = {}".format(resultJson["status"]))
				resultJson = None
		else:
			Domoticz.Error("Domoticz API HTTP error | Domoticz API HTTP-hiba = {}".format(response.status))
	except:
		Domoticz.Error("Error calling '{}' | Hiba a(z) '{}' hívásakor".format(url, url))
	return resultJson


# Generic helper functions | Általános segédfüggvények
def DumpConfigToLog():
	for x in Parameters:
		if Parameters[x] != "":
			# Hide password in debug log | Jelszó elrejtése a hibakeresési naplóban
			value = "********" if x == "Password" else str(Parameters[x])
			Domoticz.Debug("'" + x + "':'" + value + "'")

	Domoticz.Debug("Device count | Eszközök száma: " + str(len(Devices)))

	for x in Devices:
		Domoticz.Debug("Device | Eszköz: " + str(x) + " - " + str(Devices[x]))
		Domoticz.Debug("Device ID | Eszközazonosító: '" + str(Devices[x].ID) + "'")
		Domoticz.Debug("Device Name | Eszköznév: '" + Devices[x].Name + "'")
		Domoticz.Debug("Device nValue | Eszköz nValue: " + str(Devices[x].nValue))
		Domoticz.Debug("Device sValue | Eszköz sValue: '" + Devices[x].sValue + "'")
		Domoticz.Debug("Device LastLevel | Eszköz utolsó szintje: " + str(Devices[x].LastLevel))

	return
