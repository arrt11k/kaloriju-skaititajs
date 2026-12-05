from django.contrib import admin

from .models import Aktivitate, Ediens, Produkts, Profils

admin.site.register(Produkts)
admin.site.register(Ediens)
admin.site.register(Aktivitate)
admin.site.register(Profils)
