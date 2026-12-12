"""
python manage.py importet_produktus [--valsts latvia] [--max-lapas 0]

Lejupielādē no Open Food Facts visus produktus, kas tiek pārdoti norādītajā valstī,
un ieraksta tos produktu katalogā MongoDB. Produkts tiek identificēts pēc svītrkoda,
tāpēc atkārtota palaišana atjaunina esošos produktus, nevis dublē tos.

Open Food Facts atļauj ne vairāk par 10 meklēšanas pieprasījumiem minūtē, tāpēc starp lapām
tiek gaidītas 10 sekundes, bet pie kļūdas 503 (serveris pārslogots) - arvien ilgāk (līdz 5 min).
Ja imports tomēr tiek pārtraukts, nākamā palaišana turpina no tās lapas, kur tas apstājās
(stāvoklis glabājas kolekcijā "importa_stavoklis"). --no-sakuma sāk visu no jauna.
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
PAUZE_SEKUNDES = 10
MEGINAJUMI = 10
USER_AGENT = "KalorijuSkaititajs/1.0 (TSI kursa darbs; https://github.com/arrt11k/kaloriju-skaititajs)"


class Command(BaseCommand):
    help = "Importē produktus no Open Food Facts (pēc noklusējuma - Latvijā pārdotos)"

    def add_arguments(self, parser):
        parser.add_argument("--valsts", default="latvia")
        parser.add_argument("--max-lapas", type=int, default=0, help="0 = visas lapas")
        parser.add_argument("--no-sakuma", action="store_true", help="neturpināt iepriekšējo importu")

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

    def handle(self, *args, valsts, max_lapas, no_sakuma, **options):
        db = get_db()
        izveidot_indeksus(db)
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
