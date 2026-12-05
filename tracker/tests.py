from datetime import date

from django.test import TestCase

from .models import Aktivitate, Ediens, Produkts, Profils


class KalorijuTesti(TestCase):
    def setUp(self):
        self.produkts = Produkts.objects.create(nosaukums="Testa produkts", kcal_100g=200)

    def test_ediena_kalorijas(self):
        e = Ediens(produkts=self.produkts, grami=150)
        self.assertEqual(e.kcal, 300)

    def test_sadedzinatas_kalorijas(self):
        # skriešana 30 min, 70 kg: 9.8 * 70 * 0.5 = 343
        a = Aktivitate(veids="skriesana", minutes=30)
        self.assertEqual(a.aprekinat_kcal(70), 343)

    def test_profils_tiek_izveidots(self):
        p = Profils.get()
        self.assertEqual(p.dienas_merkis, 2200)

    def test_pievienot_ediens_caur_formu(self):
        r = self.client.post("/ediens/pievienot/?d=2026-12-01",
                             {"edienreize": "pusdienas", "produkts": self.produkts.pk, "grami": 50})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Ediens.objects.get().datums, date(2026, 12, 1))

    def test_nepareiza_forma_neko_nesaglaba(self):
        self.client.post("/ediens/pievienot/", {"edienreize": "pusdienas", "grami": ""})
        self.assertEqual(Ediens.objects.count(), 0)

    def test_lapas_atveras(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/vesture/").status_code, 200)
        self.assertEqual(self.client.get("/?d=nav-datums").status_code, 200)
