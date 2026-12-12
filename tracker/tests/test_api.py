"""
REST API testi. Izmanto atsevišķu MongoDB testu datubāzi, kas tiek notīrīta pirms un pēc katra testa.
"""
from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from tracker.mongo import get_db, izveidot_indeksus

TESTU_DB = "kaloriju_skaititajs_testi"


@override_settings(MONGODB_DB=TESTU_DB)
class ApiTesti(TestCase):
    def setUp(self):
        self.db = get_db()
        self.db.client.drop_database(TESTU_DB)
        izveidot_indeksus(self.db)
        self.produkts_id = str(self.db.produkti.insert_one({
            "nosaukums": "Auzu pārslas", "nosaukums_mazie": "auzu pārslas", "kategorija": "Graudaugi",
            "kcal_100g": 372, "olbaltumvielas": 12.5, "tauki": 6.2, "oglhidrati": 61.8,
        }).inserted_id)
        self.lietotajs = User.objects.create_user("janis", password="Drosa-parole-123")
        self.klients = APIClient()
        self.klients.force_authenticate(self.lietotajs)
        self.sodien = timezone.localdate().isoformat()

    def tearDown(self):
        self.db.client.drop_database(TESTU_DB)

    def test_bez_pieslegsanas_piekluve_liegta(self):
        r = APIClient().get(f"/api/dienas/{self.sodien}/")
        self.assertEqual(r.status_code, 403)

    def test_produktu_meklesana(self):
        r = self.klients.get("/api/produkti/?q=auz")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()[0]["nosaukums"], "Auzu pārslas")
        self.assertEqual(self.klients.get("/api/produkti/?q=xyz").json(), [])

    def test_ediena_pievienosana_un_dzesana(self):
        r = self.klients.post(f"/api/dienas/{self.sodien}/edieni/",
                              {"produkts_id": self.produkts_id, "grami": 60, "edienreize": "brokastis"}, format="json")
        self.assertEqual(r.status_code, 201)
        dati = r.json()
        self.assertEqual(dati["uznemts"], 223)
        self.assertEqual(dati["atlicis"], 2200 - 223)
        ieraksts = dati["edienreizes"]["brokastis"]["edieni"][0]
        # Dati glabājas MongoDB kā iegults masīvs dienas dokumentā
        doc = self.db.dienas.find_one({"lietotajs": self.lietotajs.id, "datums": self.sodien})
        self.assertEqual(len(doc["edieni"]), 1)

        r = self.klients.delete(f"/api/dienas/{self.sodien}/edieni/{ieraksts['id']}/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["uznemts"], 0)

    def test_nederigi_dati(self):
        r = self.klients.post(f"/api/dienas/{self.sodien}/edieni/",
                              {"produkts_id": self.produkts_id, "grami": -5, "edienreize": "naktiskais"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("grami", r.json())
        self.assertIn("edienreize", r.json())
        self.assertEqual(self.klients.get("/api/dienas/2026-13-45/").status_code, 400)

    def test_aktivitate_un_statistikas_agregacija(self):
        vakar = (timezone.localdate() - timedelta(days=1)).isoformat()
        self.klients.put("/api/profils/", {"svars": 80, "augums": 180, "vecums": 30, "dzimums": "v",
                                           "limenis": "viegla", "dienas_merkis": 2500}, format="json")
        self.klients.post(f"/api/dienas/{vakar}/aktivitates/", {"veids": "skriesana", "minutes": 30}, format="json")
        self.klients.post(f"/api/dienas/{vakar}/edieni/",
                          {"produkts_id": self.produkts_id, "grami": 100, "edienreize": "pusdienas"}, format="json")
        s = self.klients.get("/api/statistika/?dienas=7").json()
        self.assertEqual(len(s["dienas"]), 7)
        vakar_rinda = next(d for d in s["dienas"] if d["datums"] == vakar)
        self.assertEqual(vakar_rinda["uznemts"], 372)
        self.assertEqual(vakar_rinda["sadedzinats"], 392)
        self.assertEqual(s["top_produkti"][0]["nosaukums"], "Auzu pārslas")
        self.assertEqual(s["merkis"], 2500)

    def test_produktu_pievieno_tikai_administrators(self):
        jauns = {"nosaukums": "Kivi", "kategorija": "Augļi un ogas", "kcal_100g": 61}
        self.assertEqual(self.klients.post("/api/produkti/", jauns, format="json").status_code, 403)
        admins = User.objects.create_superuser("admins", password="Admina-parole-123")
        self.klients.force_authenticate(admins)
        r = self.klients.post("/api/produkti/", jauns, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(self.klients.delete(f"/api/produkti/{r.json()['id']}/").status_code, 204)


    def test_udens_merkis_profila(self):
        r = self.klients.get(f"/api/dienas/{self.sodien}/")
        self.assertEqual(r.json()["udens_merkis"], 8)
        profils = {"svars": 70, "augums": 175, "vecums": 25, "dzimums": "s", "limenis": "viegla",
                   "dienas_merkis": 2000, "udens_merkis": 5}
        self.assertEqual(self.klients.put("/api/profils/", profils, format="json").status_code, 200)
        r = self.klients.put(f"/api/dienas/{self.sodien}/udens/", {"glazes": 3}, format="json")
        self.assertEqual((r.json()["udens"], r.json()["udens_merkis"]), (3, 5))
        profils["udens_merkis"] = 0
        self.assertEqual(self.klients.put("/api/profils/", profils, format="json").status_code, 400)

    def test_skidrumi_mililitros(self):
        piena_id = str(self.db.produkti.insert_one({
            "nosaukums": "Piens 2%", "nosaukums_mazie": "piens 2%", "kategorija": "Piena produkti un olas",
            "kcal_100g": 50, "olbaltumvielas": 3.3, "tauki": 2.0, "oglhidrati": 4.8,
        }).inserted_id)
        produkti = {p["nosaukums"]: p for p in self.klients.get("/api/produkti/?q=").json()}
        self.assertEqual(produkti["Piens 2%"]["vieniba"], "ml")
        self.assertEqual(produkti["Auzu pārslas"]["vieniba"], "g")
        r = self.klients.post(f"/api/dienas/{self.sodien}/edieni/",
                              {"produkts_id": piena_id, "grami": 250, "edienreize": "brokastis"}, format="json")
        ediens = r.json()["edienreizes"]["brokastis"]["edieni"][0]
        self.assertEqual((ediens["vieniba"], ediens["kcal"]), ("ml", 125))


    def test_cigaretes_un_alkohols(self):
        alus_id = str(self.db.produkti.insert_one({
            "nosaukums": "Alus gaišais 5%", "nosaukums_mazie": "alus gaišais 5%", "kategorija": "Alkohols",
            "kcal_100g": 43, "vieniba": "ml", "alkohols_proc": 5.0,
        }).inserted_id)
        self.klients.post(f"/api/dienas/{self.sodien}/edieni/",
                          {"produkts_id": alus_id, "grami": 500, "edienreize": "vakarinas"}, format="json")
        r = self.klients.put(f"/api/dienas/{self.sodien}/cigaretes/", {"skaits": 4}, format="json")
        k = r.json()["kaitigie"]
        self.assertEqual((k["cigaretes"], k["dzives_minutes"], k["alkohola_vienibas"]), (4, 80, 2.0))
        st = self.klients.get("/api/statistika/?dienas=7").json()["kaitigie"]
        self.assertEqual((st["cigaretes"], st["alkohola_kcal"]), (4, 138))
        self.assertEqual(self.klients.put(f"/api/dienas/{self.sodien}/cigaretes/", {"skaits": -1}, format="json").status_code, 400)

    def test_katalogs_pa_lapam_un_meklesana_bez_garumzimem(self):
        self.db.produkti.insert_many([
            {"nosaukums": f"Produkts {i:03d}", "nosaukums_mazie": f"produkts {i:03d}", "nosaukums_bez": f"produkts {i:03d}",
             "kategorija": "Testi", "kcal_100g": i} for i in range(120)
        ] + [{"nosaukums": "Biezpiena sieriņš (Kārums)", "nosaukums_mazie": "biezpiena sieriņš (kārums)",
              "nosaukums_bez": "biezpiena sierins (karums)", "kategorija": "Saldumi", "kcal_100g": 394, "svitrkods": "4750050341405"}])
        r = self.klients.get("/api/katalogs/?kategorija=Testi&lapa=3").json()
        self.assertEqual((r["kopa"], len(r["produkti"])), (120, 20))
        self.assertEqual(self.klients.get("/api/katalogs/?q=karums").json()["kopa"], 1)
        self.assertEqual(self.klients.get("/api/produkti/?q=4750050341405").json()[0]["kcal_100g"], 394)


@override_settings(MONGODB_DB=TESTU_DB)
class LapuTesti(TestCase):
    def test_registracija_saglaba_svaru_un_udeni(self):
        get_db().client.drop_database(TESTU_DB)
        r = self.client.post("/registreties/", {
            "username": "peteris", "email": "peteris@example.com", "svars": 90, "udens_merkis": 11,
            "password1": "Ziema-Kakis-2026", "password2": "Ziema-Kakis-2026",
        })
        self.assertRedirects(r, "/profils/")
        profils = self.client.get("/api/profils/").json()
        self.assertEqual((profils["svars"], profils["udens_merkis"]), (90, 11))
        get_db().client.drop_database(TESTU_DB)


    def test_lapas_prasa_pieslegsanos(self):
        r = self.client.get("/")
        self.assertRedirects(r, "/pieslegties/?next=/")

    def test_lapas_atveras(self):
        self.client.force_login(User.objects.create_user("anna", password="Drosa-parole-123"))
        for url in ["/", "/statistika/", "/produkti/", "/profils/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)
