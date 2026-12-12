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
    "code": "4750142000011", "lang": "lv", "product_name": "Gaišais alus", "brands": "Aldaris", "categories_tags": ["en:beers"],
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
            call_command("importet_produktus", "--api", stdout=mock.MagicMock())
            call_command("importet_produktus", "--api", stdout=mock.MagicMock())
        self.assertEqual(get_db().produkti.count_documents({"avots": "openfoodfacts"}), 2)

    def test_parrauts_imports_turpinas(self):
        lapas = []

        def lejupieladet(_self, valsts, lapa):
            lapas.append(lapa)
            if lapa == 2 and len(lapas) == 2:
                from django.core.management.base import CommandError
                raise CommandError("503")
            return {"count": 250, "products": [dict(KARUMS, code=str(4750000000000 + lapa))]}

        with mock.patch("tracker.management.commands.importet_produktus.Command.lejupieladet", lejupieladet), \
                mock.patch("tracker.management.commands.importet_produktus.time.sleep"):
            with self.assertRaises(Exception):
                call_command("importet_produktus", "--api", stdout=mock.MagicMock())
            call_command("importet_produktus", "--api", stdout=mock.MagicMock())
        self.assertEqual(lapas, [1, 2, 2, 3])
        self.assertIsNone(get_db().importa_stavoklis.find_one({"_id": "latvia"}))

    def test_csv_eksports(self):
        import gzip
        import tempfile
        kolonnas = ["code", "product_name", "brands", "categories_tags", "countries_tags", "quantity",
                    "energy-kcal_100g", "proteins_100g", "fat_100g", "carbohydrates_100g", "alcohol_100g"]
        rindas = [
            ["4750050341405", "Biezpiena sieriņš", "Kārums", "en:dairies", "en:latvia,en:lithuania", "45 g", "394", "8.4", "25", "33.5", ""],
            ["4750142000011", "Gaišais alus", "Aldaris", "en:beers", "en:latvia", "0,5 l", "43", "0.5", "0", "3.6", "5.2"],
            ["3017620422003", "Nutella", "Ferrero", "en:spreads", "en:france", "400 g", "539", "6.3", "30.9", "57.5", ""],
            ["1234567890123", "Piemins par en:latvia tekstā", "X", "", "en:estonia", "", "100", "", "", "", ""],
        ]
        with tempfile.NamedTemporaryFile(suffix=".csv.gz", delete=False) as f:
            with gzip.open(f, "wt", encoding="utf-8") as gz:
                gz.write("\t".join(kolonnas) + "\n")
                for r in rindas:
                    gz.write("\t".join(r) + "\n")
        call_command("importet_produktus", "--csv-fails", f.name, stdout=mock.MagicMock())
        db = get_db()
        self.assertEqual(db.produkti.count_documents({"avots": "openfoodfacts"}), 2)
        self.assertEqual(db.produkti.find_one({"svitrkods": "4750142000011"})["kategorija"], "Alkohols")

    def test_jsonl_eksports_latviski_nosaukumi(self):
        import gzip
        import json
        import tempfile
        db = get_db()
        db.produkti.insert_one({"nosaukums": "Vecs lietuviešu produkts", "avots": "openfoodfacts", "svitrkods": "4770000000001"})
        db.produkti.insert_one({"nosaukums": "Rupjmaize", "kategorija": "Maize"})  # pašu katalogs netiek aiztikts
        produkti = [
            {"code": "4750050341405", "lang": "lt", "product_name": "Varškės sūrelis", "product_name_lv": "Biezpiena sieriņš",
             "brands": "Kārums", "countries_tags": ["en:latvia"], "nutriments": {"energy-kcal_100g": 394}},
            {"code": "4770405229134", "lang": "lt", "product_name": "Akvilė lengvai gazuotas vanduo",
             "brands": "Akvilė", "countries_tags": ["en:latvia"], "nutriments": {"energy-kcal_100g": 0}},
            {"code": "5410041435702", "lang": "fr", "product_name": "TUC Original biscuits", "product_name_en": "TUC Original",
             "brands": "TUC", "countries_tags": ["en:latvia"], "nutriments": {"energy-kcal_100g": 480}},
            {"code": "3017620422003", "lang": "fr", "product_name": "Nutella", "countries_tags": ["en:france"],
             "nutriments": {"energy-kcal_100g": 539}},
        ]
        with tempfile.NamedTemporaryFile(suffix=".jsonl.gz", delete=False) as f:
            with gzip.open(f, "wt", encoding="utf-8") as gz:
                for p in produkti:
                    gz.write(json.dumps(p, ensure_ascii=False) + "\n")
        call_command("importet_produktus", "--jsonl-fails", f.name, stdout=mock.MagicMock())
        nosaukumi = sorted(p["nosaukums"] for p in db.produkti.find({"avots": "openfoodfacts"}))
        self.assertEqual(nosaukumi, ["Biezpiena sieriņš (Kārums)", "TUC Original"])
        self.assertTrue(db.produkti.find_one({"nosaukums": "Rupjmaize"}))


