"""
Django iebūvēto lietotņu konfigurācija darbam ar MongoDB.

Lietotāji, sesijas un administrēšanas dati glabājas tajā pašā MongoDB datubāzē,
tāpēc primārās atslēgas ir MongoDB ObjectId, nevis veseli skaitļi.
"""
from django.contrib.admin.apps import AdminConfig
from django.contrib.auth.apps import AuthConfig
from django.contrib.contenttypes.apps import ContentTypesConfig

OBJECT_ID = "django_mongodb_backend.fields.ObjectIdAutoField"


class MongoAdminConfig(AdminConfig):
    default_auto_field = OBJECT_ID


class MongoAuthConfig(AuthConfig):
    default_auto_field = OBJECT_ID


class MongoContentTypesConfig(ContentTypesConfig):
    default_auto_field = OBJECT_ID
