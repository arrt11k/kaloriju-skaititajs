"""
Datu piekļuves slānis darbam ar MongoDB kolekcijām.

Kolekcijas:
  produkti - produktu katalogs (uzturvērtība uz 100 g)
  dienas   - viens dokuments = viena lietotāja diena; ēdieni un aktivitātes
             glabājas kā iegulti masīvi (embedded documents)
  profili  - lietotāja svars, augums un dienas kaloriju mērķis
"""
import re
import uuid
from datetime import date, timedelta

from bson import ObjectId
from bson.errors import InvalidId
from django.utils import timezone

from . import kalorijas as k
from .produkti_sakuma import ALKOHOLA_PROC, bez_diakritikas, vieniba
from .mongo import get_db

NOKLUSETAIS_PROFILS = {"svars": 75, "augums": 175, "vecums": 30, "dzimums": "v", "limenis": "viegla", "dienas_merkis": 2200, "udens_merkis": 8}


def _oid(teksts):
    try:
        return ObjectId(teksts)
    except (InvalidId, TypeError):
        return None


# ---------- Produkti ----------

def produkts_json(p):
    return {
        "id": str(p["_id"]),
        "nosaukums": p["nosaukums"],
        "kategorija": p["kategorija"],
        "kcal_100g": p["kcal_100g"],
        "olbaltumvielas": p.get("olbaltumvielas", 0),
        "tauki": p.get("tauki", 0),
        "oglhidrati": p.get("oglhidrati", 0),
        "vieniba": p.get("vieniba") or vieniba(p["nosaukums"]),
        "alkohols_proc": p.get("alkohols_proc") or ALKOHOLA_PROC.get(p["nosaukums"], 0),
        "zimols": p.get("zimols", ""),
        "svitrkods": p.get("svitrkods", ""),
    }


def _produktu_filtrs(vaicajums="", kategorija=""):
    filtrs = {}
    if vaicajums:
        # Meklē gan ar garumzīmēm, gan bez tām ("karums" atrod "Kārums")
        filtrs["$or"] = [
            {"nosaukums_mazie": {"$regex": re.escape(vaicajums.lower())}},
            {"nosaukums_bez": {"$regex": re.escape(bez_diakritikas(vaicajums))}},
        ]
        if vaicajums.isdigit() and len(vaicajums) >= 8:
            filtrs["$or"].append({"svitrkods": vaicajums})
    if kategorija:
        filtrs["kategorija"] = kategorija
    return filtrs


def meklet_produktus(vaicajums="", kategorija="", limits=200):
    kursors = get_db().produkti.find(_produktu_filtrs(vaicajums, kategorija)).sort("nosaukums", 1).limit(limits)
    return [produkts_json(p) for p in kursors]


KATALOGA_KARTOSANA = {"nosaukums", "kcal_100g", "olbaltumvielas", "tauki", "oglhidrati"}


def katalogs(vaicajums="", kategorija="", kartot="nosaukums", virziens=1, lapa=1, izmers=50):
    """Produktu katalogs pa lapām - ar tūkstošiem produktu viss saraksts netiek sūtīts uz pārlūku."""
    filtrs = _produktu_filtrs(vaicajums, kategorija)
    kartot = kartot if kartot in KATALOGA_KARTOSANA else "nosaukums"
    virziens = -1 if virziens == -1 else 1
    db = get_db()
    kopa = db.produkti.count_documents(filtrs)
    kursors = db.produkti.find(filtrs).sort([(kartot, virziens), ("_id", 1)]).skip((lapa - 1) * izmers).limit(izmers)
    return {"kopa": kopa, "lapa": lapa, "izmers": izmers, "produkti": [produkts_json(p) for p in kursors]}


def kategorijas():
    return sorted(get_db().produkti.distinct("kategorija"))


def atrast_produktu(produkts_id):
    oid = _oid(produkts_id)
    return get_db().produkti.find_one({"_id": oid}) if oid else None


def pievienot_produktu(dati):
    doc = {**dati, "nosaukums_mazie": dati["nosaukums"].lower(), "nosaukums_bez": bez_diakritikas(dati["nosaukums"]),
           "izveidots": timezone.now()}
    rezultats = get_db().produkti.insert_one(doc)
    doc["_id"] = rezultats.inserted_id
    return produkts_json(doc)


def dzest_produktu(produkts_id):
    oid = _oid(produkts_id)
    return bool(oid) and get_db().produkti.delete_one({"_id": oid}).deleted_count == 1


# ---------- Profils ----------

