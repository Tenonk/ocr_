"""Contexte de l'utilisateur : rôle, tâche, format de retour, clés, contraintes, langue."""

import json
import re
from dataclasses import asdict, dataclass

from .erreurs import RequeteInvalide

FORMATS = ("champs", "tableau", "texte", "json")
LANGUES = {"document": "la langue du document", "fr": "français", "en": "anglais"}
LONGUEURS = {"role": 200, "tache": 1500, "contraintes": 800}
CLES_MAX = 30
CLE_LONGUEUR_MAX = 60
_CONTROLE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


@dataclass(frozen=True)
class Contexte:
    role: str = ""
    tache: str = ""
    format: str = "champs"
    cles: tuple[str, ...] = ()
    contraintes: str = ""
    langue: str = "document"

    @classmethod
    def depuis_formulaire(cls, donnees) -> "Contexte":
        """Valide les champs reçus. Lève RequeteInvalide avec un message clair."""
        textes = {}
        for nom, maximum in LONGUEURS.items():
            texte = _CONTROLE.sub("", donnees.get(nom, "")).strip()
            if len(texte) > maximum:
                raise RequeteInvalide(f"Le champ « {nom} » dépasse {maximum} caractères.")
            textes[nom] = texte

        format_ = donnees.get("format", "champs")
        langue = donnees.get("langue", "document")
        if format_ not in FORMATS:
            raise RequeteInvalide("Format de retour inconnu.")
        if langue not in LANGUES:
            raise RequeteInvalide("Langue de retour inconnue.")

        brutes = re.split(r"[,;\n]", _CONTROLE.sub("", donnees.get("cles", "")))
        cles = tuple(dict.fromkeys(c.strip() for c in brutes if c.strip()))
        if len(cles) > CLES_MAX or any(len(c) > CLE_LONGUEUR_MAX for c in cles):
            raise RequeteInvalide(f"{CLES_MAX} clés maximum, de {CLE_LONGUEUR_MAX} caractères chacune.")
        if format_ == "json" and not cles:
            raise RequeteInvalide("Le format JSON a besoin d'au moins une clé.")
        if format_ not in ("champs", "json"):
            cles = ()
        return cls(**textes, format=format_, cles=cles, langue=langue)

    @property
    def langue_lisible(self) -> str:
        return LANGUES[self.langue]

    def empreinte(self) -> str:
        return json.dumps(asdict(self), sort_keys=True, ensure_ascii=False)
