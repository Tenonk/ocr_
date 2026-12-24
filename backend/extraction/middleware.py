import logging

from django.http import JsonResponse

from .erreurs import ErreurApi

journal = logging.getLogger(__name__)


def reponse_erreur(message, statut, attente=None):
    reponse = JsonResponse({"erreur": message}, status=statut)
    if attente:
        reponse["Retry-After"] = str(attente)
    return reponse


class SecuriteApi:
    """Refuse les appels venus d'autres sites, uniformise les erreurs et les en-têtes."""

    def __init__(self, suite):
        self.suite = suite

    def __call__(self, requete):
        # En-tête posé par le navigateur, impossible à falsifier depuis une page web.
        if requete.method == "POST" and requete.headers.get("Sec-Fetch-Site") == "cross-site":
            reponse = reponse_erreur("Origine non autorisée.", 403)
        else:
            reponse = self.suite(requete)
        reponse["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        reponse["Cache-Control"] = "no-store"
        return reponse

    def process_exception(self, requete, erreur):
        if isinstance(erreur, ErreurApi):
            return reponse_erreur(erreur.message, erreur.statut, erreur.attente)
        # Le détail reste dans les journaux, jamais dans la réponse.
        journal.error("Erreur inattendue sur %s", requete.path, exc_info=erreur)
        return reponse_erreur("Une erreur est survenue pendant le traitement.", 500)
