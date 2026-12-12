"""
RESTful API. Resursi tiek adresēti ar URL, darbības - ar HTTP metodēm
(GET - nolasīt, POST - izveidot, PUT - aizvietot, DELETE - dzēst),
atbildes ir JSON formātā ar atbilstošiem statusa kodiem.
"""
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.reverse import reverse
from rest_framework.views import APIView as BazesAPIView

from . import kalorijas as k
from . import repository as repo
from .serializers import (
    AktivitateSerializer,
    CigaresuSerializer,
    EdiensSerializer,
    ProduktsSerializer,
    ProfilsSerializer,
    UdensSerializer,
)


class APIView(BazesAPIView):
    """Bāzes klase ar lasāmu nosaukumu pārlūkojamajā API."""

    view_name = None

    def get_view_name(self):
        return self.view_name or super().get_view_name()


def _datums_vai_404(datums):
    d = repo.derigs_datums(datums)
    if d is None:
        return None, Response({"kluda": "Nederīgs datums, jābūt formātā GGGG-MM-DD."}, status=status.HTTP_400_BAD_REQUEST)
    return d, None


class ApiSakums(APIView):
    """Pieejamo API resursu saraksts."""

    view_name = "API sākums"

    def get(self, request):
        sodien = timezone.localdate().isoformat()
        return Response({
            "produkti": reverse("api-produkti", request=request),
            "diena": reverse("api-diena", args=[sodien], request=request),
            "statistika": reverse("api-statistika", request=request),
            "profils": reverse("api-profils", request=request),
            "aktivitasu_veidi": reverse("api-vardnicas", request=request),
        })


class Vardnicas(APIView):
    """Aktivitāšu veidi, ēdienreizes un produktu kategorijas formām."""

    view_name = "Vārdnīcas"

    def get(self, request):
        return Response({
            "aktivitates": [{"kods": kods, "nosaukums": n, "met": met} for kods, (n, met) in k.AKTIVITATES.items()],
            "edienreizes": [{"kods": kods, "nosaukums": n} for kods, n in k.EDIENREIZES.items()],
            "kategorijas": repo.kategorijas(),
        })


class ProduktuSaraksts(APIView):
    view_name = "Produktu saraksts"

    def get_permissions(self):
        return [IsAdminUser()] if self.request.method == "POST" else [IsAuthenticated()]

    def get(self, request):
        q = request.query_params.get("q", "").strip()
        kategorija = request.query_params.get("kategorija", "").strip()
        limits = 20 if q else 200
        return Response(repo.meklet_produktus(q, kategorija, limits))

    def post(self, request):
        s = ProduktsSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        return Response(repo.pievienot_produktu(s.validated_data), status=status.HTTP_201_CREATED)


