from django.urls import path

from . import api

DATUMS = "<str:datums>"

urlpatterns = [
    path("", api.ApiSakums.as_view(), name="api-sakums"),
    path("vardnicas/", api.Vardnicas.as_view(), name="api-vardnicas"),
    path("katalogs/", api.Katalogs.as_view(), name="api-katalogs"),
    path("produkti/", api.ProduktuSaraksts.as_view(), name="api-produkti"),
    path("produkti/<str:produkts_id>/", api.ProduktsDetal.as_view(), name="api-produkts"),
    path(f"dienas/{DATUMS}/", api.Diena.as_view(), name="api-diena"),
    path(f"dienas/{DATUMS}/edieni/", api.DienasEdieni.as_view(), name="api-edieni"),
    path(f"dienas/{DATUMS}/edieni/<str:ieraksta_id>/", api.DienasEdiens.as_view(), name="api-ediens"),
    path(f"dienas/{DATUMS}/aktivitates/", api.DienasAktivitates.as_view(), name="api-aktivitates"),
    path(f"dienas/{DATUMS}/aktivitates/<str:ieraksta_id>/", api.DienasAktivitate.as_view(), name="api-aktivitate"),
    path(f"dienas/{DATUMS}/udens/", api.DienasUdens.as_view(), name="api-udens"),
    path(f"dienas/{DATUMS}/cigaretes/", api.DienasCigaretes.as_view(), name="api-cigaretes"),
    path("statistika/", api.Statistika.as_view(), name="api-statistika"),
    path("profils/", api.Profils.as_view(), name="api-profils"),
]
