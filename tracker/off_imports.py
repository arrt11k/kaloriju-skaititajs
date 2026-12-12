"""
Produktu imports no Open Food Facts (https://world.openfoodfacts.org) - atvērtas produktu datubāzes,
kurā ir arī Latvijas veikalos (Rimi, Maxima, Lidl, Mego u. c.) pārdotie produkti ar svītrkodiem.

Dati ir pieejami ar Open Database License (ODbL). Šajā modulī ir tikai datu pārveidošana,
lai to varētu pārbaudīt testos bez interneta; lejupielādi veic komanda importet_produktus.
"""

import html
import re

from .produkti_sakuma import bez_diakritikas

OFF_SEARCH_URL = "https://world.openfoodfacts.org/api/v2/search"
# Pilnais datu eksports (~0,9 GB gzip, tabulācijas atdalīts CSV) - bez pieprasījumu limitiem
OFF_CSV_URL = "https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz"
# Pilnais JSONL eksports - satur nosaukumus visās valodās (product_name_lv u. c.)
OFF_JSONL_URL = "https://static.openfoodfacts.org/data/openfoodfacts-products.jsonl.gz"
# Nosaukumu valodas, kuras rādām lietotājiem (latviešu, tad angļu)
LABAS_VALODAS = ("lv", "en")
# Burti, kas ir lietuviešu, igauņu, poļu u. c. valodās, bet nav latviešu vai angļu nosaukumos
_SVESI_BURTI_RE = re.compile(r"[ėĖųŲįĮąĄęĘõÕłŁśŚźŹżŻćĆńŃřŘěĚůŮ\u0400-\u04FF]")
CSV_UZTURVIELAS = ("energy-kcal_100g", "energy_100g", "proteins_100g", "fat_100g", "carbohydrates_100g", "alcohol_100g")
OFF_LAUKI = ",".join([
    "code", "product_name", "product_name_lv", "product_name_en", "brands",
    "categories_tags", "nutriments", "quantity", "product_quantity_unit", "stores",
])

# Open Food Facts kategoriju birkas -> mūsu kategorijas. Secība ir svarīga: pirmā atbilstība uzvar,
# tāpēc šaurākas grupas (saldējums, čipsi, mērces, gatavie ēdieni) ir pirms plašākām (piena produkti,
# kartupeļi, dārzeņi). Alkohols tiek noteikts atsevišķi (_ir_alkohols).
KATEGORIJU_KARTE = [
    (("en:chocolates", "en:candies", "en:confectioneries", "en:biscuits-and-cakes", "en:biscuits", "en:cakes",
      "en:ice-creams", "en:ice-creams-and-sorbets", "en:frozen-desserts", "en:salty-snacks", "en:crisps",
      "en:chips-and-fries", "en:popcorn", "en:jams", "en:sweet-spreads", "en:honeys", "en:sugars",
      "en:chocolate-spreads", "en:cereal-bars", "en:wafers", "en:gingerbreads", "en:marshmallows"), "Saldumi un uzkodas"),
    (("en:sauces", "en:condiments", "en:ketchup", "en:mayonnaises", "en:mustards", "en:salad-dressings",
      "en:vegetable-oils", "en:olive-oils", "en:vinegars", "en:spices", "en:salts"), "Eļļas un mērces"),
    (("en:pizzas", "en:dumplings", "en:pelmeni", "en:frozen-ready-meals", "en:breaded-products", "en:fish-sticks",
      "en:nuggets", "en:pancakes", "en:frozen-fried-potatoes"), "Pusfabrikāti"),
    (("en:meals", "en:prepared-meals", "en:soups", "en:salads", "en:sandwiches"), "Gatavie ēdieni"),
    (("en:dairies", "en:milks", "en:cheeses", "en:yogurts", "en:eggs", "en:butters", "en:creams",
      "en:fermented-milk-products", "en:cottage-cheeses", "en:kefir"), "Piena produkti un olas"),
    (("en:beverages", "en:waters", "en:juices", "en:sodas", "en:teas", "en:coffees", "en:plant-based-beverages",
      "en:energy-drinks", "en:syrups"), "Dzērieni"),
    (("en:meats", "en:sausages", "en:hams", "en:poultries", "en:fishes", "en:seafood", "en:canned-fishes",
      "en:fish-and-meat-and-eggs", "en:meat-based-products", "en:fish-and-seafood"), "Gaļa un zivis"),
    (("en:breads", "en:crispbreads", "en:rye-breads", "en:viennoiseries", "en:buns"), "Maize"),
    (("en:breakfast-cereals", "en:pastas", "en:rices", "en:legumes", "en:flours", "en:cereals-and-their-products",
      "en:cereal-grains", "en:groats", "en:flakes"), "Graudaugi"),
    (("en:vegetables", "en:vegetables-based-foods", "en:potatoes", "en:mushrooms", "en:pickles", "en:canned-vegetables"), "Dārzeņi"),
    (("en:fruits", "en:fruits-based-foods", "en:berries", "en:dried-fruits", "en:compotes"), "Augļi un ogas"),
    (("en:nuts", "en:seeds", "en:nuts-and-their-products"), "Rieksti un sēklas"),
    (("en:fats", "en:oils", "en:margarines"), "Eļļas un mērces"),
    (("en:sweets", "en:snacks", "en:desserts", "en:sweet-snacks", "en:spreads", "en:cocoa-and-its-products"), "Saldumi un uzkodas"),
    (("en:cereals-and-potatoes",), "Graudaugi"),
    (("en:frozen-foods",), "Pusfabrikāti"),
]
ALKOHOLA_BIRKAS = ("en:alcoholic-beverages", "en:beers", "en:wines", "en:spirits", "en:ciders", "en:liqueurs",
                   "en:vodkas", "en:whiskies", "en:sparkling-wines", "en:cocktails", "en:alcoholic-drinks")