class NosaukumuTirisanasTesti(SimpleTestCase):
    def test_html_simboli_un_pedinas(self):
        from tracker.off_imports import pilns_nosaukums
        self.assertEqual(pilns_nosaukums("&quot;Gotiņa&quot; Konfektes Saldējums", "Mājas"), "Gotiņa Konfektes Saldējums (Mājas)")
        self.assertEqual(pilns_nosaukums("&amp;quot;Schüttelbrot&amp;quot; cepumi", ""), "Schüttelbrot cepumi")
        self.assertEqual(pilns_nosaukums("';Latvijas graudu maize'; kliju", "Latvijas maiznieks"), "Latvijas graudu maize kliju (Latvijas maiznieks)")

    def test_artikuli_un_lielie_burti(self):
        from tracker.off_imports import notirit_nosaukumu
        self.assertEqual(notirit_nosaukumu("098230 TUC Original"), "TUC Original")
        self.assertEqual(notirit_nosaukumu("03.08.27 EX"), "")
        self.assertEqual(notirit_nosaukumu("+ imunitetas kiwi"), "Imunitetas kiwi")
        self.assertEqual(notirit_nosaukumu("PIENS 2,5%"), "Piens 2,5%")
        self.assertEqual(notirit_nosaukumu("1.5% piens"), "1.5% piens")
        self.assertEqual(notirit_nosaukumu("McDonald's burger"), "McDonald's burger")

    def test_cipsi_ir_uzkodas(self):
        p = parveidot({"code": "5053990101597", "product_name": "Sour Cream Chips", "brands": "Pringles",
                       "categories_tags": ["en:cereals-and-potatoes", "en:salty-snacks"],
                       "nutriments": {"energy-kcal_100g": 517}})
        self.assertEqual(p["kategorija"], "Saldumi un uzkodas")


class KategorijuTesti(SimpleTestCase):
    def kat(self, birkas, alkohols=None):
        n = {"energy-kcal_100g": 100}
        if alkohols is not None:
            n["alcohol_100g"] = alkohols
        return parveidot({"code": "4750000000001", "lang": "lv", "product_name": "Produkts",
                          "categories_tags": birkas, "nutriments": n})["kategorija"]

    def test_kecups_un_deserts_nav_alkohols(self):
        self.assertEqual(self.kat(["en:condiments", "en:sauces", "en:ketchup"], 0.1), "Eļļas un mērces")
        self.assertEqual(self.kat(["en:desserts", "en:chocolate-desserts"], 0.3), "Saldumi un uzkodas")
        self.assertEqual(self.kat([], 5), "Veikalu produkti")

    def test_alkohols(self):
        self.assertEqual(self.kat(["en:beverages", "en:alcoholic-beverages", "en:beers"], 5), "Alkohols")
        self.assertEqual(self.kat(["en:beverages", "en:non-alcoholic-beverages", "en:non-alcoholic-beers", "en:beers"], 0.4), "Dzērieni")
        self.assertEqual(self.kat(["en:beverages"], 4.5), "Alkohols")

    def test_saurakas_grupas_uzvar(self):
        self.assertEqual(self.kat(["en:dairies", "en:frozen-foods", "en:desserts", "en:ice-creams"]), "Saldumi un uzkodas")
        self.assertEqual(self.kat(["en:plant-based-foods", "en:cereals-and-potatoes", "en:potatoes", "en:salty-snacks", "en:crisps"]), "Saldumi un uzkodas")
        self.assertEqual(self.kat(["en:frozen-foods", "en:meals", "en:pizzas"]), "Pusfabrikāti")
        self.assertEqual(self.kat(["en:meals", "en:soups"]), "Gatavie ēdieni")
        self.assertEqual(self.kat(["en:frozen-foods", "en:dumplings", "en:meat-based-products"]), "Pusfabrikāti")
        self.assertEqual(self.kat(["en:frozen-foods", "en:vegetables", "en:frozen-vegetables"]), "Dārzeņi")
        self.assertEqual(self.kat(["en:dairies", "en:milks", "en:beverages", "en:dairy-drinks"]), "Piena produkti un olas")
        self.assertEqual(self.kat(["en:breads", "en:rye-breads"]), "Maize")
