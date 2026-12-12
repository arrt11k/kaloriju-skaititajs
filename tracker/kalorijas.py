"""Tīras aprēķinu funkcijas (bez datubāzes), lai tās būtu viegli testēt."""

# MET (metabolic equivalent of task) vērtības aktivitātēm
AKTIVITATES = {
    "solosana": ("Soļošana", 3.5),
    "skriesana": ("Skriešana", 9.8),
    "ritenbrauksana": ("Riteņbraukšana", 7.5),
    "peldesana": ("Peldēšana", 6.0),
    "speka_trenins": ("Spēka treniņš", 5.0),
    "dejosana": ("Dejošana", 5.5),
    "joga": ("Joga", 2.5),
}

EDIENREIZES = {
    "brokastis": "Brokastis",
    "pusdienas": "Pusdienas",
    "vakarinas": "Vakariņas",
    "uzkodas": "Uzkodas",
}

AKTIVITATES_LIMENI = {
    "maza": ("Maza (sēdošs darbs)", 1.2),
    "viegla": ("Viegla (1–3 treniņi nedēļā)", 1.375),
    "videja": ("Vidēja (3–5 treniņi nedēļā)", 1.55),
    "augsta": ("Augsta (6–7 treniņi nedēļā)", 1.725),
}


# Ūdens: viena glāze = 250 ml. Ieteikums ~30 ml uz kg ķermeņa masas + papildu ūdens aktivitātēm.
GLAZES_ML = 250
UDENS_PAPILDUS_ML = {"maza": 0, "viegla": 250, "videja": 500, "augsta": 750}


def ieteicamais_udens(svars, limenis="viegla"):
    """Ieteicamais glāžu skaits dienā (4-16)."""
    ml = svars * 30 + UDENS_PAPILDUS_ML.get(limenis, 0)
    return max(4, min(16, round(ml / GLAZES_ML)))


# Kaitīgie ieradumi.
# Alkohols: etanola blīvums 0,789 g/ml, 1 g etanola = 7 kcal, standarta alkohola vienība = 10 g etanola.
# Smēķēšana: viena cigarete vidēji saīsina dzīvi par ~20 minūtēm (UCL pētījums, Journal of Addiction, 2024).
# 1 kg ķermeņa tauku atbilst ~7700 kcal.
ETANOLA_BLIVUMS = 0.789
KCAL_UZ_G_ETANOLA = 7
ALKOHOLA_VIENIBA_G = 10
MINUTES_UZ_CIGARETI = 20
KCAL_UZ_KG_TAUKU = 7700


def etanols_gramos(ml, alkohols_proc):
    return round(ml * alkohols_proc / 100 * ETANOLA_BLIVUMS, 1)


def kaitigo_kopsavilkums(cigaretes, etanols_g):
    kcal = round(etanols_g * KCAL_UZ_G_ETANOLA)
    return {
        "cigaretes": cigaretes,
        "dzives_minutes": cigaretes * MINUTES_UZ_CIGARETI,
        "etanols_g": round(etanols_g, 1),
        "alkohola_vienibas": round(etanols_g / ALKOHOLA_VIENIBA_G, 1),
        "alkohola_kcal": kcal,
        "tauku_g": round(kcal / KCAL_UZ_KG_TAUKU * 1000),
    }


def kcal_no_gramiem(kcal_100g, grami):
    """Kalorijas konkrētam daudzumam: kcal uz 100 g * grami / 100."""
    return round(kcal_100g * grami / 100)


def makro_no_gramiem(vertiba_100g, grami):
    return round(vertiba_100g * grami / 100, 1)


def sadedzinatas_kalorijas(veids, minutes, svars_kg):
    """MET * svars (kg) * ilgums (h)."""
    met = AKTIVITATES[veids][1]
    return round(met * svars_kg * minutes / 60)


def ieteicamais_merkis(svars, augums, vecums, dzimums, limenis):
    """Mifflin-St Jeor bazālā vielmaiņa * aktivitātes koeficients, noapaļots līdz 50 kcal."""
    bmr = 10 * svars + 6.25 * augums - 5 * vecums + (5 if dzimums == "v" else -161)
    kopa = bmr * AKTIVITATES_LIMENI[limenis][1]
    return int(round(kopa / 50) * 50)
