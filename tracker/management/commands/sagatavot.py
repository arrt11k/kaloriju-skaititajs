"""
python manage.py sagatavot

Sagatavo MongoDB (indeksi, produktu katalogs) un izveido administratora kontu
no vides mainīgajiem DJANGO_SUPERUSER_USERNAME un DJANGO_SUPERUSER_PASSWORD.
"""
import os

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from tracker.mongo import get_db, izveidot_indeksus
from pymongo import UpdateOne

from tracker.off_imports import MIN_ALKOHOLS_PROC, pilns_nosaukums
from tracker.produkti_sakuma import ALKOHOLA_PROC, PRODUKTI, SKIDRUMI, bez_diakritikas, vieniba


class Command(BaseCommand):
    help = "Sagatavo MongoDB datubāzi un administratora kontu"

    def handle(self, *args, **options):
        db = get_db()
        db.command("ping")
        self.stdout.write(f"MongoDB pieslēgums: OK (datubāze '{db.name}')")

        izveidot_indeksus(db)
        self.stdout.write("Indeksi izveidoti")

        # Pievieno tikai tos produktus, kuru katalogā vēl nav (pēc nosaukuma).
        # Esošie produkti un lietotāju dati netiek mainīti.
        esosie = set(db.produkti.distinct("nosaukums_mazie"))
        jauni = [
            {
                "nosaukums": n, "nosaukums_mazie": n.lower(), "nosaukums_bez": bez_diakritikas(n), "kategorija": kat, "kcal_100g": kcal,
                "olbaltumvielas": o, "tauki": t, "oglhidrati": og, "vieniba": vieniba(n), "alkohols_proc": ALKOHOLA_PROC.get(n, 0), "izveidots": timezone.now(),
            }
            for n, kat, kcal, o, t, og in PRODUKTI
            if n.lower() not in esosie
        ]
        if jauni:
            db.produkti.insert_many(jauni)
            self.stdout.write(f"Produktu katalogā pievienoti {len(jauni)} jauni produkti")
        else:
            self.stdout.write("Produktu katalogs ir aktuāls")

        # Pašu kataloga produktu kategorijas atbilstoši produkti_sakuma.py (ja tās ir mainītas)
        for n, kat, *_ in PRODUKTI:
            db.produkti.update_many({"nosaukums": n, "avots": {"$exists": False}, "kategorija": {"$ne": kat}},
                                    {"$set": {"kategorija": kat}})
        # Kļūdaini par alkoholu atzīmēti produkti (kečups, deserti u. c. ar alkohola % <= 1,2)
        db.produkti.update_many(
            {"avots": "openfoodfacts", "kategorija": "Alkohols", "$or": [
                {"alkohols_proc": {"$exists": False}}, {"alkohols_proc": {"$lte": MIN_ALKOHOLS_PROC}}]},
            {"$set": {"kategorija": "Veikalu produkti", "vieniba": "g"}, "$unset": {"alkohols_proc": ""}})

        # Mērvienības esošajiem produktiem: šķidrumiem ml, pārējiem g (ja vēl nav norādīta)
        db.produkti.update_many({"nosaukums": {"$in": sorted(SKIDRUMI)}, "vieniba": {"$ne": "ml"}}, {"$set": {"vieniba": "ml"}})
        db.produkti.update_many({"vieniba": {"$exists": False}}, {"$set": {"vieniba": "g"}})

        # Meklēšanas lauks bez garumzīmēm produktiem, kam tā vēl nav
        trukst = [
            UpdateOne({"_id": p["_id"]}, {"$set": {"nosaukums_bez": bez_diakritikas(p["nosaukums"])}})
            for p in db.produkti.find({"nosaukums_bez": {"$exists": False}}, {"nosaukums": 1})
        ]
        if trukst:
            db.produkti.bulk_write(trukst, ordered=False)
            self.stdout.write(f"Meklēšanas lauks papildināts {len(trukst)} produktiem")

        # Open Food Facts produktu nosaukumu sakārtošana (&quot;, pēdiņas, artikulu numuri u. c.)
        labojumi = []
        for p in db.produkti.find({"avots": "openfoodfacts"}, {"nosaukums": 1, "zimols": 1}):
            vecais, zimols = p.get("nosaukums") or "", p.get("zimols") or ""
            bez_zimola = vecais
            if zimols and vecais.endswith(f"({zimols})"):
                bez_zimola = vecais[: -len(zimols) - 2]
            jaunais = pilns_nosaukums(bez_zimola, zimols)
            if jaunais and jaunais != vecais:
                labojumi.append(UpdateOne({"_id": p["_id"]}, {"$set": {
                    "nosaukums": jaunais, "nosaukums_mazie": jaunais.lower(), "nosaukums_bez": bez_diakritikas(jaunais),
                }}))
        if labojumi:
            db.produkti.bulk_write(labojumi, ordered=False)
            self.stdout.write(f"Sakārtoti {len(labojumi)} produktu nosaukumi")

        vards = os.getenv("DJANGO_SUPERUSER_USERNAME")
        parole = os.getenv("DJANGO_SUPERUSER_PASSWORD")
        if vards and parole:
            if User.objects.filter(username=vards).exists():
                self.stdout.write(f"Administrators '{vards}' jau eksistē")
            else:
                User.objects.create_superuser(vards, os.getenv("DJANGO_SUPERUSER_EMAIL", ""), parole)
                self.stdout.write(f"Izveidots administrators '{vards}'")
        else:
            self.stdout.write("Administratora dati .env failā nav norādīti - izlaists")

        self.stdout.write(self.style.SUCCESS("Gatavs"))
