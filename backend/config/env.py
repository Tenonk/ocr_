"""Lecture des variables d'environnement."""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


def charger_fichier(chemin: Path) -> None:
    """Charge un .env local sans écraser les variables déjà définies."""
    if not chemin.exists():
        return
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        cle, separateur, valeur = ligne.strip().partition("=")
        if separateur and valeur and not cle.startswith("#"):
            os.environ.setdefault(cle.strip(), valeur.strip().strip("'\""))


def entier(nom: str, defaut: int) -> int:
    brut = os.environ.get(nom)
    if not brut:
        return defaut
    try:
        valeur = int(brut)
    except ValueError as e:
        raise ImproperlyConfigured(f"{nom} doit être un entier.") from e
    if valeur < 1:
        raise ImproperlyConfigured(f"{nom} doit être supérieur à 0.")
    return valeur


def liste(nom: str) -> list[str]:
    return [v.strip() for v in os.environ.get(nom, "").split(",") if v.strip()]
