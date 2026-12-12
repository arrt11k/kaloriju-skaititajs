"""Open Food Facts datu pārveidošanas un importa testi (bez interneta - ar parauga atbildi)."""
from unittest import mock

from django.core.management import call_command
from django.test import SimpleTestCase, override_settings

from tracker.mongo import get_db, izveidot_indeksus
from tracker.off_imports import parveidot

TESTU_DB = "kaloriju_skaititajs_testi"

KARUMS = {
    "code": "4750050341405", "product_name": "Vanilla curd snack", "product_name_lv": "Biezpiena sieriņš vaniļas",
    "brands": "Kārums,Food Union", "categories_tags": ["en:dairies", "en:desserts"],
    "nutriments": {"energy-kcal_100g": 394, "proteins_100g": 8.4, "fat_100g": 25, "carbohydrates_100g": 33.5},
    "quantity": "45 g",
}
ALUS = {
    "code": "4750142000011", "product_name": "Gaišais alus", "brands": "Aldaris", "categories_tags": ["en:beers"],
    "nutriments": {"energy_100g": 180, "alcohol_100g": 5.2}, "quantity": "0,5 l",
}


class ParveidosanasTesti(SimpleTestCase):
    def test_produkts_ar_zimolu(self):
        d = parveidot(KARUMS)
        self.assertEqual(d["nosaukums"], "Biezpiena sieriņš vaniļas (Kārums)")
        self.assertEqual(d["nosaukums_bez"], "biezpiena sierins vanilas (karums)")
        self.assertEqual((d["kcal_100g"], d["kategorija"], d["vieniba"], d["svitrkods"]),
                         (394, "Piena produkti un olas", "g", "4750050341405"))

    def test_alkohols_kj_un_ml(self):
        d = parveidot(ALUS)
        self.assertEqual((d["kcal_100g"], d["kategorija"], d["vieniba"], d["alkohols_proc"]), (43, "Alkohols", "ml", 5.2))

    def test_nepilnigi_dati_izlaisti(self):
        self.assertIsNone(parveidot({"code": "123", "product_name": "Bez kalorijām", "nutriments": {}}))
        self.assertIsNone(parveidot({"code": "", "product_name": "Bez koda", "nutriments": {"energy-kcal_100g": 50}}))


@override_settings(MONGODB_DB=TESTU_DB)
class ImportaTesti(SimpleTestCase):
    def setUp(self):
        get_db().client.drop_database(TESTU_DB)
        izveidot_indeksus()

    def tearDown(self):
        get_db().client.drop_database(TESTU_DB)

    def test_imports_neveido_dublikatus(self):
        atbilde = {"count": 3, "products": [KARUMS, ALUS, {"code": "1", "nutriments": {}}]}
        with mock.patch("tracker.management.commands.importet_produktus.Command.lejupieladet", return_value=atbilde):
            call_command("importet_produktus", stdout=mock.MagicMock())
            call_command("importet_produktus", stdout=mock.MagicMock())
        self.assertEqual(get_db().produkti.count_documents({"avots": "openfoodfacts"}), 2)
