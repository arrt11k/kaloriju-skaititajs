from django.db import migrations

# Biežak lietotie produkti ar kalorijam uz 100 g
PRODUKTI = [
    ("Abols", 52),
    ("Auzu parslas", 370),
    ("Avokado", 160),
    ("Banans", 89),
    ("Biezpiens 0.5%", 75),
    ("Dabigais jogurts", 60),
    ("Griķi (variti)", 110),
    ("Gurķis", 15),
    ("Kartupeļi (variti)", 80),
    ("Lasis", 208),
    ("Makaroni (variti)", 150),
    ("Ola", 155),
    ("Piens 2%", 50),
    ("Risi (variti)", 130),
    ("Rudzu maize", 250),
    ("Siers", 350),
    ("Šokolade", 540),
    ("Tomats", 18),
    ("Vistas krutiņa", 165),
]


def pievienot(apps, schema_editor):
    Produkts = apps.get_model("tracker", "Produkts")
    for nosaukums, kcal in PRODUKTI:
        Produkts.objects.get_or_create(nosaukums=nosaukums, defaults={"kcal_100g": kcal})


def nonemt(apps, schema_editor):
    Produkts = apps.get_model("tracker", "Produkts")
    Produkts.objects.filter(nosaukums__in=[p[0] for p in PRODUKTI]).delete()


class Migration(migrations.Migration):
    dependencies = [("tracker", "0001_initial")]
    operations = [migrations.RunPython(pievienot, nonemt)]
