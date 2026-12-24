"""Couche HTTP : valide la requête, délègue au service, renvoie du JSON."""

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST

from pipeline.llm import est_configure

from .contexte import Contexte
from .erreurs import FichierTropLourd, RequeteInvalide
from .services.extraction import ServiceExtraction
from .services.limiteur import limiter_par_ip

service = ServiceExtraction()


@require_GET
def sante(requete):
    return JsonResponse({"statut": "ok", "llm": est_configure()})


@require_POST
@limiter_par_ip
def extraire(requete):
    fichier = requete.FILES.get("fichier")
    if not fichier:
        raise RequeteInvalide("Ajoute un fichier à analyser.")
    if fichier.size > settings.TAILLE_MAX_FICHIER:
        raise FichierTropLourd("Fichier trop lourd (4 Mo maximum).")
    contexte = Contexte.depuis_formulaire(requete.POST)
    sans_trace = requete.POST.get("sans_trace") == "1"
    return JsonResponse(service.executer(fichier.read(), contexte, utiliser_cache=not sans_trace))
