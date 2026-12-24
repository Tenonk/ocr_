"""Cache chiffré des résultats.

Les documents peuvent contenir des données personnelles. Chaque entrée est donc
chiffrée avec une clé dérivée du secret du serveur ET du contenu du fichier :
sans le fichier d'origine, une entrée de cache est illisible. Le fichier
lui-même n'est jamais stocké.
"""

import base64
import hashlib
import hmac
import json
import logging
import zlib

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.core.cache import cache

journal = logging.getLogger(__name__)
VERSION = "1"  # à changer si le format des résultats ou les modèles OCR changent


class CacheDocument:
    """Cache lié à un document. Une panne du cache ne bloque jamais l'extraction."""

    def __init__(self, octets: bytes, actif: bool = True):
        self.actif = actif
        self._empreinte = hashlib.sha256(octets).digest()
        self._chiffre = Fernet(base64.urlsafe_b64encode(self._deriver(b"chiffrement")))

    def _deriver(self, usage: bytes) -> bytes:
        secret = settings.SECRET_KEY.encode()
        return hmac.new(secret, usage + b"\0" + self._empreinte, hashlib.sha256).digest()

    def _cle(self, etape: str, variante: str) -> str:
        return f"{etape}:{self._deriver(f'{VERSION}:{etape}:{variante}'.encode()).hex()}"

    def lire(self, etape: str, variante: str = ""):
        if not self.actif:
            return None
        try:
            jeton = cache.get(self._cle(etape, variante))
            return json.loads(zlib.decompress(self._chiffre.decrypt(jeton))) if jeton else None
        except InvalidToken:
            return None
        except Exception:
            journal.warning("Cache illisible", exc_info=True)
            return None

    def ecrire(self, etape: str, valeur, variante: str = "") -> None:
        if not self.actif:
            return
        try:
            jeton = self._chiffre.encrypt(zlib.compress(json.dumps(valeur, ensure_ascii=False).encode()))
            cache.set(self._cle(etape, variante), jeton, settings.CACHE_DUREE)
        except Exception:
            journal.warning("Cache indisponible en écriture", exc_info=True)
