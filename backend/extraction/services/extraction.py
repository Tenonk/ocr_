"""Cas d'usage principal : document + contexte -> texte localisé et résultat structuré."""

import threading
from collections.abc import Callable

from pipeline import llm, ocr

from ..contexte import Contexte
from ..erreurs import ServiceOccupe
from . import documents
from .cache import CacheDocument
from .limiteur import quota_llm_disponible

ATTENTE_OCR = 40
# Une instance Vercel peut servir plusieurs requêtes à la fois : un seul OCR
# simultané évite de saturer ses 2 Go, et pdfium n'accepte pas plusieurs threads.
_verrou = threading.BoundedSemaphore(1)


class ServiceExtraction:
    """Les dépendances sont injectées : l'OCR et le LLM se remplacent dans les tests."""

    def __init__(
        self,
        lire_page: Callable = ocr.extraire_page,
        structurer: Callable = llm.structurer,
        llm_configure: Callable[[], bool] = llm.est_configure,
        quota_disponible: Callable[[], bool] = quota_llm_disponible,
    ):
        self._lire_page = lire_page
        self._structurer = structurer
        self._llm_configure = llm_configure
        self._quota_disponible = quota_disponible

    def executer(self, octets: bytes, contexte: Contexte, utiliser_cache: bool = True) -> dict:
        cache = CacheDocument(octets, utiliser_cache)
        pages, total, ocr_en_cache = self._lire_document(octets, cache)
        textes = [ligne["texte"] for page in pages for ligne in page["lignes"]]

        avertissements = []
        if total > len(pages):
            avertissements.append(f"Seules les {len(pages)} premières pages sur {total} ont été lues.")
        structure, llm_en_cache, avertissement = self._interpreter(textes, contexte, cache)
        if avertissement:
            avertissements.append(avertissement)
        return {
            "pages": pages,
            "structure": structure,
            "format": contexte.format,
            "avertissements": avertissements,
            "cache": {"ocr": ocr_en_cache, "llm": llm_en_cache},
        }

    def _lire_document(self, octets, cache):
        if not _verrou.acquire(timeout=ATTENTE_OCR):
            raise ServiceOccupe("Le service est très demandé. Réessaie dans un instant.", 10)
        try:
            images, total = documents.ouvrir(octets)
            lignes_par_page = cache.lire("ocr")
            en_cache = lignes_par_page is not None
            if not en_cache:
                lignes_par_page = self._numeroter([self._lire_page(image) for image in images])
        finally:
            _verrou.release()
        if not en_cache:
            cache.ecrire("ocr", lignes_par_page)
        pages = [
            {
                "apercu": documents.apercu(image),
                "largeur": image.width,
                "hauteur": image.height,
                "lignes": lignes,
            }
            for image, lignes in zip(images, lignes_par_page, strict=True)
        ]
        return pages, total, en_cache

    @staticmethod
    def _numeroter(pages):
        """Numérote les lignes sur tout le document : le LLM cite ces numéros."""
        numero, resultat = 0, []
        for page in pages:
            lignes = []
            for mots in page:
                numero += 1
                lignes.append({"numero": numero, "texte": " ".join(m["texte"] for m in mots), "mots": mots})
            resultat.append(lignes)
        return resultat

    def _interpreter(self, textes, contexte, cache):
        """Renvoie (structure, vient du cache, avertissement)."""
        if not textes:
            return None, False, "Aucun texte détecté. Essaie une image plus nette ou mieux cadrée."
        if not self._llm_configure():
            return None, False, "GROQ_API_KEY n'est pas configurée : seul le texte brut est disponible."
        variante = f"{llm.MODELE}:{contexte.empreinte()}"
        structure = cache.lire("llm", variante)
        if structure is not None:
            return structure, True, None
        if not self._quota_disponible():
            return None, False, "Le quota d'analyse du jour est atteint : seul le texte brut est disponible."
        try:
            structure = self._structurer(textes, contexte)
        except llm.ErreurLLM as e:
            return None, False, f"{e} Le texte brut reste disponible."
        cache.ecrire("llm", structure, variante)
        return structure, False, None
