from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User


class RegistracijasForma(UserCreationForm):
    email = forms.EmailField(label="E-pasts", required=True)

    class Meta:
        model = User
        fields = ("username", "email")
        labels = {"username": "Lietotājvārds"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].help_text = "Līdz 150 simboliem: burti, cipari un @ . + - _"
        self.fields["password1"].label = "Parole"
        self.fields["password1"].help_text = "Vismaz 8 simboli, ne tikai cipari."
        self.fields["password2"].label = "Parole atkārtoti"
        self.fields["password2"].help_text = ""


class PieteiksanasForma(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Lietotājvārds"
        self.fields["password"].label = "Parole"