BEZALKOHOLA_BIRKAS = ("en:non-alcoholic-beverages", "en:non-alcoholic-beers", "en:alcohol-free-beers",
                      "en:non-alcoholic-wines", "en:alcohol-free-drinks")
MIN_ALKOHOLS_PROC = 1.2  # ES/LV: dzēriens ar >1,2 % tilp. ir alkoholisks
NOKLUSETA_KATEGORIJA = "Veikalu produkti"


_PEDINAS = "\"'„“”«»‘’`´"
_PEDINAS_RE = re.compile(r"(?<![^\W\d_])[" + re.escape(_PEDINAS) + r"]+;?|[" + re.escape(_PEDINAS) + r"]+;?(?![^\W\d_])")
_SAKUMA_KODS_RE = re.compile(r"^(?:\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\s*(?:EX\b)?|\d{5,}(?=\s))\s*", re.IGNORECASE)


def notirit_nosaukumu(teksts):
    """
    Sakārto Open Food Facts nosaukumu: atkodē HTML simbolus (&quot; u. c.), noņem pēdiņas,
    artikulu numurus un datumus nosaukuma sākumā, liekas atstarpes un pieturzīmes,
    un sāk nosaukumu ar lielo burtu. Vārdos esošie apostrofi (piem., McDonald's) paliek.
    """
    if not teksts:
        return ""
    t = str(teksts)
    for _ in range(3):  # arī divreiz kodēti simboli, piem., &amp;quot;
        jauns = html.unescape(t)
        if jauns == t:
            break
        t = jauns
    t = _PEDINAS_RE.sub(" ", t)
    t = " ".join(t.split())
    t = _SAKUMA_KODS_RE.sub("", t)
    t = re.sub(r"^[\s+*.,;:/|_\-]+", "", t)
    t = re.sub(r"[\s,;:/|_\-]+$", "", t)
    t = re.sub(r"\s+([,.;:)])", r"\1", t)
    t = re.sub(r"\(\s+", "(", t)
    t = re.sub(r"\(\s*\)", "", t)
    t = " ".join(t.split())
    burti = [c for c in t if c.isalpha()]
    if len(burti) > 4 and all(c.isupper() for c in burti):
        t = t.lower()  # VISS AR LIELAJIEM -> parasts teksts
    if t and t[0].islower():
        t = t[0].upper() + t[1:]
    return t


def izveleties_nosaukumu(p):
    """
    Izvēlas produkta nosaukumu latviski (ja nav - angliski). Nosaukumi tikai citās valodās
    (lietuviešu, igauņu, krievu u. c.) netiek izmantoti - šādi produkti katalogā netiek rādīti.
    """
    for valoda in LABAS_VALODAS:
        n = notirit_nosaukumu(p.get(f"product_name_{valoda}"))
        if len(n) >= 2 and not _SVESI_BURTI_RE.search(n):
            return n
    valoda = p.get("lang")
    n = notirit_nosaukumu(p.get("product_name"))
    if (valoda in LABAS_VALODAS or not valoda) and len(n) >= 2 and not _SVESI_BURTI_RE.search(n):
        return n
    return ""


def pilns_nosaukums(nosaukums, zimols):
    """Notīrīts nosaukums ar zīmolu iekavās (ja zīmols vēl nav nosaukumā), ne garāks par 80 simboliem."""
    nosaukums = notirit_nosaukumu(nosaukums)
    zimols = notirit_nosaukumu(zimols)
    if zimols and zimols.lower() not in nosaukums.lower():
        nosaukums = f"{nosaukums} ({zimols})" if nosaukums else zimols
    if len(nosaukums) > 80:
        nosaukums = nosaukums[:80].rsplit(" ", 1)[0].rstrip(" ,;-(")
    return nosaukums


def _skaitlis(vertiba):
    try:
        x = float(vertiba)
    except (TypeError, ValueError):
        return None
    return x if x >= 0 else None


def _kategorija(birkas):
    birkas = set(birkas or [])
    for atslegas, kategorija in KATEGORIJU_KARTE:
        if birkas.intersection(atslegas):
            return kategorija
    return NOKLUSETA_KATEGORIJA


