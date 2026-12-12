"""Sākotnējais produktu katalogs: (nosaukums, kategorija, kcal, olbaltumvielas, tauki, ogļhidrāti) uz 100 g."""

PRODUKTI = [
    ("Auzu pārslas", "Graudaugi", 372, 12.5, 6.2, 61.8),
    ("Griķi (vārīti)", "Graudaugi", 101, 4.2, 1.1, 19.9),
    ("Rīsi (vārīti)", "Graudaugi", 130, 2.7, 0.3, 28.2),
    ("Makaroni (vārīti)", "Graudaugi", 158, 5.8, 0.9, 30.9),
    ("Rupjmaize", "Maize", 220, 6.0, 1.3, 45.0),
    ("Baltmaize", "Maize", 265, 8.9, 3.2, 49.0),
    ("Pilngraudu maize", "Maize", 247, 13.0, 3.4, 41.0),
    ("Vistas fileja (cepta)", "Gaļa un zivis", 165, 31.0, 3.6, 0.0),
    ("Cūkgaļa (cepta)", "Gaļa un zivis", 242, 27.0, 14.0, 0.0),
    ("Liellopa gaļa (sautēta)", "Gaļa un zivis", 217, 26.0, 12.0, 0.0),
    ("Lasis (cepts)", "Gaļa un zivis", 206, 22.0, 13.0, 0.0),
    ("Siļķe", "Gaļa un zivis", 158, 18.0, 9.0, 0.0),
    ("Tunzivs konservos", "Gaļa un zivis", 116, 26.0, 1.0, 0.0),
    ("Vārīta desa", "Gaļa un zivis", 257, 12.0, 22.0, 2.0),
    ("Ola", "Piena produkti un olas", 155, 13.0, 11.0, 1.1),
    ("Piens 2%", "Piena produkti un olas", 50, 3.3, 2.0, 4.8),
    ("Kefīrs 2,5%", "Piena produkti un olas", 53, 3.0, 2.5, 4.0),
    ("Biezpiens 5%", "Piena produkti un olas", 121, 17.0, 5.0, 1.8),
    ("Grieķu jogurts", "Piena produkti un olas", 97, 9.0, 5.0, 4.0),
    ("Siers (holandes)", "Piena produkti un olas", 352, 26.0, 27.0, 0.0),
    ("Krējums 20%", "Piena produkti un olas", 204, 2.8, 20.0, 3.2),
    ("Sviests", "Piena produkti un olas", 717, 0.9, 81.0, 0.1),
    ("Kartupeļi (vārīti)", "Dārzeņi", 87, 1.9, 0.1, 20.1),
    ("Burkāns", "Dārzeņi", 41, 0.9, 0.2, 9.6),
    ("Gurķis", "Dārzeņi", 15, 0.7, 0.1, 3.6),
    ("Tomāts", "Dārzeņi", 18, 0.9, 0.2, 3.9),
    ("Brokoļi", "Dārzeņi", 34, 2.8, 0.4, 6.6),
    ("Kāposti", "Dārzeņi", 25, 1.3, 0.1, 5.8),
    ("Bietes (vārītas)", "Dārzeņi", 44, 1.7, 0.2, 10.0),
    ("Ābols", "Augļi un ogas", 52, 0.3, 0.2, 13.8),
    ("Banāns", "Augļi un ogas", 89, 1.1, 0.3, 22.8),
    ("Apelsīns", "Augļi un ogas", 47, 0.9, 0.1, 11.8),
    ("Zemenes", "Augļi un ogas", 32, 0.7, 0.3, 7.7),
    ("Mellenes", "Augļi un ogas", 57, 0.7, 0.3, 14.5),
    ("Valrieksti", "Rieksti un sēklas", 654, 15.0, 65.0, 14.0),
    ("Mandeles", "Rieksti un sēklas", 579, 21.0, 50.0, 22.0),
    ("Saulespuķu sēklas", "Rieksti un sēklas", 584, 21.0, 51.0, 20.0),
    ("Pelēkie zirņi ar speķi", "Gatavie ēdieni", 210, 9.0, 9.5, 22.0),
    ("Pankūkas", "Gatavie ēdieni", 227, 6.4, 9.7, 28.0),
    ("Borščs", "Gatavie ēdieni", 49, 1.6, 2.1, 6.0),
    ("Picas gabals", "Gatavie ēdieni", 266, 11.0, 10.0, 33.0),
    ("Melnā šokolāde", "Saldumi un uzkodas", 546, 4.9, 31.0, 61.0),
    ("Biezpiena sieriņš", "Saldumi un uzkodas", 400, 8.5, 26.0, 33.0),
    ("Medus", "Saldumi un uzkodas", 304, 0.3, 0.0, 82.4),
    ("Kafija ar pienu", "Dzērieni", 38, 1.9, 1.6, 3.7),
    ("Apelsīnu sula", "Dzērieni", 45, 0.7, 0.2, 10.4),
    ("Kvass", "Dzērieni", 27, 0.2, 0.0, 5.2),
    # Gaļa, putnu gaļa un zivis (neapstrādāti, gatavošanai)
    ("Vistas fileja (svaiga)", "Gaļa un zivis", 110, 23.0, 1.5, 0.0),
    ("Vistas stilbiņi", "Gaļa un zivis", 161, 18.0, 9.5, 0.0),
    ("Vistas šķiņķīši (augšstilbi)", "Gaļa un zivis", 185, 17.0, 13.0, 0.0),
    ("Vistas spārniņi", "Gaļa un zivis", 203, 18.0, 14.0, 0.0),
    ("Vistas aknas", "Gaļa un zivis", 119, 17.0, 4.8, 0.7),
    ("Tītara fileja", "Gaļa un zivis", 114, 24.0, 1.5, 0.0),
    ("Cūkgaļas kakla karbonāde", "Gaļa un zivis", 267, 16.0, 22.0, 0.0),
    ("Cūkgaļas fileja", "Gaļa un zivis", 143, 21.0, 6.0, 0.0),
    ("Liellopa gaļa (svaiga)", "Gaļa un zivis", 187, 19.0, 12.0, 0.0),
    ("Jaukta malta gaļa (cūka/liellops)", "Gaļa un zivis", 263, 17.0, 21.0, 0.0),
    ("Vistas malta gaļa", "Gaļa un zivis", 143, 17.0, 8.0, 0.0),
    ("Bekons", "Gaļa un zivis", 417, 13.0, 40.0, 1.0),
    ("Kūpināta desa", "Gaļa un zivis", 450, 16.0, 42.0, 1.0),
    ("Cīsiņi", "Gaļa un zivis", 266, 11.0, 24.0, 2.0),
    ("Mencas fileja", "Gaļa un zivis", 82, 18.0, 0.7, 0.0),
    ("Garneles", "Gaļa un zivis", 99, 24.0, 0.3, 0.2),
    # Piena produkti un olas
    ("Piens 3,2%", "Piena produkti un olas", 60, 3.0, 3.2, 4.7),
    ("Biezpiens 9%", "Piena produkti un olas", 159, 16.0, 9.0, 2.0),
    ("Skābais krējums 15%", "Piena produkti un olas", 162, 2.6, 15.0, 3.6),
    ("Saldais krējums 35%", "Piena produkti un olas", 337, 2.2, 35.0, 3.2),
    ("Mocarella", "Piena produkti un olas", 280, 22.0, 21.0, 2.2),
    ("Dabīgais jogurts", "Piena produkti un olas", 61, 3.5, 3.3, 4.7),
    # Graudaugi, milti, pākšaugi
    ("Kviešu milti", "Graudaugi", 364, 10.0, 1.0, 76.0),
    ("Griķi (sausi)", "Graudaugi", 343, 13.0, 3.4, 72.0),
    ("Rīsi (sausi)", "Graudaugi", 365, 7.1, 0.7, 80.0),
    ("Makaroni (sausi)", "Graudaugi", 371, 13.0, 1.5, 75.0),
    ("Bulgurs (vārīts)", "Graudaugi", 83, 3.1, 0.2, 18.6),
    ("Kuskuss (vārīts)", "Graudaugi", 112, 3.8, 0.2, 23.2),
    ("Lēcas (vārītas)", "Graudaugi", 116, 9.0, 0.4, 20.0),
    ("Zirņi (vārīti)", "Graudaugi", 118, 8.3, 0.4, 21.1),
    ("Pupiņas konservos", "Graudaugi", 84, 5.2, 0.5, 15.0),
    # Dārzeņi un zaļumi
    ("Sīpols", "Dārzeņi", 40, 1.1, 0.1, 9.3),
    ("Ķiploks", "Dārzeņi", 149, 6.4, 0.5, 33.0),
    ("Paprika", "Dārzeņi", 31, 1.0, 0.3, 6.0),
    ("Cukini", "Dārzeņi", 17, 1.2, 0.3, 3.1),
    ("Baklažāns", "Dārzeņi", 25, 1.0, 0.2, 5.9),
    ("Ziedkāposti", "Dārzeņi", 25, 1.9, 0.3, 5.0),
    ("Šampinjoni", "Dārzeņi", 22, 3.1, 0.3, 3.3),
    ("Kukurūza konservos", "Dārzeņi", 86, 3.2, 1.2, 19.0),
    ("Zaļie zirnīši", "Dārzeņi", 81, 5.4, 0.4, 14.5),
    ("Skābēti kāposti", "Dārzeņi", 19, 0.9, 0.1, 4.3),
    ("Kartupeļi (cepti)", "Dārzeņi", 192, 2.8, 9.5, 23.0),
    # Augļi
    ("Bumbieris", "Augļi un ogas", 57, 0.4, 0.1, 15.0),
    ("Vīnogas", "Augļi un ogas", 69, 0.7, 0.2, 18.1),
    ("Citrons", "Augļi un ogas", 29, 1.1, 0.3, 9.3),
    # Eļļas, mērces, garšvielas
    ("Saulespuķu eļļa", "Eļļas un mērces", 884, 0.0, 100.0, 0.0),
    ("Olīveļļa", "Eļļas un mērces", 884, 0.0, 100.0, 0.0),
    ("Majonēze", "Eļļas un mērces", 680, 1.0, 75.0, 0.6),
    ("Kečups", "Eļļas un mērces", 112, 1.0, 0.1, 26.0),
    ("Tomātu pasta", "Eļļas un mērces", 82, 4.3, 0.5, 19.0),
    ("Cukurs", "Saldumi un uzkodas", 387, 0.0, 0.0, 100.0),
    # Pusfabrikāti
    ("Pelmeņi (vārīti)", "Pusfabrikāti", 248, 11.0, 12.0, 25.0),
    ("Vareņiki ar kartupeļiem", "Pusfabrikāti", 148, 4.5, 3.5, 25.0),
    ("Saldētas pankūkas ar gaļu", "Pusfabrikāti", 220, 9.0, 10.0, 24.0),
    ("Kotletes (pusfabrikāts, ceptas)", "Pusfabrikāti", 260, 14.0, 18.0, 11.0),
    ("Vistas nageti", "Pusfabrikāti", 296, 15.0, 18.0, 18.0),
    ("Zivju pirkstiņi", "Pusfabrikāti", 238, 12.0, 11.0, 22.0),
    ("Saldēti frī kartupeļi (cepti)", "Pusfabrikāti", 312, 3.4, 15.0, 41.0),
    ("Saldēta pica", "Pusfabrikāti", 250, 10.0, 9.0, 32.0),
    ("Hinkāli", "Pusfabrikāti", 230, 10.0, 10.0, 25.0),
    ("Biezpiena plācenīši (saldēti)", "Pusfabrikāti", 220, 15.0, 9.0, 20.0),
    ("Saldēts dārzeņu maisījums", "Pusfabrikāti", 45, 2.5, 0.3, 8.0),
    ("Lazanja (gatava)", "Pusfabrikāti", 135, 8.0, 5.5, 13.0),
    # Alkohols (uzturvērtība uz 100 ml)
    ("Alus gaišais 5%", "Alkohols", 43, 0.5, 0.0, 3.6),
    ("Sidrs 4,5%", "Alkohols", 49, 0.0, 0.0, 5.9),
    ("Sarkanvīns 13%", "Alkohols", 85, 0.1, 0.0, 2.6),
    ("Baltvīns 12%", "Alkohols", 82, 0.1, 0.0, 2.6),
    ("Dzirkstošais vīns 11,5%", "Alkohols", 80, 0.2, 0.0, 1.5),
    ("Degvīns 40%", "Alkohols", 231, 0.0, 0.0, 0.0),
    ("Viskijs 40%", "Alkohols", 250, 0.0, 0.0, 0.1),
]

# Šķidrie produkti tiek mērīti mililitros (uzturvērtība uz 100 ml), pārējie - gramos.
SKIDRUMI = {
    "Piens 2%", "Piens 3,2%", "Kefīrs 2,5%", "Saldais krējums 35%",
    "Kafija ar pienu", "Apelsīnu sula", "Kvass", "Borščs",
    "Saulespuķu eļļa", "Olīveļļa",
}

# Alkoholisko dzērienu stiprums (tilpuma %)
ALKOHOLA_PROC = {
    "Alus gaišais 5%": 5.0, "Sidrs 4,5%": 4.5, "Sarkanvīns 13%": 13.0, "Baltvīns 12%": 12.0,
    "Dzirkstošais vīns 11,5%": 11.5, "Degvīns 40%": 40.0, "Viskijs 40%": 40.0,
}
SKIDRUMI |= set(ALKOHOLA_PROC)


def vieniba(nosaukums):
    return "ml" if nosaukums in SKIDRUMI else "g"


def bez_diakritikas(teksts):
    """Meklēšanai: "Kārums" -> "karums", lai varētu meklēt arī bez garumzīmēm."""
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", teksts.lower()) if unicodedata.category(c) != "Mn")
