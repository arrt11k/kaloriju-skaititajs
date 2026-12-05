from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("vesture/", views.vesture, name="vesture"),
    path("ediens/pievienot/", views.pievienot_ediens, name="pievienot_ediens"),
    path("ediens/<int:pk>/dzest/", views.dzest_ediens, name="dzest_ediens"),
    path("aktivitate/pievienot/", views.pievienot_aktivitate, name="pievienot_aktivitate"),
    path("aktivitate/<int:pk>/dzest/", views.dzest_aktivitate, name="dzest_aktivitate"),
    path("produkts/pievienot/", views.pievienot_produkts, name="pievienot_produkts"),
    path("profils/", views.saglabat_profils, name="saglabat_profils"),
]
