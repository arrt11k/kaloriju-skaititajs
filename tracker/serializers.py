"""Ienākošo datu validācija REST API pieprasījumiem."""
from rest_framework import serializers

from . import kalorijas as k


class ProduktsSerializer(serializers.Serializer):
    nosaukums = serializers.CharField(max_length=80, trim_whitespace=True)
    kategorija = serializers.CharField(max_length=40, trim_whitespace=True)
    kcal_100g = serializers.IntegerField(min_value=0, max_value=900)
    olbaltumvielas = serializers.FloatField(min_value=0, max_value=100, default=0)
    tauki = serializers.FloatField(min_value=0, max_value=100, default=0)
    oglhidrati = serializers.FloatField(min_value=0, max_value=100, default=0)
    vieniba = serializers.ChoiceField(choices=["g", "ml"], default="g")
    alkohols_proc = serializers.FloatField(min_value=0, max_value=96, default=0)


class EdiensSerializer(serializers.Serializer):
    produkts_id = serializers.CharField(max_length=24)
    grami = serializers.IntegerField(min_value=1, max_value=5000)
    edienreize = serializers.ChoiceField(choices=list(k.EDIENREIZES))


class AktivitateSerializer(serializers.Serializer):
    veids = serializers.ChoiceField(choices=list(k.AKTIVITATES))
    minutes = serializers.IntegerField(min_value=1, max_value=600)


class UdensSerializer(serializers.Serializer):
    glazes = serializers.IntegerField(min_value=0, max_value=20)


class CigaresuSerializer(serializers.Serializer):
    skaits = serializers.IntegerField(min_value=0, max_value=100)


class ProfilsSerializer(serializers.Serializer):
    svars = serializers.FloatField(min_value=30, max_value=250)
    augums = serializers.IntegerField(min_value=120, max_value=230)
    vecums = serializers.IntegerField(min_value=12, max_value=100)
    dzimums = serializers.ChoiceField(choices=["v", "s"])
    limenis = serializers.ChoiceField(choices=list(k.AKTIVITATES_LIMENI))
    dienas_merkis = serializers.IntegerField(min_value=1000, max_value=5000)
    udens_merkis = serializers.IntegerField(min_value=1, max_value=20, required=False)
