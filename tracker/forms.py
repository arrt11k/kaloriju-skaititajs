from django import forms

from .models import Aktivitate, Ediens, Produkts, Profils


class EdiensForm(forms.ModelForm):
    class Meta:
        model = Ediens
        fields = ["edienreize", "produkts", "grami"]
        labels = {"edienreize": "Edienreize", "produkts": "Produkts", "grami": "Daudzums (g)"}
        widgets = {"grami": forms.NumberInput(attrs={"min": 1, "max": 5000, "placeholder": "piem. 150"})}


class AktivitateForm(forms.ModelForm):
    class Meta:
        model = Aktivitate
        fields = ["veids", "minutes"]
        labels = {"veids": "Aktivitate", "minutes": "Ilgums (min)"}
        widgets = {"minutes": forms.NumberInput(attrs={"min": 1, "max": 600, "placeholder": "piem. 30"})}


class ProduktsForm(forms.ModelForm):
    class Meta:
        model = Produkts
        fields = ["nosaukums", "kcal_100g"]
        labels = {"nosaukums": "Nosaukums", "kcal_100g": "kcal uz 100 g"}
        widgets = {"kcal_100g": forms.NumberInput(attrs={"min": 0, "max": 900})}


class ProfilsForm(forms.ModelForm):
    class Meta:
        model = Profils
        fields = ["svars", "dienas_merkis"]
        widgets = {
            "svars": forms.NumberInput(attrs={"min": 30, "max": 250}),
            "dienas_merkis": forms.NumberInput(attrs={"min": 1000, "max": 5000, "step": 50}),
        }