def iegut_profilu(lietotajs):
    doc = get_db().profili.find_one({"lietotajs": lietotajs}, {"_id": 0, "lietotajs": 0})
    return {**NOKLUSETAIS_PROFILS, **(doc or {})}


def saglabat_profilu(lietotajs, dati):
    get_db().profili.update_one({"lietotajs": lietotajs}, {"$set": dati}, upsert=True)
    return iegut_profilu(lietotajs)


# ---------- Dienas ----------

def iegut_dienu(lietotajs, datums):
    doc = get_db().dienas.find_one({"lietotajs": lietotajs, "datums": datums}) or {}
    profils = iegut_profilu(lietotajs)
    edieni = doc.get("edieni", [])
    aktivitates = doc.get("aktivitates", [])
    uznemts = sum(e["kcal"] for e in edieni)
    sadedzinats = sum(a["kcal"] for a in aktivitates)
    merkis = profils["dienas_merkis"]
    pa_edienreizem = {kods: {"nosaukums": nos, "kcal": 0, "edieni": []} for kods, nos in k.EDIENREIZES.items()}
    for e in edieni:
        pa_edienreizem[e["edienreize"]]["edieni"].append(_ediens_json(e))
        pa_edienreizem[e["edienreize"]]["kcal"] += e["kcal"]
    return {
        "datums": datums,
        "merkis": merkis,
        "uznemts": uznemts,
        "sadedzinats": sadedzinats,
        "atlicis": merkis - uznemts + sadedzinats,
        "makro": {
            "olbaltumvielas": round(sum(e.get("olbaltumvielas", 0) for e in edieni), 1),
            "tauki": round(sum(e.get("tauki", 0) for e in edieni), 1),
            "oglhidrati": round(sum(e.get("oglhidrati", 0) for e in edieni), 1),
        },
        "edienreizes": pa_edienreizem,
        "aktivitates": [_aktivitate_json(a) for a in aktivitates],
        "udens": doc.get("udens", 0),
        "udens_merkis": profils["udens_merkis"],
        "kaitigie": k.kaitigo_kopsavilkums(doc.get("cigaretes", 0), sum(e.get("etanols_g", 0) for e in edieni)),
    }


def _ediens_json(e):
    return {key: e.get(key) for key in ("id", "edienreize", "nosaukums", "grami", "kcal")} | {
        "vieniba": e.get("vieniba", "g"), "etanols_g": e.get("etanols_g", 0)}


def _aktivitate_json(a):
    return {"id": a["id"], "veids": a["veids"], "nosaukums": k.AKTIVITATES[a["veids"]][0], "minutes": a["minutes"], "kcal": a["kcal"]}


def _pievienot_masivam(lietotajs, datums, lauks, ieraksts):
    get_db().dienas.update_one(
        {"lietotajs": lietotajs, "datums": datums},
        {"$push": {lauks: ieraksts}, "$setOnInsert": {"udens": 0}},
        upsert=True,
    )


def pievienot_edienu(lietotajs, datums, produkts, grami, edienreize):
    ieraksts = {
        "id": uuid.uuid4().hex[:12],
        "edienreize": edienreize,
        "produkts_id": str(produkts["_id"]),
        "nosaukums": produkts["nosaukums"],
        "grami": grami,
        "vieniba": produkts.get("vieniba") or vieniba(produkts["nosaukums"]),
        "kcal": k.kcal_no_gramiem(produkts["kcal_100g"], grami),
        "olbaltumvielas": k.makro_no_gramiem(produkts.get("olbaltumvielas", 0), grami),
        "tauki": k.makro_no_gramiem(produkts.get("tauki", 0), grami),
        "oglhidrati": k.makro_no_gramiem(produkts.get("oglhidrati", 0), grami),
        "pievienots": timezone.now(),
    }
    alkohols = produkts.get("alkohols_proc") or ALKOHOLA_PROC.get(produkts["nosaukums"], 0)
    if alkohols:
        ieraksts["etanols_g"] = k.etanols_gramos(grami, alkohols)
    _pievienot_masivam(lietotajs, datums, "edieni", ieraksts)
    return ieraksts


def pievienot_aktivitati(lietotajs, datums, veids, minutes):
    svars = iegut_profilu(lietotajs)["svars"]
    ieraksts = {
        "id": uuid.uuid4().hex[:12],
        "veids": veids,
        "minutes": minutes,
        "kcal": k.sadedzinatas_kalorijas(veids, minutes, svars),
        "pievienots": timezone.now(),
    }
    _pievienot_masivam(lietotajs, datums, "aktivitates", ieraksts)
    return ieraksts


