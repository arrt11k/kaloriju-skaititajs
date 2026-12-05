from django.db import models
from django.utils import timezone


class Profils(models.Model):
    """Lietotaja dati - vajadzigi sadedzinato kaloriju apreķinam."""
    svars = models.PositiveIntegerField("Svars (kg)", default=75)
    dienas_merkis = models.PositiveIntegerField("Dienas merķis (kcal)", default=2200)

    @classmethod
    def get(cls):
        profils, _ = cls.objects.get_or_create(pk=1)
        return profils

    def __str__(self):
        return f"{self.svars} kg, merķis {self.dienas_merkis} kcal"


class Produkts(models.Model):
    nosaukums = models.CharField(max_length=100, unique=True)
    kcal_100g = models.PositiveIntegerField("kcal uz 100 g")

    class Meta:
        ordering = ["nosaukums"]

    def __str__(self):
        return f"{self.nosaukums} ({self.kcal_100g} kcal/100 g)"


class Ediens(models.Model):
    EDIENREIZES = [
        ("brokastis", "Brokastis"),
        ("pusdienas", "Pusdienas"),
        ("vakarinas", "Vakariņas"),
        ("uzkoda", "Uzkoda"),
    ]
    datums = models.DateField(default=timezone.localdate)
    edienreize = models.CharField(max_length=20, choices=EDIENREIZES, default="brokastis")
    produkts = models.ForeignKey(Produkts, on_delete=models.CASCADE)
    grami = models.PositiveIntegerField()

    class Meta:
        ordering = ["id"]

    @property
    def kcal(self):
        return round(self.produkts.kcal_100g * self.grami / 100)

    def __str__(self):
        return f"{self.produkts.nosaukums} {self.grami} g"


class Aktivitate(models.Model):
    # MET vertibas (cik reizes vairak enerģijas neka miera stavokli)
    VEIDI = [
        ("sosana", "Soļošana"),
        ("skriesana", "Skriešana"),
        ("ritenbrauksana", "Riteņbraukšana"),
        ("peldesana", "Peldešana"),
        ("trenins", "Speka treniņš"),
    ]
    MET = {
        "sosana": 3.5,
        "skriesana": 9.8,
        "ritenbrauksana": 7.5,
        "peldesana": 8.0,
        "trenins": 6.0,
    }
    datums = models.DateField(default=timezone.localdate)
    veids = models.CharField(max_length=20, choices=VEIDI)
    minutes = models.PositiveIntegerField()
    kcal = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["id"]

    def aprekinat_kcal(self, svars):
        # kcal = MET * svars (kg) * laiks (h)
        return round(self.MET[self.veids] * svars * self.minutes / 60)

    def __str__(self):
        return f"{self.get_veids_display()} {self.minutes} min"
