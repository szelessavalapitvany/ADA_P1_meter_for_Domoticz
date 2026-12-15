[# ADA P1 Meter for Domoticz

[🇭🇺 Magyar nyelvű dokumentáció](#ada-p1-meter-for-domoticz-magyarul)

Python plugin for Domoticz to integrate the ADA P1 Meter smart
energy meter, providing detailed electricity monitoring,
imported and exported energy measurements, tariff information,
electrical parameters, monthly and annual energy balances, and
forecasting of the annual closing electricity balance.

https://greenhess.com/p1-meter

## Main features

- Total imported and exported energy
- Net active energy
- Imported and exported energy by tariff (T1–T4)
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

**Energy balance = Exported energy − Imported energy**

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
| 48 | Electricity settlement month | Annual settlement month (1–12) |
| 49 | Electricity settlement day | Annual settlement day (1–31) |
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
4. Go to Setup → Hardware.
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
   under Setup → Hardware.

Browser cache cleanup may be required.

---

# ADA P1 Meter for Domoticz (magyarul)

Python plugin Domoticzhoz, amely az ADA P1 Meter okosmérő
integrációját valósítja meg, részletes villamosenergia-méréssel,
vételezési és visszatáplálási adatokkal, tarifainformációkkal,
villamos hálózati paraméterekkel, valamint havi és éves
villamosenergia-egyenleggel, valamint az éves elszámolási
fordulónapra várható egyenleg becslésével.

https://greenhess.com/p1-meter

## Főbb funkciók

- Összes vételezett és visszatáplált energia
- Nettó hatásos energia
- Vételezett és visszatáplált energia tarifánként (T1–T4)
- Meddő energia és teljesítmény mérése
- Pillanatnyi vételezett és visszatáplált teljesítmény
- Fázisonkénti feszültség-, áramerősség- és teljesítményadatok
- Hálózati frekvencia és teljesítménytényező
- Mérő sorozatszáma és aktív tarifa
- P1 okosmérő történeti fogyasztási grafikonokkal
- Havi villamosenergia-egyenleg
- Éves villamosenergia-egyenleg
- Becsült éves villamosenergia-egyenleg a következő elszámolási fordulónapra
- Beállítható éves elszámolási fordulónap
- Automatikus egyenlegszámítás a meglévő mérési előzményekből
- Többnyelvű támogatás, 17 nyelven
- Helyi, felhőfüggetlen működés

## Havi és éves villamosenergia-egyenleg

A plugin automatikusan kiszámítja az aktuális havi és éves
villamosenergia-egyenleget, amely különösen hasznos a
napelemes rendszerrel és éves szaldóelszámolással rendelkező
háztartások számára.

Az energiamérleg számítása:

**Egyenleg = Visszatáplált energia − Vételezett energia**

- Pozitív érték: energiatöbblet
- Negatív érték: energiahiány
- Nulla: a vételezett és visszatáplált energia megegyezik

A havi egyenleg számítása az aktuális naptári hónap
első napjától történik.

Az éves egyenleg számítása a beállított éves elszámolási
fordulónaptól az aktuális időpontig történik.

### Energiamérleg-eszközök

| Unit | Eszköz | Leírás |
|---|---|---|
| 48 | Villamosenergia-elszámolás hónapja | Éves elszámolási hónap (1–12) |
| 49 | Villamosenergia-elszámolás napja | Éves elszámolási nap (1–31) |
| 50 | Villamosenergia havi egyenleg | Aktuális havi egyenleg (kWh) |
| 51 | Villamosenergia éves egyenleg | Aktuális éves egyenleg (kWh) |
| 52 | Becsült éves villamosenergia-egyenleg | A következő elszámolási fordulónapra becsült záróegyenleg (kWh) |

Az alapértelmezett éves elszámolási fordulónap **július 15.**

Az elszámolási hónap és nap közvetlenül a Domoticz
felületén, a megfelelő eszközök segítségével módosítható.

Az elszámolási fordulónap módosításakor a plugin
automatikusan újraszámítja az energiamérleget.

### Mérési előzmények és automatikus frissítés

Az energiamérleg számítása a Domoticzban tárolt P1
okosmérő mérési előzményeinek és az aktuális
mérőállásoknak a felhasználásával történik.

A plugin gyorsítótárazza a történeti adatokat, így
minimalizálja az adatbázis és az API terhelését.

A havi és éves egyenleg minden mérőleolvasási
ciklusban automatikusan frissül.

Korábbi pluginverzió frissítésekor a meglévő eszközök
és mérési előzmények megmaradnak.

A számított egyenleg pontossága a rendelkezésre álló
mérési előzmények teljességétől és helyességétől függ.

### Becsült éves villamosenergia-egyenleg (az 1.3.0-s verziótól)

Az aktuális éves egyenleg mellett a plugin azt is megbecsüli,
hogy a következő éves elszámolási fordulónapon várhatóan mekkora
villamosenergia-többlettel vagy energiahiánnyal rendelkezünk.

**Becsült éves záróegyenleg = Aktuális éves egyenleg + A hátralévő elszámolási időszak becsült egyenlege**

A napelemes termelés és az energiafogyasztás szezonális változásainak
figyelembevételéhez a becslés az előző legfeljebb három év azonos
naptári napjainak tényleges vételezési és visszatáplálási adatait
használja fel.

A súlyozás naponként, dinamikusan történik, mindig a legfrissebb
elérhető történeti adat kapja a legnagyobb súlyt.

| Egy adott naphoz elérhető történeti évek | Súlyozás |
|---|---|
| 3 | 50%, 30%, 20% |
| 2 | 70%, 30% |
| 1 | 100% |
| 0 | Az aktuális elszámolási időszak rendelkezésre álló méréseinek napi átlagos egyenlege |

A hiányzó mérési napok miatt a plugin nem hagyja figyelmen kívül
az adott év többi használható adatát. Ha egy adott naphoz nem
áll rendelkezésre történeti adat, a ténylegesen rendelkezésre álló
aktuális mérési időszak átlagával számol, a tárgynap eltelt részét
is figyelembe véve.

Így új telepítéseknél is készülhet becslés, kötelező minimális
adatgyűjtési időszak nélkül, amint az aktuális éves egyenleg
sikeresen kiszámítható. Kevés mérési adat esetén a kezdeti becslés
jelentősen ingadozhat.

A számítás kezeli az évváltást és a szökőéveket. Február 29.
esetén a nem szökőévek február 28-i és március 1-jei adataiból
interpolál, ha mindkét adat rendelkezésre áll. A tárgynapnak csak
a hátralévő részére készít időarányos becslést, így az aznap már
mért energiamérleg nem kerül kétszer elszámolásra.

A történeti előrejelzési adatok naponta kerülnek gyorsítótárazásra,
és az elszámolási fordulónap módosításakor újraszámítás történik.
A becsült záróegyenleg minden sikeres energiamérleg-számítási
ciklusban frissül.

Az új, 52-es Unit azonosítójú eszköz automatikusan létrejön,
0 kWh kezdőértékkel, és bekerül a kedvencek közé. A meglévő
eszközök, IDX-azonosítók, elszámolási beállítások és mérési
előzmények megmaradnak.

A számítás helyben történik, külső API vagy felhőszolgáltatás
nélkül. Az előrejelzés tájékoztató jellegű becslés, nem garantált
záróegyenleg vagy pénzügyi elszámolás. Pontossága a mérési
előzmények teljességétől, az időjárástól, valamint a fogyasztás
és a termelés változásaitól függ.

### Okosotthon- és energiagazdálkodási integráció

A havi és éves energiamérleg-eszközök felhasználhatók
Domoticz automatizálásokban, szkriptekben és intelligens
energiagazdálkodási rendszerekben.

Lehetséges felhasználási területek:

- Felhalmozott napelemes energiatöbblet nyomon követése
- Villamosenergia-fogyasztás optimalizálása
- Elektromos autó töltésének szabályozása
- Elektromos használatimelegvíz-termelés vezérlése
- Hibrid fűtési rendszerek optimalizálása
- Automatikus váltás a hőszivattyú és a gázkazán között
  a rendelkezésre álló éves energiatöbblet alapján

Az éves energiamérleg közvetlenül felhasználható a
Szélessáv DSVT intelligens hűtés- és fűtésvezérlőben is:

https://github.com/szelessavalapitvany/Domoticz-DSVT

A becsült éves záróegyenleg további információt biztosít az
előretekintő energiagazdálkodáshoz, például a hőszivattyú későbbi
üzemeltetésének tervezéséhez. Közvetlen automatikus vezérlés előtt
célszerű ellenőrizni a becslés megbízhatóságát.

További információ:

https://www.szelessavmuhely.hu/hu/p1_energia_monitor

## Előfeltételek

- Domoticz 2022.1 vagy újabb
- Engedélyezett Python plugin támogatás
- Helyi hálózathoz csatlakoztatott ADA P1 Meter
- Hozzáférés a Domoticz JSON API-hoz az energiamérleg
  kiszámításához

https://www.domoticz.com/wiki/Using_Python_plugins

## Telepítés

A plugin telepíthető manuálisan vagy a
[Domoticz Plugins Manager](https://github.com/stas-demydiuk/domoticz-plugins-manager)
segítségével.

### Manuális telepítés

1. Másold vagy klónozd a plugint a Domoticz plugin könyvtárába:

   ```sh
   cd domoticz/plugins
   git clone https://github.com/szelessavalapitvany/ADA_P1_meter_for_Domoticz
   ```

2. Indítsd újra a Domoticzot.
3. Ellenőrizd, hogy az „Accept new Hardware Devices”
   engedélyezve van.
4. Lépj a Setup → Hardware menübe.
5. Add hozzá az új hardvert „ADA P1 Meter” típussal.
6. Állítsd be a szükséges paramétereket:
   - ADA P1 Meter IP-címe és portja
   - Domoticz API kapcsolódási beállításai
   - Adatfrissítési időköz
   - Debug üzemmód, amennyiben szükséges

### Plugin frissítése

1. Lépj be a plugin könyvtárába és frissítsd:

   ```sh
   cd domoticz/plugins/ADA_P1_meter_for_Domoticz
   git pull
   ```

2. Indítsd újra a Domoticzot.

3. Ellenőrizd, hogy az „Accept new Hardware Devices”
   engedélyezve van, hogy az új energiamérleg-eszközök
   létrejöhessenek.

4. Állítsd be az éves villamosenergia-elszámolás
   hónapját és napját.
   Az alapértelmezett elszámolási fordulónap július 15.

A meglévő eszközök és mérési előzmények megmaradnak.

A plugin frissítése nem írja felül a korábban beállított
elszámolási fordulónapot.

**Megjegyzés:**

Ha módosítottad a plugin fájljait, és a `git pull`
nem fut le, a helyi változtatások eltárolhatók:

```sh
git stash
git pull
```

### Plugin visszaléptetése (downgrade)

1. Régebbi verzió visszaállítása:

   ```sh
   cd domoticz/plugins/ADA_P1_meter_for_Domoticz
   git reset --hard <commit_hash>
   ```

2. Indítsd újra a Domoticzot, vagy tiltsd le, majd
   engedélyezd újra a plugint a Setup → Hardware menüben.

A böngésző gyorsítótárának törlése szükséges lehet.
](https://raw.githubusercontent.com/szelessavalapitvany/ADA_P1_meter_for_Domoticz/main/README.md?utm_source=chatgpt.com)