def _ir_alkohols(birkas, alkohols):
    """
    Alkoholisks ir tikai dzēriens: ar alkoholisko dzērienu birku vai dzēriena birku un alkoholu > 1,2 %.
    Open Food Facts datos dažkārt arī kečupam vai desertam ir kļūdaini ievadīts alkohola lauks.
    """
    birkas = set(birkas or [])
    if birkas.intersection(BEZALKOHOLA_BIRKAS):
        return False
    if birkas.intersection(ALKOHOLA_BIRKAS):
        return True
    return bool(alkohols and alkohols > MIN_ALKOHOLS_PROC and "en:beverages" in birkas)


def _vieniba(p):
    if (p.get("product_quantity_unit") or "").lower() == "ml":
        return "ml"
    daudzums = (p.get("quantity") or "").lower().replace(" ", "")
    return "ml" if daudzums.endswith(("ml", "cl", "l")) and not daudzums.endswith("gl") else "g"


def parveidot(p):
    """Open Food Facts produkts -> mūsu produkta dokuments, vai None, ja datu nepietiek."""
    kods = str(p.get("code") or "").strip()
    nosaukums = izveleties_nosaukumu(p)
    n = p.get("nutriments") or {}
    kcal = _skaitlis(n.get("energy-kcal_100g"))
    if kcal is None and _skaitlis(n.get("energy_100g")) is not None:
        kcal = _skaitlis(n.get("energy_100g")) / 4.184  # kJ -> kcal
    if not kods.isdigit() or len(nosaukums) < 2 or kcal is None or kcal > 900:
        return None

    zimols = notirit_nosaukumu((p.get("brands") or "").split(",")[0])
    if _SVESI_BURTI_RE.search(zimols):
        zimols = ""
    pilns = pilns_nosaukums(nosaukums, zimols)

    def makro(atslega):
        x = _skaitlis(n.get(atslega))
        return round(min(x, 100.0), 1) if x is not None else 0.0

    kategorija = _kategorija(p.get("categories_tags"))
    doc = {
        "nosaukums": pilns,
        "nosaukums_mazie": pilns.lower(),
        "nosaukums_bez": bez_diakritikas(pilns),
        "kategorija": kategorija,
        "kcal_100g": int(round(kcal)),
        "olbaltumvielas": makro("proteins_100g"),
        "tauki": makro("fat_100g"),
        "oglhidrati": makro("carbohydrates_100g"),
        "vieniba": _vieniba(p),
        "zimols": zimols,
        "svitrkods": kods,
        "avots": "openfoodfacts",
    }
    alkohols = _skaitlis(n.get("alcohol_100g"))
    if _ir_alkohols(p.get("categories_tags"), alkohols):
        doc["kategorija"] = "Alkohols"
        doc["vieniba"] = "ml"
        if alkohols and alkohols > MIN_ALKOHOLS_PROC:
            doc["alkohols_proc"] = round(min(alkohols, 96.0), 1)
    return doc


def csv_rinda_produkta(rinda):
    """CSV eksporta rinda (vārdnīca kolonna -> teksts) -> tāda pati struktūra kā API atbildē."""
    return {
        "code": rinda.get("code"),
        "product_name": rinda.get("product_name"),
        "brands": rinda.get("brands"),
        "categories_tags": [t for t in (rinda.get("categories_tags") or "").split(",") if t],
        "quantity": rinda.get("quantity"),
        "product_quantity_unit": rinda.get("product_quantity_unit"),
        "nutriments": {k: rinda.get(k) for k in CSV_UZTURVIELAS if rinda.get(k)},
    }


def csv_valsts_produkti(rindas, valsts="latvia"):
    """
    Plūsmā lasa CSV eksporta rindas un atgriež tikai norādītajā valstī pārdotos produktus.
    Lai 3+ miljonus rindu apstrādātu ātri, vispirms tiek pārbaudīts teksts, un tikai tad rinda tiek sadalīta.
    """
    birka = f"en:{valsts}"
    galvene = None
    for rinda in rindas:
        if galvene is None:
            galvene = rinda.rstrip("\r\n").split("\t")
            idx = galvene.index("countries_tags")
            continue
        if birka not in rinda:
            continue
        kolonnas = rinda.rstrip("\r\n").split("\t")
        if len(kolonnas) <= idx or birka not in kolonnas[idx].split(","):
            continue
        yield csv_rinda_produkta(dict(zip(galvene, kolonnas)))


def jsonl_valsts_produkti(rindas, valsts="latvia"):
    """Plūsmā lasa JSONL eksporta rindas (viens produkts rindā) un atgriež norādītajā valstī pārdotos."""
    import json

    birka = f'"en:{valsts}"'
    for rinda in rindas:
        if birka not in rinda:
            continue
        try:
            p = json.loads(rinda)
        except ValueError:
            continue
        if f"en:{valsts}" in (p.get("countries_tags") or []):
            yield p