class ProduktsDetal(APIView):
    view_name = "Produkts"

    def get_permissions(self):
        return [IsAdminUser()] if self.request.method == "DELETE" else [IsAuthenticated()]

    def get(self, request, produkts_id):
        p = repo.atrast_produktu(produkts_id)
        if not p:
            return Response({"kluda": "Produkts nav atrasts."}, status=status.HTTP_404_NOT_FOUND)
        return Response(repo.produkts_json(p))

    def delete(self, request, produkts_id):
        if not repo.dzest_produktu(produkts_id):
            return Response({"kluda": "Produkts nav atrasts."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class Diena(APIView):
    view_name = "Diena"

    def get(self, request, datums):
        d, kluda = _datums_vai_404(datums)
        return kluda or Response(repo.iegut_dienu(request.user.id, d))


class DienasEdieni(APIView):
    view_name = "Dienas ēdieni"

    def post(self, request, datums):
        d, kluda = _datums_vai_404(datums)
        if kluda:
            return kluda
        s = EdiensSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        produkts = repo.atrast_produktu(s.validated_data["produkts_id"])
        if not produkts:
            return Response({"produkts_id": ["Produkts nav atrasts."]}, status=status.HTTP_400_BAD_REQUEST)
        repo.pievienot_edienu(request.user.id, d, produkts, s.validated_data["grami"], s.validated_data["edienreize"])
        return Response(repo.iegut_dienu(request.user.id, d), status=status.HTTP_201_CREATED)


class DienasEdiens(APIView):
    view_name = "Dienas ēdiens"

    def delete(self, request, datums, ieraksta_id):
        d, kluda = _datums_vai_404(datums)
        if kluda:
            return kluda
        if not repo.dzest_no_masiva(request.user.id, d, "edieni", ieraksta_id):
            return Response({"kluda": "Ieraksts nav atrasts."}, status=status.HTTP_404_NOT_FOUND)
        return Response(repo.iegut_dienu(request.user.id, d))


class DienasAktivitates(APIView):
    view_name = "Dienas aktivitātes"

    def post(self, request, datums):
        d, kluda = _datums_vai_404(datums)
        if kluda:
            return kluda
        s = AktivitateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        repo.pievienot_aktivitati(request.user.id, d, s.validated_data["veids"], s.validated_data["minutes"])
        return Response(repo.iegut_dienu(request.user.id, d), status=status.HTTP_201_CREATED)


class DienasAktivitate(APIView):
    view_name = "Dienas aktivitāte"

    def delete(self, request, datums, ieraksta_id):
        d, kluda = _datums_vai_404(datums)
        if kluda:
            return kluda
        if not repo.dzest_no_masiva(request.user.id, d, "aktivitates", ieraksta_id):
            return Response({"kluda": "Ieraksts nav atrasts."}, status=status.HTTP_404_NOT_FOUND)
        return Response(repo.iegut_dienu(request.user.id, d))


class DienasUdens(APIView):
    view_name = "Dienas ūdens"

    def put(self, request, datums):
        d, kluda = _datums_vai_404(datums)
        if kluda:
            return kluda
        s = UdensSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        repo.iestatit_udeni(request.user.id, d, s.validated_data["glazes"])
        return Response(repo.iegut_dienu(request.user.id, d))


class DienasCigaretes(APIView):
    view_name = "Dienas cigaretes"

    def put(self, request, datums):
        d, kluda = _datums_vai_404(datums)
        if kluda:
            return kluda
        s = CigaresuSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        repo.iestatit_cigaretes(request.user.id, d, s.validated_data["skaits"])
        return Response(repo.iegut_dienu(request.user.id, d))


class Katalogs(APIView):
    """Produktu katalogs pa lapām: ?q=&kategorija=&kartot=&virziens=1|-1&lapa=1"""

    view_name = "Produktu katalogs"

    def get(self, request):
        p = request.query_params

        def skaitlis(nosaukums, noklusejums):
            try:
                return int(p.get(nosaukums, noklusejums))
            except ValueError:
                return noklusejums

        return Response(repo.katalogs(
            p.get("q", "").strip()[:80], p.get("kategorija", "").strip()[:40], p.get("kartot", "nosaukums"),
            skaitlis("virziens", 1), max(1, skaitlis("lapa", 1)),
        ))


class Statistika(APIView):
    view_name = "Statistika"

    def get(self, request):
        try:
            dienas = int(request.query_params.get("dienas", 7))
        except ValueError:
            dienas = 7
        dienas = min(max(dienas, 1), 90)
        return Response(repo.statistika(request.user.id, dienas))


class Profils(APIView):
    view_name = "Profils"

    def get(self, request):
        profils = repo.iegut_profilu(request.user.id)
        profils["ieteicamais_merkis"] = k.ieteicamais_merkis(
            profils["svars"], profils["augums"], profils["vecums"], profils["dzimums"], profils["limenis"]
        )
        return Response(profils)

    def put(self, request):
        s = ProfilsSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        return Response(repo.saglabat_profilu(request.user.id, s.validated_data))
