# ADA P1 Meter for Domoticz

[đź‡­đź‡ş Magyar nyelvĹ± dokumentĂˇciĂł](#ada-p1-meter-for-domoticz-magyarul)

Python plugin for Domoticz to integrate the ADA P1 Meter smart
energy meter, providing detailed electricity monitoring,
imported and exported energy measurements, tariff information,
electrical parameters, monthly and annual energy balances, and
forecasting of the annual closing electricity balance.

https://greenhess.com/p1-meter

## Main features

- Total imported and exported energy
- Net active energy
- Imported and exported energy by tariff (T1â€“T4)
- Reactive energy and power measurements
- Instantaneous imported and exported power
- Per-phase voltage, current and power measurements
- Network frequency and power factor
- Meter serial number and active tariff
- P1 Smart Meter with historical consumption graphs
- Monthly electricity energy balance
- Annual electricity energy balance
- Estimated annual electricity balance at the next settlement date
- Configurable annual settlement date
- Automatic energy balance calculation using existing Domoticz history
- Multilingual support in 17 languages
- Local operation without cloud services

## Monthly and annual electricity energy balance

The plugin provides automatic monthly and annual electricity
energy balance calculations, particularly useful for households
with photovoltaic systems and annual net metering.

The energy balance is calculated as:

**Energy balance = Exported energy â’ Imported energy**

- Positive value: energy surplus
- Negative value: energy deficit
- Zero: balanced energy consumption and export

The monthly balance is calculated from the first day of the
current calendar month.

The annual balance is calculated from the configured annual
electricity settlement date to the current date.

### Energy balance devices

| Unit | Device | Description |
|---|---|---|
| 48 | Electricity settlement month | Annual settlement month (1â€“12) |
| 49 | Electricity settlement day | Annual settlement day (1â€“31) |
| 50 | Electricity monthly balance | Current monthly energy balance (kWh) |
| 51 | Electricity annual balance | Current annual energy balance (kWh) |
| 52 | Estimated annual electricity balance | Forecast closing balance at the next annual settlement date (kWh) |

The default annual settlement date is **July 15**.

The settlement date can be modified directly in Domoticz using
the corresponding devices.

The plugin automatically recalculates the energy balance when
the settlement date changes.

### Historical data and automatic updates

The energy balance calculation uses the existing historical
data of the P1 Smart Meter stored in Domoticz, combined with
the latest meter readings.

Historical data is cached to minimize database and API load.

The calculated energy balance is updated during each meter
reading cycle.

Existing devices and their measurement history are preserved
when upgrading from an earlier plugin version.

The accuracy of the calculated balance depends on the
availability and completeness of the historical meter data.

### Estimated annual electricity balance (since version 1.3.0)

In addition to the current annual balance, the plugin estimates
how much electricity surplus or deficit is expected at the next
annual settlement date.

**Estimated annual balance = Current annual balance + Estimated balance for the remaining settlement period**

To account for seasonal changes in photovoltaic production and
energy consumption, the forecast uses the actual daily electricity
import and export measurements from the same calendar days in up
to three previous years.

The weighting is determined individually for each day, with the
most recent available historical data receiving the highest weight.

| Available historical years for a day | Weighting |
|---|---|
| 3 | 50%, 30%, 20% |
| 2 | 70%, 30% |
| 1 | 100% |
| 0 | Average daily balance of the available measurements in the current settlement period |

Missing days do not invalidate an entire historical year. If no
historical measurements are available for a particular day, the
plugin uses the average based on the actual available measurement
period, including the elapsed part of the current day.

The forecast can therefore also be used on new installations,
without a mandatory minimum data collection period, as soon as the
current annual balance can be calculated successfully. Early
forecasts may fluctuate considerably when only limited data is
available.

The calculation handles year boundaries and leap years. For
February 29, historical values from non-leap years are interpolated
from February 28 and March 1 when both are available. Only the
remaining fraction of the current day is forecast, avoiding double
counting of energy already measured today.

Historical forecast data is cached daily and recalculated when the
settlement date changes. The forecast value is updated during each
successful energy balance calculation cycle.

The new device (Unit 52) is created automatically, initialized to
0 kWh and added to favorites. Existing devices, IDX identifiers,
settlement settings and measurement history are preserved.

The calculation runs locally without external APIs or cloud services.
The forecast is an estimate, not a guaranteed closing balance or a
financial settlement calculation. Its accuracy depends on historical
data coverage, weather and changes in energy consumption or production.

### Smart home and energy management integration

The monthly and annual energy balance devices can be used
in Domoticz automation, scripts and intelligent energy
management systems.

Possible applications include:

- Monitoring accumulated photovoltaic energy surplus
- Optimizing electricity consumption
- Controlling electric vehicle charging
- Managing electric domestic hot water production
- Optimizing hybrid heating systems
- Automatic switching between heat pump and gas boiler
  based on the available annual energy surplus

The annual energy balance can also be used with the
Szelessav DSVT intelligent heating and cooling controller:

https://github.com/szelessavalapitvany/Domoticz-DSVT

The estimated annual balance provides additional information for
forward-looking energy management, such as planning future heat
pump operation based on the expected closing balance. The forecast
should be evaluated before it is used directly for automatic control.

More information:

https://www.szelessavmuhely.hu/en/p1_energy_monitor

## Prerequisites

- Domoticz 2022.1 or newer
- Domoticz with Python plugin support enabled
- ADA P1 Meter connected to the local network
- Access to the Domoticz JSON API for energy balance calculation

https://www.domoticz.com/wiki/Using_Python_plugins

## Installation

You can install the plugin manually or by using the
[Domoticz Plugins Manager](https://github.com/stas-demydiuk/domoticz-plugins-manager).

### Manual installation

1. Clone or copy the plugin into your Domoticz plugins directory:

   ```sh
   cd domoticz/plugins
   git clone https://github.com/szelessavalapitvany/ADA_P1_meter_for_Domoticz
   ```

2. Restart Domoticz.
3. Make sure "Accept new Hardware Devices" is enabled in
   Domoticz settings.
4. Go to Setup â†’ Hardware.
5. Add a new hardware device with type "ADA P1 Meter".
6. Configure the required parameters:
   - ADA P1 Meter IP address and port
   - Domoticz API connection settings
   - Data update interval
   - Debug mode, if required

### Plugin update

1. Go to the plugin directory and pull the latest version:

   ```sh
   cd domoticz/plugins/ADA_P1_meter_for_Domoticz
   git pull
   ```

2. Restart Domoticz.

3. Make sure "Accept new Hardware Devices" is enabled
   so that the new energy balance devices can be created.

4. Configure the annual electricity settlement month and day.
   The default settlement date is July 15.

Existing devices and historical measurements are preserved.

Existing settlement date settings are not overwritten
when upgrading the plugin.

**Note:**

If you modified plugin files and `git pull` fails,
you can stash local changes:

```sh
git stash
git pull
```

### Plugin downgrade

1. Reset the plugin to an earlier version:

   ```sh
   cd domoticz/plugins/ADA_P1_meter_for_Domoticz
   git reset --hard <commit_hash>
   ```

2. Restart Domoticz or disable and re-enable the plugin
   under Setup â†’ Hardware.

Browser cache cleanup may be required.

---

# ADA P1 Meter for Domoticz (magyarul)

Python plugin Domoticzhoz, amely az ADA P1 Meter okosmĂ©rĹ‘
integrĂˇciĂłjĂˇt valĂłsĂ­tja meg, rĂ©szletes villamosenergia-mĂ©rĂ©ssel,
vĂ©telezĂ©si Ă©s visszatĂˇplĂˇlĂˇsi adatokkal, tarifainformĂˇciĂłkkal,
villamos hĂˇlĂłzati paramĂ©terekkel, valamint havi Ă©s Ă©ves
villamosenergia-egyenleggel, valamint az Ă©ves elszĂˇmolĂˇsi
fordulĂłnapra vĂˇrhatĂł egyenleg becslĂ©sĂ©vel.

https://greenhess.com/p1-meter

## FĹ‘bb funkciĂłk

- Ă–sszes vĂ©telezett Ă©s visszatĂˇplĂˇlt energia
- NettĂł hatĂˇsos energia
- VĂ©telezett Ă©s visszatĂˇplĂˇlt energia tarifĂˇnkĂ©nt (T1â€“T4)
- MeddĹ‘ energia Ă©s teljesĂ­tmĂ©ny mĂ©rĂ©se
- Pillanatnyi vĂ©telezett Ă©s visszatĂˇplĂˇlt teljesĂ­tmĂ©ny
- FĂˇzisonkĂ©nti feszĂĽltsĂ©g-, ĂˇramerĹ‘ssĂ©g- Ă©s teljesĂ­tmĂ©nyadatok
- HĂˇlĂłzati frekvencia Ă©s teljesĂ­tmĂ©nytĂ©nyezĹ‘
- MĂ©rĹ‘ sorozatszĂˇma Ă©s aktĂ­v tarifa
- P1 okosmĂ©rĹ‘ tĂ¶rtĂ©neti fogyasztĂˇsi grafikonokkal
- Havi villamosenergia-egyenleg
- Ă‰ves villamosenergia-egyenleg
- BecsĂĽlt Ă©ves villamosenergia-egyenleg a kĂ¶vetkezĹ‘ elszĂˇmolĂˇsi fordulĂłnapra
- BeĂˇllĂ­thatĂł Ă©ves elszĂˇmolĂˇsi fordulĂłnap
- Automatikus egyenlegszĂˇmĂ­tĂˇs a meglĂ©vĹ‘ mĂ©rĂ©si elĹ‘zmĂ©nyekbĹ‘l
- TĂ¶bbnyelvĹ± tĂˇmogatĂˇs, 17 nyelven
- Helyi, felhĹ‘fĂĽggetlen mĹ±kĂ¶dĂ©s

## Havi Ă©s Ă©ves villamosenergia-egyenleg

A plugin automatikusan kiszĂˇmĂ­tja az aktuĂˇlis havi Ă©s Ă©ves
villamosenergia-egyenleget, amely kĂĽlĂ¶nĂ¶sen hasznos a
napelemes rendszerrel Ă©s Ă©ves szaldĂłelszĂˇmolĂˇssal rendelkezĹ‘
hĂˇztartĂˇsok szĂˇmĂˇra.

Az energiamĂ©rleg szĂˇmĂ­tĂˇsa:

**Egyenleg = VisszatĂˇplĂˇlt energia â’ VĂ©telezett energia**

- PozitĂ­v Ă©rtĂ©k: energiatĂ¶bblet
- NegatĂ­v Ă©rtĂ©k: energiahiĂˇny
- Nulla: a vĂ©telezett Ă©s visszatĂˇplĂˇlt energia megegyezik

A havi egyenleg szĂˇmĂ­tĂˇsa az aktuĂˇlis naptĂˇri hĂłnap
elsĹ‘ napjĂˇtĂłl tĂ¶rtĂ©nik.

Az Ă©ves egyenleg szĂˇmĂ­tĂˇsa a beĂˇllĂ­tott Ă©ves elszĂˇmolĂˇsi
fordulĂłnaptĂłl az aktuĂˇlis idĹ‘pontig tĂ¶rtĂ©nik.

### EnergiamĂ©rleg-eszkĂ¶zĂ¶k

| Unit | EszkĂ¶z | LeĂ­rĂˇs |
|---|---|---|
| 48 | Villamosenergia-elszĂˇmolĂˇs hĂłnapja | Ă‰ves elszĂˇmolĂˇsi hĂłnap (1â€“12) |
| 49 | Villamosenergia-elszĂˇmolĂˇs napja | Ă‰ves elszĂˇmolĂˇsi nap (1â€“31) |
| 50 | Villamosenergia havi egyenleg | AktuĂˇlis havi egyenleg (kWh) |
| 51 | Villamosenergia Ă©ves egyenleg | AktuĂˇlis Ă©ves egyenleg (kWh) |
| 52 | BecsĂĽlt Ă©ves villamosenergia-egyenleg | A kĂ¶vetkezĹ‘ elszĂˇmolĂˇsi fordulĂłnapra becsĂĽlt zĂˇrĂłegyenleg (kWh) |

Az alapĂ©rtelmezett Ă©ves elszĂˇmolĂˇsi fordulĂłnap **jĂşlius 15.**

Az elszĂˇmolĂˇsi hĂłnap Ă©s nap kĂ¶zvetlenĂĽl a Domoticz
felĂĽletĂ©n, a megfelelĹ‘ eszkĂ¶zĂ¶k segĂ­tsĂ©gĂ©vel mĂłdosĂ­thatĂł.

Az elszĂˇmolĂˇsi fordulĂłnap mĂłdosĂ­tĂˇsakor a plugin
automatikusan ĂşjraszĂˇmĂ­tja az energiamĂ©rleget.

### MĂ©rĂ©si elĹ‘zmĂ©nyek Ă©s automatikus frissĂ­tĂ©s

Az energiamĂ©rleg szĂˇmĂ­tĂˇsa a Domoticzban tĂˇrolt P1
okosmĂ©rĹ‘ mĂ©rĂ©si elĹ‘zmĂ©nyeinek Ă©s az aktuĂˇlis
mĂ©rĹ‘ĂˇllĂˇsoknak a felhasznĂˇlĂˇsĂˇval tĂ¶rtĂ©nik.

A plugin gyorsĂ­tĂłtĂˇrazza a tĂ¶rtĂ©neti adatokat, Ă­gy
minimalizĂˇlja az adatbĂˇzis Ă©s az API terhelĂ©sĂ©t.

A havi Ă©s Ă©ves egyenleg minden mĂ©rĹ‘leolvasĂˇsi
ciklusban automatikusan frissĂĽl.

KorĂˇbbi pluginverziĂł frissĂ­tĂ©sekor a meglĂ©vĹ‘ eszkĂ¶zĂ¶k
Ă©s mĂ©rĂ©si elĹ‘zmĂ©nyek megmaradnak.

A szĂˇmĂ­tott egyenleg pontossĂˇga a rendelkezĂ©sre ĂˇllĂł
mĂ©rĂ©si elĹ‘zmĂ©nyek teljessĂ©gĂ©tĹ‘l Ă©s helyessĂ©gĂ©tĹ‘l fĂĽgg.

### BecsĂĽlt Ă©ves villamosenergia-egyenleg (az 1.3.0-s verziĂłtĂłl)

Az aktuĂˇlis Ă©ves egyenleg mellett a plugin azt is megbecsĂĽli,
hogy a kĂ¶vetkezĹ‘ Ă©ves elszĂˇmolĂˇsi fordulĂłnapon vĂˇrhatĂłan mekkora
villamosenergia-tĂ¶bblettel vagy energiahiĂˇnnyal rendelkezĂĽnk.

**BecsĂĽlt Ă©ves zĂˇrĂłegyenleg = AktuĂˇlis Ă©ves egyenleg + A hĂˇtralĂ©vĹ‘ elszĂˇmolĂˇsi idĹ‘szak becsĂĽlt egyenlege**

A napelemes termelĂ©s Ă©s az energiafogyasztĂˇs szezonĂˇlis vĂˇltozĂˇsainak
figyelembevĂ©telĂ©hez a becslĂ©s az elĹ‘zĹ‘ legfeljebb hĂˇrom Ă©v azonos
naptĂˇri napjainak tĂ©nyleges vĂ©telezĂ©si Ă©s visszatĂˇplĂˇlĂˇsi adatait
hasznĂˇlja fel.

A sĂşlyozĂˇs naponkĂ©nt, dinamikusan tĂ¶rtĂ©nik, mindig a legfrissebb
elĂ©rhetĹ‘ tĂ¶rtĂ©neti adat kapja a legnagyobb sĂşlyt.

| Egy adott naphoz elĂ©rhetĹ‘ tĂ¶rtĂ©neti Ă©vek | SĂşlyozĂˇs |
|---|---|
| 3 | 50%, 30%, 20% |
| 2 | 70%, 30% |
| 1 | 100% |
| 0 | Az aktuĂˇlis elszĂˇmolĂˇsi idĹ‘szak rendelkezĂ©sre ĂˇllĂł mĂ©rĂ©seinek napi Ăˇtlagos egyenlege |

A hiĂˇnyzĂł mĂ©rĂ©si napok miatt a plugin nem hagyja figyelmen kĂ­vĂĽl
az adott Ă©v tĂ¶bbi hasznĂˇlhatĂł adatĂˇt. Ha egy adott naphoz nem
Ăˇll rendelkezĂ©sre tĂ¶rtĂ©neti adat, a tĂ©nylegesen rendelkezĂ©sre ĂˇllĂł
aktuĂˇlis mĂ©rĂ©si idĹ‘szak ĂˇtlagĂˇval szĂˇmol, a tĂˇrgynap eltelt rĂ©szĂ©t
is figyelembe vĂ©ve.

ĂŤgy Ăşj telepĂ­tĂ©seknĂ©l is kĂ©szĂĽlhet becslĂ©s, kĂ¶telezĹ‘ minimĂˇlis
adatgyĹ±jtĂ©si idĹ‘szak nĂ©lkĂĽl, amint az aktuĂˇlis Ă©ves egyenleg
sikeresen kiszĂˇmĂ­thatĂł. KevĂ©s mĂ©rĂ©si adat esetĂ©n a kezdeti becslĂ©s
jelentĹ‘sen ingadozhat.

A szĂˇmĂ­tĂˇs kezeli az Ă©vvĂˇltĂˇst Ă©s a szĂ¶kĹ‘Ă©veket. FebruĂˇr 29.
esetĂ©n a nem szĂ¶kĹ‘Ă©vek februĂˇr 28-i Ă©s mĂˇrcius 1-jei adataibĂłl
interpolĂˇl, ha mindkĂ©t adat rendelkezĂ©sre Ăˇll. A tĂˇrgynapnak csak
a hĂˇtralĂ©vĹ‘ rĂ©szĂ©re kĂ©szĂ­t idĹ‘arĂˇnyos becslĂ©st, Ă­gy az aznap mĂˇr
mĂ©rt energiamĂ©rleg nem kerĂĽl kĂ©tszer elszĂˇmolĂˇsra.

A tĂ¶rtĂ©neti elĹ‘rejelzĂ©si adatok naponta kerĂĽlnek gyorsĂ­tĂłtĂˇrazĂˇsra,
Ă©s az elszĂˇmolĂˇsi fordulĂłnap mĂłdosĂ­tĂˇsakor ĂşjraszĂˇmĂ­tĂˇs tĂ¶rtĂ©nik.
A becsĂĽlt zĂˇrĂłegyenleg minden sikeres energiamĂ©rleg-szĂˇmĂ­tĂˇsi
ciklusban frissĂĽl.

Az Ăşj, 52-es Unit azonosĂ­tĂłjĂş eszkĂ¶z automatikusan lĂ©trejĂ¶n,
0 kWh kezdĹ‘Ă©rtĂ©kkel, Ă©s bekerĂĽl a kedvencek kĂ¶zĂ©. A meglĂ©vĹ‘
eszkĂ¶zĂ¶k, IDX-azonosĂ­tĂłk, elszĂˇmolĂˇsi beĂˇllĂ­tĂˇsok Ă©s mĂ©rĂ©si
elĹ‘zmĂ©nyek megmaradnak.

A szĂˇmĂ­tĂˇs helyben tĂ¶rtĂ©nik, kĂĽlsĹ‘ API vagy felhĹ‘szolgĂˇltatĂˇs
nĂ©lkĂĽl. Az elĹ‘rejelzĂ©s tĂˇjĂ©koztatĂł jellegĹ± becslĂ©s, nem garantĂˇlt
zĂˇrĂłegyenleg vagy pĂ©nzĂĽgyi elszĂˇmolĂˇs. PontossĂˇga a mĂ©rĂ©si
elĹ‘zmĂ©nyek teljessĂ©gĂ©tĹ‘l, az idĹ‘jĂˇrĂˇstĂłl, valamint a fogyasztĂˇs
Ă©s a termelĂ©s vĂˇltozĂˇsaitĂłl fĂĽgg.

### Okosotthon- Ă©s energiagazdĂˇlkodĂˇsi integrĂˇciĂł

A havi Ă©s Ă©ves energiamĂ©rleg-eszkĂ¶zĂ¶k felhasznĂˇlhatĂłk
Domoticz automatizĂˇlĂˇsokban, szkriptekben Ă©s intelligens
energiagazdĂˇlkodĂˇsi rendszerekben.

LehetsĂ©ges felhasznĂˇlĂˇsi terĂĽletek:

- Felhalmozott napelemes energiatĂ¶bblet nyomon kĂ¶vetĂ©se
- Villamosenergia-fogyasztĂˇs optimalizĂˇlĂˇsa
- Elektromos autĂł tĂ¶ltĂ©sĂ©nek szabĂˇlyozĂˇsa
- Elektromos hasznĂˇlatimelegvĂ­z-termelĂ©s vezĂ©rlĂ©se
- Hibrid fĹ±tĂ©si rendszerek optimalizĂˇlĂˇsa
- Automatikus vĂˇltĂˇs a hĹ‘szivattyĂş Ă©s a gĂˇzkazĂˇn kĂ¶zĂ¶tt
  a rendelkezĂ©sre ĂˇllĂł Ă©ves energiatĂ¶bblet alapjĂˇn

Az Ă©ves energiamĂ©rleg kĂ¶zvetlenĂĽl felhasznĂˇlhatĂł a
SzĂ©lessĂˇv DSVT intelligens hĹ±tĂ©s- Ă©s fĹ±tĂ©svezĂ©rlĹ‘ben is:

https://github.com/szelessavalapitvany/Domoticz-DSVT

A becsĂĽlt Ă©ves zĂˇrĂłegyenleg tovĂˇbbi informĂˇciĂłt biztosĂ­t az
elĹ‘retekintĹ‘ energiagazdĂˇlkodĂˇshoz, pĂ©ldĂˇul a hĹ‘szivattyĂş kĂ©sĹ‘bbi
ĂĽzemeltetĂ©sĂ©nek tervezĂ©sĂ©hez. KĂ¶zvetlen automatikus vezĂ©rlĂ©s elĹ‘tt
cĂ©lszerĹ± ellenĹ‘rizni a becslĂ©s megbĂ­zhatĂłsĂˇgĂˇt.

TovĂˇbbi informĂˇciĂł:

https://www.szelessavmuhely.hu/hu/p1_energia_monitor

## ElĹ‘feltĂ©telek

- Domoticz 2022.1 vagy Ăşjabb
- EngedĂ©lyezett Python plugin tĂˇmogatĂˇs
- Helyi hĂˇlĂłzathoz csatlakoztatott ADA P1 Meter
- HozzĂˇfĂ©rĂ©s a Domoticz JSON API-hoz az energiamĂ©rleg
  kiszĂˇmĂ­tĂˇsĂˇhoz

https://www.domoticz.com/wiki/Using_Python_plugins

## TelepĂ­tĂ©s

A plugin telepĂ­thetĹ‘ manuĂˇlisan vagy a
[Domoticz Plugins Manager](https://github.com/stas-demydiuk/domoticz-plugins-manager)
segĂ­tsĂ©gĂ©vel.

### ManuĂˇlis telepĂ­tĂ©s

1. MĂˇsold vagy klĂłnozd a plugint a Domoticz plugin kĂ¶nyvtĂˇrĂˇba:

   ```sh
   cd domoticz/plugins
   git clone https://github.com/szelessavalapitvany/ADA_P1_meter_for_Domoticz
   ```

2. IndĂ­tsd Ăşjra a Domoticzot.
3. EllenĹ‘rizd, hogy az â€žAccept new Hardware Devicesâ€ť
   engedĂ©lyezve van.
4. LĂ©pj a Setup â†’ Hardware menĂĽbe.
5. Add hozzĂˇ az Ăşj hardvert â€žADA P1 Meterâ€ť tĂ­pussal.
6. ĂllĂ­tsd be a szĂĽksĂ©ges paramĂ©tereket:
   - ADA P1 Meter IP-cĂ­me Ă©s portja
   - Domoticz API kapcsolĂłdĂˇsi beĂˇllĂ­tĂˇsai
   - AdatfrissĂ­tĂ©si idĹ‘kĂ¶z
   - Debug ĂĽzemmĂłd, amennyiben szĂĽksĂ©ges

### Plugin frissĂ­tĂ©se

1. LĂ©pj be a plugin kĂ¶nyvtĂˇrĂˇba Ă©s frissĂ­tsd:

   ```sh
   cd domoticz/plugins/ADA_P1_meter_for_Domoticz
   git pull
   ```

2. IndĂ­tsd Ăşjra a Domoticzot.

3. EllenĹ‘rizd, hogy az â€žAccept new Hardware Devicesâ€ť
   engedĂ©lyezve van, hogy az Ăşj energiamĂ©rleg-eszkĂ¶zĂ¶k
   lĂ©trejĂ¶hessenek.

4. ĂllĂ­tsd be az Ă©ves villamosenergia-elszĂˇmolĂˇs
   hĂłnapjĂˇt Ă©s napjĂˇt.
   Az alapĂ©rtelmezett elszĂˇmolĂˇsi fordulĂłnap jĂşlius 15.

A meglĂ©vĹ‘ eszkĂ¶zĂ¶k Ă©s mĂ©rĂ©si elĹ‘zmĂ©nyek megmaradnak.

A plugin frissĂ­tĂ©se nem Ă­rja felĂĽl a korĂˇbban beĂˇllĂ­tott
elszĂˇmolĂˇsi fordulĂłnapot.

**MegjegyzĂ©s:**

Ha mĂłdosĂ­tottad a plugin fĂˇjljait, Ă©s a `git pull`
nem fut le, a helyi vĂˇltoztatĂˇsok eltĂˇrolhatĂłk:

```sh
git stash
git pull
```

### Plugin visszalĂ©ptetĂ©se (downgrade)

1. RĂ©gebbi verziĂł visszaĂˇllĂ­tĂˇsa:

   ```sh
   cd domoticz/plugins/ADA_P1_meter_for_Domoticz
   git reset --hard <commit_hash>
   ```

2. IndĂ­tsd Ăşjra a Domoticzot, vagy tiltsd le, majd
   engedĂ©lyezd Ăşjra a plugint a Setup â†’ Hardware menĂĽben.

A bĂ¶ngĂ©szĹ‘ gyorsĂ­tĂłtĂˇrĂˇnak tĂ¶rlĂ©se szĂĽksĂ©ges lehet.
