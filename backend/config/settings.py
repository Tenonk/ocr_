import os
from pathlib import Path

from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent

# En local, lit backend/.env (sur Vercel, les variables viennent du projet).
_env = BASE_DIR / ".env"
if _env.exists():
    for ligne in _env.read_text(encoding="utf-8").splitlines():
        cle, sep, valeur = ligne.strip().partition("=")
        if sep and not cle.startswith("#"):
            os.environ.setdefault(cle.strip(), valeur.strip().strip("'\""))

DEBUG = os.environ.get("DJANGO_DEBUG") == "1"
# L'API n'a ni session ni cookie : une clé aléatoire par démarrage suffit.
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or get_random_secret_key()
# Aucune URL n'est construite à partir de l'en-tête Host.
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "*").split(",")

INSTALLED_APPS = ["extraction"]
MIDDLEWARE = ["django.middleware.security.SecurityMiddleware"]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {}
USE_TZ = True
LANGUAGE_CODE = "fr"

# Les documents restent en mémoire : rien n'est écrit sur le disque.
FILE_UPLOAD_HANDLERS = ["django.core.files.uploadhandler.MemoryFileUploadHandler"]
TAILLE_MAX_FICHIER = 4 * 1024 * 1024  # la requête Vercel est limitée à 4,5 Mo
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024
PAGES_MAX = 5
