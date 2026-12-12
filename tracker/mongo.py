"""MongoDB pieslēgums. Klients tiek izveidots vienreiz un izmantots atkārtoti."""
import threading

from django.conf import settings
from pymongo import ASCENDING, MongoClient

_klients = None
_slegs = threading.Lock()


def ir_demo_rezims():
    """Demonstrācijas režīms: MONGODB_URI=mongomock:// - datubāze atmiņā, bez MongoDB servera."""
    return settings.MONGODB_URI.startswith("mongomock://")


def get_db():
    global _klients
    if _klients is None:
        with _slegs:
            if _klients is None:
                if ir_demo_rezims():
                    import mongomock

                    _klients = mongomock.MongoClient(tz_aware=True)
                    _sagatavot_demo_datus()
                else:
                    _klients = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000, tz_aware=True)
    return _klients[settings.MONGODB_DB]


def _sagatavot_demo_datus():
    """Atmiņas datubāzi pēc palaišanas aizpilda ar produktu katalogu un demonstrācijas datiem."""
    import os

    from django.contrib.auth.models import User
    from django.core.management import call_command

    call_command("sagatavot", verbosity=0)
    vards = os.getenv("DJANGO_SUPERUSER_USERNAME")
    if vards and User.objects.filter(username=vards).exists():
        call_command("demo_dati", vards, verbosity=0)


def izveidot_indeksus(db=None):
    db = db if db is not None else get_db()
    # Katram lietotājam ir tikai viens dokuments par katru dienu
    db.dienas.create_index([("lietotajs", ASCENDING), ("datums", ASCENDING)], unique=True)
    db.produkti.create_index([("nosaukums_mazie", ASCENDING)])
    db.produkti.create_index([("kategorija", ASCENDING)])
    db.profili.create_index([("lietotajs", ASCENDING)], unique=True)
