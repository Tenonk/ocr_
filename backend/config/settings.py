import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key

from config import env

BASE_DIR = Path(__file__).resolve().parent.parent
env.charger_fichier(BASE_DIR / ".env")

SUR_VERCEL = os.environ.get("VERCEL") == "1"
DEBUG = os.environ.get("DJANGO_DEBUG") == "1" and not SUR_VERCEL
REDIS_URL = os.environ.get("REDIS_URL") or os.environ.get("KV_URL")

# La clé signe et chiffre le cache. Avec Redis, toutes les instances doivent
# partager la même ; sans Redis, une clé aléatoire par démarrage suffit.
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if REDIS_URL and len(SECRET_KEY) < 32:
    raise ImproperlyConfigured("Avec Redis, DJANGO_SECRET_KEY doit contenir au moins 32 caractères.")
SECRET_KEY = SECRET_KEY or get_random_secret_key()

ALLOWED_HOSTS = [".vercel.app", "localhost", "127.0.0.1", *env.liste("DJANGO_ALLOWED_HOSTS")]

INSTALLED_APPS = ["extraction"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "extraction.middleware.SecuriteApi",
]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {}
USE_TZ = True
LANGUAGE_CODE = "fr"

# --- Sécurité HTTP ---
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https") if SUR_VERCEL else None
SECURE_HSTS_SECONDS = 31_536_000 if SUR_VERCEL else 0
SECURE_REFERRER_POLICY = "no-referrer"
X_FRAME_OPTIONS = "DENY"

# --- Documents : traités en mémoire, jamais écrits sur le disque ---
FILE_UPLOAD_HANDLERS = ["django.core.files.uploadhandler.MemoryFileUploadHandler"]
TAILLE_MAX_FICHIER = 4 * 1024 * 1024  # une requête Vercel est limitée à 4,5 Mo
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = 64 * 1024  # champs texte
DATA_UPLOAD_MAX_NUMBER_FIELDS = 20
DATA_UPLOAD_MAX_NUMBER_FILES = 1
PAGES_MAX = 5

# --- Cache ---
_LOCAL = {
    "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    "OPTIONS": {"MAX_ENTRIES": 2000},
}
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": REDIS_URL,
        "KEY_PREFIX": "doctr",
        "OPTIONS": {"socket_connect_timeout": 2, "socket_timeout": 2},
    }
    if REDIS_URL
    else {**_LOCAL, "LOCATION": "principal"},
    # Secours si Redis ne répond pas.
    "local": {**_LOCAL, "LOCATION": "secours"},
}
CACHE_DUREE = env.entier("CACHE_DUREE", 3600)

# --- Limites de débit ---
LIMITE_MINUTE = env.entier("LIMITE_MINUTE", 6)  # par adresse IP
LIMITE_JOUR = env.entier("LIMITE_JOUR", 60)  # par adresse IP
LIMITE_LLM_JOUR = env.entier("LIMITE_LLM_JOUR", 800)  # tout le site, protège le quota Groq

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