def dzest_no_masiva(lietotajs, datums, lauks, ieraksta_id):
    rez = get_db().dienas.update_one(
        {"lietotajs": lietotajs, "datums": datums},
        {"$pull": {lauks: {"id": ieraksta_id}}},
    )
    return rez.modified_count == 1


def iestatit_cigaretes(lietotajs, datums, skaits):
    get_db().dienas.update_one(
        {"lietotajs": lietotajs, "datums": datums},
        {"$set": {"cigaretes": skaits}, "$setOnInsert": {"edieni": [], "aktivitates": [], "udens": 0}},
        upsert=True,
    )


def iestatit_udeni(lietotajs, datums, glazes):
    get_db().dienas.update_one(
        {"lietotajs": lietotajs, "datums": datums},
        {"$set": {"udens": glazes}, "$setOnInsert": {"edieni": [], "aktivitates": []}},
        upsert=True,
    )


# ---------- Statistika (MongoDB agregācijas) ----------

def statistika(lietotajs, dienu_skaits, lidz=None):
    lidz = lidz or timezone.localdate()
    no = lidz - timedelta(days=dienu_skaits - 1)
    db = get_db()
    atlase = {"$match": {"lietotajs": lietotajs, "datums": {"$gte": no.isoformat(), "$lte": lidz.isoformat()}}}

    # 1) Kopsummas pa dienām - masīvu summēšana tieši datubāzē
    dienas = {
        d["_id"]: d
        for d in db.dienas.aggregate([
            atlase,
            {"$project": {
                "_id": "$datums",
                "uznemts": {"$sum": "$edieni.kcal"},
                "sadedzinats": {"$sum": "$aktivitates.kcal"},
                "udens": {"$ifNull": ["$udens", 0]},
                "cigaretes": {"$ifNull": ["$cigaretes", 0]},
                "etanols_g": {"$sum": "$edieni.etanols_g"},
            }},
        ])
    }

    # 2) Biežāk ēstie produkti - $unwind + $group
    top = list(db.dienas.aggregate([
        atlase,
        {"$unwind": "$edieni"},
        {"$group": {"_id": "$edieni.nosaukums", "kcal": {"$sum": "$edieni.kcal"}, "reizes": {"$sum": 1}}},
        {"$sort": {"kcal": -1}},
        {"$limit": 5},
    ]))

    # 3) Kaloriju sadalījums pa ēdienreizēm
    pa_edienreizem = {
        r["_id"]: r["kcal"]
        for r in db.dienas.aggregate([
            atlase,
            {"$unwind": "$edieni"},
            {"$group": {"_id": "$edieni.edienreize", "kcal": {"$sum": "$edieni.kcal"}}},
        ])
    }

    rindas = []
    for i in range(dienu_skaits):
        d = (no + timedelta(days=i)).isoformat()
        ieraksts = dienas.get(d, {})
        rindas.append({
            "datums": d,
            "uznemts": ieraksts.get("uznemts", 0),
            "sadedzinats": ieraksts.get("sadedzinats", 0),
            "udens": ieraksts.get("udens", 0),
            "cigaretes": ieraksts.get("cigaretes", 0),
            "alkohola_vienibas": round(ieraksts.get("etanols_g", 0) / k.ALKOHOLA_VIENIBA_G, 1),
        })
    aktivas = [r for r in rindas if r["uznemts"] > 0]
    return {
        "no": no.isoformat(),
        "lidz": lidz.isoformat(),
        "merkis": iegut_profilu(lietotajs)["dienas_merkis"],
        "udens_merkis": iegut_profilu(lietotajs)["udens_merkis"],
        "dienas": rindas,
        "kaitigie": k.kaitigo_kopsavilkums(
            sum(d.get("cigaretes", 0) for d in dienas.values()),
            sum(d.get("etanols_g", 0) for d in dienas.values()),
        ),
        "videji_uznemts": round(sum(r["uznemts"] for r in aktivas) / len(aktivas)) if aktivas else 0,
        "kopa_sadedzinats": sum(r["sadedzinats"] for r in rindas),
        "top_produkti": [{"nosaukums": t["_id"], "kcal": t["kcal"], "reizes": t["reizes"]} for t in top],
        "edienreizes": [
            {"kods": kods, "nosaukums": nos, "kcal": pa_edienreizem.get(kods, 0)}
            for kods, nos in k.EDIENREIZES.items()
        ],
    }


def derigs_datums(teksts):
    try:
        return date.fromisoformat(teksts).isoformat()
    except (TypeError, ValueError):
        return None
