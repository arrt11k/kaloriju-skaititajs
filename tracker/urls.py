from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import PieteiksanasForma

urlpatterns = [
    path("", views.diena, name="diena"),
    path("statistika/", views.statistika, name="statistika"),
    path("produkti/", views.produkti, name="produkti"),
    path("profils/", views.profils, name="profils"),
    path(
        "pieslegties/",
        auth_views.LoginView.as_view(
            template_name="tracker/pieslegties.html",
            authentication_form=PieteiksanasForma,
            redirect_authenticated_user=True,
        ),
        name="pieslegties",
    ),
    path("iziet/", auth_views.LogoutView.as_view(), name="iziet"),
    path("registreties/", views.registreties, name="registreties"),
]
