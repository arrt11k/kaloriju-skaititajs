"""
python manage.py importet_produktus [--valsts latvia] [--csv | --api] [--max-lapas 0]

Pēc noklusējuma lejupielādē Open Food Facts pilno JSONL eksportu (~7 GB) un plūsmā atlasa
norādītās valsts produktus ar nosaukumiem latviski (ja nav - angliski). Produkti, kuriem ir
tikai citas valodas nosaukums, netiek rādīti, un pēc pilna importa no kataloga tiek izņemti
Open Food Facts produkti, kas vairs neatbilst (lietotāju dienasgrāmatas ieraksti saglabājas).
Ar --csv izmanto mazāko CSV eksportu (~0,9 GB, bet tikai viena nosaukuma valoda),
ar --api - meklēšanas API pa lapām (lēnāk, serveris bieži atbild 503).

Lejupielādē no Open Food Facts visus produktus, kas tiek pārdoti norādītajā valstī,
un ieraksta tos produktu katalogā MongoDB. Produkts tiek identificēts pēc svītrkoda,
tāpēc atkārtota palaišana atjaunina esošos produktus, nevis dublē tos.

Open Food Facts atļauj ne vairāk par 10 meklēšanas pieprasījumiem minūtē, tāpēc starp lapām
tiek gaidītas 10 sekundes, bet pie kļūdas 503 (serveris pārslogots) - arvien ilgāk (līdz 5 min).
Ja imports tomēr tiek pārtraukts, nākamā palaišana turpina no tās lapas, kur tas apstājās
(stāvoklis glabājas kolekcijā "importa_stavoklis"). --no-sakuma sāk visu no jauna.
"""
import gzip
import io
import json
import time
import urllib.parse
import urllib.request

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from pymongo import UpdateOne

from tracker.mongo import get_db, izveidot_indeksus
from tracker.off_imports import (
    OFF_CSV_URL, OFF_JSONL_URL, OFF_LAUKI, OFF_SEARCH_URL, csv_valsts_produkti, jsonl_valsts_produkti, parveidot,
)

LAPAS_IZMERS = 100
PAUZE_SEKUNDES = 10
MEGINAJUMI = 10
USER_AGENT = "KalorijuSkaititajs/1.0 (TSI kursa darbs; https://github.com/arrt11k/kaloriju-skaititajs)"


