# Kaloriju skaitītājs

Dinamiska tīmekļa lietotne uzņemto un sadedzināto kaloriju uzskaitei.
Kursa darbs priekšmetā „Web programmēšana” (Transporta un sakaru institūts).

**Tehnoloģijas:** Python 3, Django 5.2, Django REST Framework, MongoDB Atlas (django-mongodb-backend + PyMongo), SCSS (Sass), PostCSS (Autoprefixer, cssnano), JavaScript (Fetch API).

## Iespējas

- reģistrācija un pieslēgšanās, katram lietotājam savi dati;
- ēdienu pievienošana pa ēdienreizēm ar produktu meklēšanu (automātiskā papildināšana);
- aktivitāšu pievienošana, sadedzinātās kalorijas pēc formulas MET × svars × stundas;
- dienas kopsavilkums: mērķis, uzņemts, sadedzināts, atlicis, makroelementi, ūdens;
- statistika par 7 / 14 / 30 dienām (MongoDB agregācijas);
- produktu katalogs ar filtrēšanu un kārtošanu, administrators var pievienot un dzēst produktus;
- profils ar ieteicamā kaloriju mērķa aprēķinu (Mifflina–Sent Žeora formula);
- gaišā un tumšā tēma, adaptīvs dizains telefoniem.

## Ātrā palaišana (Windows)

1. Uzstādiet [Python 3.11+](https://www.python.org/downloads/) (atzīmējiet „Add python.exe to PATH”).
2. Izveidojiet failu `.env` pēc parauga `.env.example` un ierakstiet savu MongoDB Atlas pieslēguma virkni `MONGODB_URI`.
3. Palaidiet **`app_launch.bat`** ar dubultklikšķi.

Skripts pats izveido virtuālo vidi, uzstāda atkarības, izveido MongoDB kolekcijas, papildina produktu katalogu un atver lietotni pārlūkā.

## Uzstādīšana

Nepieciešams: Python 3.11+, MongoDB (Atlas klasteris vai lokāls serveris). Visi dati, arī lietotāji un sesijas, glabājas MongoDB - relāciju datubāze netiek izmantota. Node.js nepieciešams tikai stilu pārkompilēšanai.

```bash
pip install -r requirements.txt
copy .env.example .env        # Linux/macOS: cp .env.example .env
# .env failā ierakstiet MONGODB_URI un administratora paroli
python manage.py migrate
python manage.py sagatavot    # indeksi, produktu katalogs (pievieno trūkstošos), administratora konts
python manage.py runserver
```

Lietotne: http://127.0.0.1:8000/ · Administrēšana: http://127.0.0.1:8000/admin/ · API: http://127.0.0.1:8000/api/

Demonstrācijas dati (14 dienas) lietotājam: `python manage.py demo_dati admin`

## Produktu imports (Open Food Facts)

Latvijas veikalos (Rimi, Maxima, Lidl, Mego u. c.) nopērkamo produktu uzturvērtību var importēt no atvērtās datubāzes
[Open Food Facts](https://world.openfoodfacts.org) (licence ODbL). Veikaliem pašiem publiska API nav.

```bash
python manage.py importet_produktus --valsts latvia   # Windows: produktu_imports.bat
```

Pēc noklusējuma tiek lejupielādēts pilnais JSONL eksports (~7 GB), kas tiek apstrādāts plūsmā, un atlasīti
Latvijā pārdotie produkti ar nosaukumu latviski (ja nav - angliski). Produkti ar nosaukumu tikai citā valodā
netiek rādīti. Nosaukumi tiek sakārtoti (HTML simboli, pēdiņas, artikulu numuri). Ar `--csv` var izmantot
mazāko CSV eksportu (~0,9 GB, viena valoda), ar `--api` - meklēšanas API pa lapām.
Produkti tiek identificēti pēc svītrkoda, tāpēc atkārtota palaišana atjaunina datus, nevis veido dublikātus.
Produkti bez nosaukuma vai kalorijām tiek izlaisti. Katalogā var meklēt arī pēc svītrkoda un bez garumzīmēm.

## Kaitīgie ieradumi

Dienas skatā var atzīmēt izsmēķētās cigaretes, bet alkoholiskos dzērienus pievieno kā ēdienu (ml).
Lietotne aprēķina alkohola vienības (1 vienība = 10 g etanola), kalorijas no alkohola (7 kcal/g) un
aptuveno zaudēto dzīves laiku (~20 min uz cigareti, UCL pētījums, 2024). Statistikā redzamas perioda kopsummas.

## Publicēšana (Vercel)

Lietotne ir sagatavota publicēšanai Vercel platformā (Django tiek atpazīts automātiski pēc `manage.py`, statiskos failus Vercel savāc ar `collectstatic`).
Vercel projekta iestatījumos jānorāda vides mainīgie: `MONGODB_URI`, `MONGODB_DB`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`.
Pirms pirmās publicēšanas MongoDB kolekcijas izveido ar `python manage.py migrate` un `python manage.py sagatavot` (to dara arī `app_launch.bat`).

## Stilu kompilēšana

Stili tiek rakstīti SCSS valodā mapē `assets/scss/`. Kompilētais fails `tracker/static/tracker/css/main.css` jau ir iekļauts repozitorijā.

```bash
npm install
npm run build:css    # Sass -> build/main.css -> PostCSS (Autoprefixer + cssnano) -> main.css
npm run watch:css    # automātiska kompilēšana izstrādes laikā
```

## REST API

| Metode | URL | Apraksts |
|---|---|---|
| GET | `/api/produkti/?q=&kategorija=` | produktu meklēšana |
| POST | `/api/produkti/` | jauns produkts (administrators) |
| DELETE | `/api/produkti/{id}/` | dzēst produktu (administrators) |
| GET | `/api/dienas/{GGGG-MM-DD}/` | dienas dati un kopsavilkums |
| POST | `/api/dienas/{datums}/edieni/` | pievienot ēdienu |
| DELETE | `/api/dienas/{datums}/edieni/{id}/` | dzēst ēdienu |
| POST | `/api/dienas/{datums}/aktivitates/` | pievienot aktivitāti |
| DELETE | `/api/dienas/{datums}/aktivitates/{id}/` | dzēst aktivitāti |
| PUT | `/api/dienas/{datums}/udens/` | izdzertā ūdens daudzums |
| GET | `/api/statistika/?dienas=7` | statistika par periodu |
| GET, PUT | `/api/profils/` | lietotāja profils |

## Testi

```bash
python manage.py test tracker
```

Testi izmanto atsevišķu MongoDB datubāzi `kaloriju_skaititajs_testi`, kas pēc testiem tiek dzēsta.

## Projekta struktūra

```
assets/scss/          SCSS avota faili (mainīgie, miksīni, komponentes, lapas)
config/               Django projekta iestatījumi
tracker/
  api.py, api_urls.py REST API skati un maršruti
  repository.py       darbs ar MongoDB (CRUD un agregācijas)
  kalorijas.py        aprēķinu funkcijas
  serializers.py      ienākošo datu validācija
  templates/          HTML veidnes
  static/             JavaScript, kompilētais CSS, attēli
  tests/              automātiskie testi
```
