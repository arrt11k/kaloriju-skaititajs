"""
python manage.py demo_dati <lietotājvārds> [--dienas 14]

Aizpilda norādītā lietotāja pēdējās dienas ar parauga ēdieniem un aktivitātēm,
lai demonstrācijā būtu redzama statistika.
"""
import random
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from tracker import repository as repo
from tracker.mongo import get_db

EDIENKARTE = {  # (produkts, min g, max g)
    "brokastis": [("Auzu pārslas", 70, 100), ("Banāns", 110, 140), ("Kafija ar pienu", 200, 250), ("Ola", 50, 110), ("Rupjmaize", 60, 100), ("Biezpiens 5%", 100, 180)],
    "pusdienas": [("Vistas fileja (cepta)", 150, 220), ("Griķi (vārīti)", 200, 280), ("Kartupeļi (vārīti)", 220, 320), ("Borščs", 250, 350), ("Gurķis", 80, 120), ("Pelēkie zirņi ar speķi", 200, 300)],
    "vakarinas": [("Siers (holandes)", 30, 50), ("Lasis (cepts)", 150, 200), ("Rīsi (vārīti)", 200, 280), ("Brokoļi", 100, 150), ("Makaroni (vārīti)", 220, 300), ("Tomāts", 80, 150)],
    "uzkodas": [("Ābols", 120, 180), ("Grieķu jogurts", 120, 170), ("Valrieksti", 30, 50), ("Melnā šokolāde", 25, 50), ("Biezpiena sieriņš", 40, 45)],
}


class Command(BaseCommand):
    help = "Ievieto demonstrācijas datus norādītajam lietotājam"

    def add_arguments(self, parser):
        parser.add_argument("lietotajvards")
        parser.add_argument("--dienas", type=int, default=14)

    def handle(self, *args, lietotajvards, dienas, **options):
        try:
            lietotajs = User.objects.get(username=lietotajvards)
        except User.DoesNotExist as e:
            raise CommandError(f"Lietotājs '{lietotajvards}' neeksistē") from e
        db = get_db()
        produkti = {p["nosaukums"]: p for p in db.produkti.find()}
        if not produkti:
            raise CommandError("Produktu katalogs ir tukšs - vispirms palaidiet 'python manage.py sagatavot'")
        rnd = random.Random(42)
        sodien = timezone.localdate()
        db.dienas.delete_many({"lietotajs": lietotajs.id})
        repo.saglabat_profilu(lietotajs.id, {"svars": 78, "augums": 180, "vecums": 29, "dzimums": "v", "limenis": "viegla", "dienas_merkis": 2300})
        for i in range(dienas, -1, -1):
            datums = (sodien - timedelta(days=i)).isoformat()
            # Šodienai - tikai brokastis un pusdienas, lai būtu redzams "atlicis"
            edienreizes = list(EDIENKARTE.items())[:2] if i == 0 else EDIENKARTE.items()
            for edienreize, saraksts in edienreizes:
                for nosaukums, no, lidz in rnd.sample(saraksts, k=3 if edienreize != "uzkodas" else 2):
                    repo.pievienot_edienu(lietotajs.id, datums, produkti[nosaukums], rnd.randint(no, lidz) // 10 * 10, edienreize)
            if i > 0 and rnd.random() < 0.7:
                repo.pievienot_aktivitati(lietotajs.id, datums, rnd.choice(["solosana", "skriesana", "ritenbrauksana", "speka_trenins"]), rnd.choice([20, 30, 45, 60]))
            repo.iestatit_udeni(lietotajs.id, datums, 3 if i == 0 else rnd.randint(4, 8))
        self.stdout.write(self.style.SUCCESS(f"Ievietoti dati par {dienas} dienām lietotājam '{lietotajvards}'"))