class Command(BaseCommand):
    help = "Importē produktus no Open Food Facts (pēc noklusējuma - Latvijā pārdotos)"

    def add_arguments(self, parser):
        parser.add_argument("--valsts", default="latvia")
        parser.add_argument("--max-lapas", type=int, default=0, help="0 = visas lapas")
        parser.add_argument("--no-sakuma", action="store_true", help="neturpināt iepriekšējo importu")
        parser.add_argument("--api", action="store_true", help="izmantot meklēšanas API, nevis eksportu")
        parser.add_argument("--csv", action="store_true", help="izmantot CSV eksportu (mazāks, viena valoda)")
        parser.add_argument("--csv-fails", help="lokāls .csv.gz fails (testiem vai jau lejupielādētam eksportam)")
        parser.add_argument("--jsonl-fails", help="lokāls .jsonl.gz fails (testiem vai jau lejupielādētam eksportam)")

    def lejupieladet(self, valsts, lapa):
        parametri = urllib.parse.urlencode({
            "countries_tags_en": valsts, "fields": OFF_LAUKI, "page_size": LAPAS_IZMERS,
            "page": lapa, "sort_by": "created_t",
        })
        pieprasijums = urllib.request.Request(f"{OFF_SEARCH_URL}?{parametri}", headers={"User-Agent": USER_AGENT})
        for meginajums in range(MEGINAJUMI):
            try:
                with urllib.request.urlopen(pieprasijums, timeout=60) as atbilde:
                    return json.load(atbilde)
            except Exception as e:  # tīkla kļūda vai 503 (serveris pārslogots) - gaida arvien ilgāk
                if meginajums == MEGINAJUMI - 1:
                    raise CommandError(
                        f"Neizdevās lejupielādēt {lapa}. lapu: {e}. Palaidiet importu vēlreiz vēlāk - "
                        f"tas turpināsies no {lapa}. lapas.") from e
                gaidit = min(30 * 2 ** meginajums, 300)
                self.stdout.write(f"  kļūda ({e}), mēģina vēlreiz pēc {gaidit} s...")
                time.sleep(gaidit)

    def saglabat(self, db, produkti, kodi=None):
        operacijas, izlaisti = [], 0
        for p in produkti:
            doc = parveidot(p)
            if doc is None:
                izlaisti += 1
                continue
            doc["atjaunots"] = timezone.now()
            if kodi is not None:
                kodi.add(doc["svitrkods"])
            operacijas.append(UpdateOne(
                {"svitrkods": doc["svitrkods"]},
                {"$set": doc, "$setOnInsert": {"izveidots": timezone.now()},
                 # iepriekš kļūdaini atzīmētam "alkoholam" (piem., kečupam) noņem alkohola %
                 **({} if "alkohols_proc" in doc else {"$unset": {"alkohols_proc": ""}})},
                upsert=True,
            ))
        if operacijas:
            db.produkti.bulk_write(operacijas, ordered=False)
        return len(operacijas), izlaisti

    def no_eksporta(self, db, valsts, fails, url, lasitajs, izmers, kodi):
        if fails:
            straume = open(fails, "rb")
        else:
            self.stdout.write(f"Lejupielādē {url} ({izmers}, apstrāde notiek lejupielādes laikā)...")
            straume = urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": USER_AGENT}), timeout=120)
        ievietoti, izlaisti, partija, sakums = 0, 0, [], time.time()
        with straume, gzip.GzipFile(fileobj=straume) as gz:
            teksts = io.TextIOWrapper(gz, encoding="utf-8", errors="replace", newline="\n")

            def rindas():
                for nr, rinda in enumerate(teksts, 1):
                    if nr % 500000 == 0:
                        self.stdout.write(f"  apstrādātas {nr // 1000}k rindas, atrasti {ievietoti + len(partija)} "
                                          f"({time.time() - sakums:.0f} s)")
                    yield rinda

            for p in lasitajs(rindas(), valsts):
                partija.append(p)
                if len(partija) >= 500:
                    i, z = self.saglabat(db, partija, kodi)
                    ievietoti, izlaisti, partija = ievietoti + i, izlaisti + z, []
            i, z = self.saglabat(db, partija, kodi)
        return ievietoti + i, izlaisti + z

    def handle(self, *args, valsts, max_lapas, no_sakuma, api, csv, csv_fails, jsonl_fails, **options):
        db = get_db()
        izveidot_indeksus(db)
        if csv or csv_fails:
            ievietoti, izlaisti = self.no_eksporta(
                db, valsts, csv_fails, OFF_CSV_URL, csv_valsts_produkti, "~0,9 GB", None)
        elif not api:
            kodi = set()
            ievietoti, izlaisti = self.no_eksporta(
                db, valsts, jsonl_fails, OFF_JSONL_URL, jsonl_valsts_produkti, "~7 GB", kodi)
            # Pilns imports pabeigts - izņem Open Food Facts produktus bez pareiza nosaukuma
            # (piem., tikai lietuviski) vai kas vairs netiek pārdoti šajā valstī.
            if kodi:
                nonemti = db.produkti.delete_many({"avots": "openfoodfacts", "svitrkods": {"$nin": list(kodi)}}).deleted_count
                if nonemti:
                    self.stdout.write(f"No kataloga izņemti {nonemti} produkti bez latviska vai angliska nosaukuma")
        if not api:
            self.stdout.write(self.style.SUCCESS(
                f"Gatavs: saglabāti {ievietoti} produkti, izlaisti {izlaisti} (nav nosaukuma latviski/angliski vai kaloriju). "
                f"Katalogā no Open Food Facts kopā: {db.produkti.count_documents({'avots': 'openfoodfacts'})}"))
            return

        stavoklis = db.importa_stavoklis.find_one({"_id": valsts}) or {}
        lapa = 1 if no_sakuma else stavoklis.get("nakama_lapa", 1)
        if lapa > 1:
            self.stdout.write(f"Turpina iepriekšējo importu no {lapa}. lapas (--no-sakuma - sākt no jauna)")
        kopa, ievietoti, izlaisti = None, 0, 0
        while True:
            dati = self.lejupieladet(valsts, lapa)
            produkti = dati.get("products") or []
            if kopa is None:
                kopa = int(dati.get("count") or 0)
                lapu_skaits = -(-kopa // LAPAS_IZMERS)
                self.stdout.write(f"Open Food Facts: {kopa} produkti ({valsts}), {lapu_skaits} lapas")
            saglabati, z = self.saglabat(db, produkti)
            ievietoti, izlaisti = ievietoti + saglabati, izlaisti + z
            self.stdout.write(f"  {lapa}. lapa: saglabāti {saglabati}, kopā {ievietoti}")
            db.importa_stavoklis.update_one({"_id": valsts}, {"$set": {"nakama_lapa": lapa + 1}}, upsert=True)
            if not produkti or lapa * LAPAS_IZMERS >= kopa:
                db.importa_stavoklis.delete_one({"_id": valsts})  # viss importēts - nākamreiz no sākuma
                break
            if max_lapas and lapa >= max_lapas:
                break
            lapa += 1
            time.sleep(PAUZE_SEKUNDES)
        self.stdout.write(self.style.SUCCESS(
            f"Gatavs: saglabāti {ievietoti} produkti, izlaisti {izlaisti} (nav nosaukuma vai kaloriju). "
            f"Katalogā no Open Food Facts kopā: {db.produkti.count_documents({'avots': 'openfoodfacts'})}"))
