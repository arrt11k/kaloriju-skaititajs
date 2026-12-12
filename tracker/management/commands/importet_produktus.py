"""
python manage.py importet_produktus [--valsts latvia] [--max-lapas 0]

Lejupielādē no Open Food Facts visus produktus, kas tiek pārdoti norādītajā valstī,
un ieraksta tos produktu katalogā MongoDB. Produkts tiek identificēts pēc svītrkoda,
tāpēc atkārtota palaišana atjaunina esošos produktus, nevis dublē tos.

Open Food Facts atļauj ne vairāk par 10 meklēšanas pieprasījumiem minūtē,
tāpēc starp lapām tiek gaidītas 7 sekundes.
"""
import json
import time
import urllib.parse
import urllib.request

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from pymongo import UpdateOne

from tracker.mongo import get_db, izveidot_indeksus
from tracker.off_imports import OFF_LAUKI, OFF_SEARCH_URL, parveidot

LAPAS_IZMERS = 100
PAUZE_SEKUNDES = 7
USER_AGENT = "KalorijuSkaititajs/1.0 (TSI kursa darbs; https://github.com/arrt11k/kaloriju-skaititajs)"


class Command(BaseCommand):
    help = "Importē produktus no Open Food Facts (pēc noklusējuma - Latvijā pārdotos)"

    def add_arguments(self, parser):
        parser.add_argument("--valsts", default="latvia")
        parser.add_argument("--max-lapas", type=int, default=0, help="0 = visas lapas")

    def lejupieladet(self, valsts, lapa):
        parametri = urllib.parse.urlencode({
            "countries_tags_en": valsts, "fields": OFF_LAUKI, "page_size": LAPAS_IZMERS,
            "page": lapa, "sort_by": "created_t",
        })
        pieprasijums = urllib.request.Request(f"{OFF_SEARCH_URL}?{parametri}", headers={"User-Agent": USER_AGENT})
        for meginajums in range(4):
            try:
                with urllib.request.urlopen(pieprasijums, timeout=60) as atbilde:
                    return json.load(atbilde)
            except Exception as e:  # tīkla kļūda vai 503 (pārsniegts limits) - pagaidām un mēģinām vēlreiz
                if meginajums == 3:
                    raise CommandError(f"Neizdevās lejupielādēt {lapa}. lapu: {e}") from e
                self.stdout.write(f"  kļūda ({e}), mēģina vēlreiz pēc 30 s...")
                time.sleep(30)

    def handle(self, *args, valsts, max_lapas, **options):
        db = get_db()
        izveidot_indeksus(db)
        lapa, kopa, ievietoti, izlaisti = 1, None, 0, 0
        while True:
            dati = self.lejupieladet(valsts, lapa)
            produkti = dati.get("products") or []
            if kopa is None:
                kopa = int(dati.get("count") or 0)
                lapu_skaits = -(-kopa // LAPAS_IZMERS)
                self.stdout.write(f"Open Food Facts: {kopa} produkti ({valsts}), {lapu_skaits} lapas")
            operacijas = []
            for p in produkti:
                doc = parveidot(p)
                if doc is None:
                    izlaisti += 1
                    continue
                doc["atjaunots"] = timezone.now()
                operacijas.append(UpdateOne(
                    {"svitrkods": doc["svitrkods"]},
                    {"$set": doc, "$setOnInsert": {"izveidots": timezone.now()}},
                    upsert=True,
                ))
            if operacijas:
                db.produkti.bulk_write(operacijas, ordered=False)
                ievietoti += len(operacijas)
            self.stdout.write(f"  {lapa}. lapa: saglabāti {len(operacijas)}, kopā {ievietoti}")
            if not produkti or lapa * LAPAS_IZMERS >= kopa or (max_lapas and lapa >= max_lapas):
                break
            lapa += 1
            time.sleep(PAUZE_SEKUNDES)
        self.stdout.write(self.style.SUCCESS(
            f"Gatavs: saglabāti {ievietoti} produkti, izlaisti {izlaisti} (nav nosaukuma vai kaloriju)"))
