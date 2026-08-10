# Meteo.lt orų duomenų analizės įrankis

Python programa, kuri per [api.meteo.lt](https://api.meteo.lt/) REST API nuskaito istorinius ir prognozės orų duomenis, juos apdoroja bei pateikia vizualiai (grafikais) ir tekstine forma.

## Apie projektą

Programa sprendžia šiuos uždavinius:

1. Nuskaito istorinius (Vilniaus AMS stoties) ir prognozės (Vilniaus miesto) orų duomenis iš meteo.lt API, grąžindama juos kaip `pandas.DataFrame` su laiko indeksu (`DatetimeIndex`), pritaikytu `Europe/Vilnius` laiko zonai.
2. Iš praėjusių metų istorinių duomenų suskaičiuoja ir atvaizduoja:
   - vidutinę metinę temperatūrą ir drėgmę (su grafikais bei slankiuoju vidurkiu);
   - vidutinę dienos ir nakties temperatūrą (diena laikoma tarp 08:00–20:00 LT laiku);
   - kiek savaitgalių per laikotarpį buvo prognozuojamas lietus.
3. Sujungia paskutinės savaitės faktinius duomenis su artimiausio periodo prognoze ir pavaizduoja juos viename grafike.
4. Konvertuoja valandinius temperatūros duomenis į 5 minučių intervalo duomenis, tarpines reikšmes apskaičiuojant tiesine interpoliacija.

## Naudotos technologijos

- **Python 3.11+**
- **pandas** — duomenų apdorojimui ir laiko eilutėms
- **httpx** — asinchroniniams HTTP užklausoms į API
- **asyncio** — lygiagrečiam istorinių duomenų parsisiuntimui
- **matplotlib / seaborn** — duomenų vizualizacijai
- **python-dateutil** — datų skaičiavimams (`relativedelta`)

## Projekto struktūra

```
.
├── main.py                 # Programos paleidimo taškas
└── cls/
    ├── ReadData.py          # Duomenų nuskaitymas iš meteo.lt API (MeteoDataReader)
    ├── Visualisations.py     # Duomenų vizualizacija (VisualizeData)
    ├── Cache.py             # Nuskaitytų duomenų kešavimas į .csv failus (CacheData)
    └── Utils.py             # Pagalbinės funkcijos (URL validacija, datų sąrašo generavimas ir t.t.)
```

### Klasių atsakomybės

- **`MeteoDataReader`** (`ReadData.py`) — atsakinga už duomenų nuskaitymą iš API:
  - `read_historical_data(start_date, end_date)` — asinchroniškai nuskaito istorinius duomenis nurodytu laikotarpiu, po vieną užklausą kiekvienai dienai (su `Semaphore` iki 5 lygegriečių užklausių ir pritaikant papildomą 2s pauzę);
  - `read_forecast_data()` — nuskaito artimiausio periodo prognozę;
  - `interpolate_values(temperature)` — statinis metodas valandinius duomenis perskaičiuoja į 5 min. intervalą, tarpines reikšmes interpoliuojant.

- **`CacheData`** (`Cache.py`) — kad tų pačių dienų duomenų nereikėtų parsisiųsti pakartotinai, kiekvienos dienos duomenys išsaugomi lokaliai `.csv` faile (`src/Cache/`), o kito paleidimo metu jau turimos dienos yra skaitomos iš disko, o ne iš API.

- **`VisualizeData`** (`Visualisations.py`) — atsakinga už duomenų analizę ir grafikų braižymą (temperatūra/drėgmė, diena/naktis, savaitgalių lietus, istorinių ir prognozės duomenų palyginimas).

- **`Utils`** (`Utils.py`) — pagalbinės, projekto viduje pasikartojančios funkcijos (API URL validacija, datų intervalo generavimas).


## Gauti rezultatai

!["Pirma uzduotis temperatura"](images/image.png)
!["Pirma uzduotis dregnumas"](images/image-1.png)
!["Antra uzduotis vid temperatura"](images/image-2.png)
!["Antra uzduotis lietingi savaitgaliai"](images/image-3.png)
!["Trecia uzduotis palyginimas savaiciu"](images/image-4.png)

## Diegimas

1. Klonuoti repozitoriją:
   ```bash
   git clone <repo-url>
   cd <repo-folder>
   ```

2. (Rekomenduojama) susikurti virtualią aplinką:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

3. Įdiegti priklausomybes:
   ```bash
   pip install pandas httpx matplotlib seaborn python-dateutil
   ```

## Paleidimas

```bash
python main.py
```

Paleidus programą:
- konsolėje bus atspausdinta vidutinė metinė temperatūra ir drėgmė bei interpoliuotų reikšmių lentelė;
- atsivers keli `matplotlib` langai su grafikais (temperatūros/drėgmės kaita, diena vs naktis, savaitgalių lietaus prognozė, praėjusios ir ateinančios savaitės temperatūrų palyginimas).

## Galimi patobulinimai

- Duomenų kešavimą (`Cache.py`) papildyti galiojimo laiko (TTL) tikrinimu, kad seni kešuoti duomenys būtų automatiškai atnaujinami.
- Pridėti automatinius testus (`pytest`) API atsakymų apdorojimo ir interpoliacijos logikai.
- Grafikus išsaugoti į failus (pvz. `.png`), o ne tik rodyti langu, kad rezultatus būtų galima pridėti prie ataskaitos.

## Autorius
Ernest Tretjakov
