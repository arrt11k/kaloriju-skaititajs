"""MongoDB pieslēgums. Klients tiek izveidots vienreiz un izmantots atkārtoti."""
from django.conf import settings
from pymongo import ASCENDING, MongoClient

_klients = None


def get_db():
    global _klients
    if _klients is None:
        _klients = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000, tz_aware=True)
    return _klients[settings.MONGODB_DB]


def izveidot_indeksus(db=None):
    db = db if db is not None else get_db()
    # Katram lietotājam ir tikai viens dokuments par katru dienu
    db.dienas.create_index([("lietotajs", ASCENDING), ("datums", ASCENDING)], unique=True)
    db.produkti.create_index([("nosaukums_mazie", ASCENDING)])
    db.produkti.create_index([("kategorija", ASCENDING)])
    db.produkti.create_index([("svitrkods", ASCENDING)], unique=True, sparse=True)
    db.profili.create_index([("lietotajs", ASCENDING)], unique=True)
