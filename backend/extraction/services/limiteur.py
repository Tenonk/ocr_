"""Limiteur de débit à fenêtre fixe, partagé entre instances si Redis est configuré."""

import hashlib
import hmac
import ipaddress
import logging
import time
from dataclasses import dataclass
from functools import wraps

from django.conf import settings
from django.core.cache import caches

from ..erreurs import TropDeRequetes

journal = logging.getLogger(__name__)
MINUTE, JOUR = 60, 86_400


@dataclass(frozen=True)
class Etat:
    autorise: bool
    limite: int
    restant: int
    attente: int


def _incrementer(cache, cle, duree):
    for _ in range(2):
        cache.add(cle, 0, duree)
        try:
            return cache.incr(cle)
        except ValueError:  # la clé a expiré entre les deux appels
            continue
    return 1


def consommer(portee: str, identifiant: str, limite: int, fenetre: int) -> Etat:
    """Compte un passage et indique s'il est autorisé."""
    maintenant = int(time.time())
    attente = fenetre - maintenant % fenetre
    cle = f"debit:{portee}:{identifiant}:{maintenant // fenetre}"
    try:
        compte = _incrementer(caches["default"], cle, fenetre + 5)
    except Exception:
        # Redis en panne : on continue de limiter, instance par instance.
        journal.warning("Limiteur : repli sur la mémoire locale", exc_info=True)
        compte = _incrementer(caches["local"], cle, fenetre + 5)
    return Etat(compte <= limite, limite, max(0, limite - compte), attente)


def identifiant_client(requete) -> str:
    """Empreinte de l'adresse IP, pour ne pas stocker l'adresse elle-même."""
    brute = requete.META.get("REMOTE_ADDR", "")
    if settings.SUR_VERCEL:  # en-tête écrit par Vercel ; ailleurs il serait falsifiable
        brute = requete.headers.get("X-Vercel-Forwarded-For") or requete.headers.get("X-Real-Ip") or brute
    brute = brute.split(",")[0].strip()
    try:
        adresse = ipaddress.ip_address(brute)
        if adresse.version == 6:  # un abonné IPv6 dispose de tout un bloc /64
            brute = str(ipaddress.ip_network(f"{brute}/64", strict=False))
    except ValueError:
        brute = "inconnue"
    return hmac.new(settings.SECRET_KEY.encode(), f"ip:{brute}".encode(), hashlib.sha256).hexdigest()[:32]


def limiter_par_ip(vue):
    """Décorateur : applique les limites par minute et par jour."""

    @wraps(vue)
    def enveloppe(requete, *args, **kwargs):
        client = identifiant_client(requete)
        minute = consommer("minute", client, settings.LIMITE_MINUTE, MINUTE)
        if not minute.autorise:
            raise TropDeRequetes(f"Trop de demandes. Réessaie dans {minute.attente} s.", minute.attente)
        jour = consommer("jour", client, settings.LIMITE_JOUR, JOUR)
        if not jour.autorise:
            raise TropDeRequetes("Limite quotidienne atteinte. Reviens demain.", jour.attente)
        reponse = vue(requete, *args, **kwargs)
        reponse["RateLimit-Limit"] = str(minute.limite)
        reponse["RateLimit-Remaining"] = str(min(minute.restant, jour.restant))
        reponse["RateLimit-Reset"] = str(minute.attente)
        return reponse

    return enveloppe


def quota_llm_disponible() -> bool:
    return consommer("llm", "site", settings.LIMITE_LLM_JOUR, JOUR).autorise
