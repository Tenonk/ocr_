import base64
import io
import logging

import pypdfium2 as pdfium
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from PIL import Image, ImageOps

from pipeline.llm import ErreurLLM, llm_configure, structurer_avec_llm
from pipeline.ocr import extraire_page

journal = logging.getLogger(__name__)
Image.MAX_IMAGE_PIXELS = 40_000_000
COTE_MAX = 2400
CONTEXTE_MAX = 2000


class DocumentInvalide(Exception):
    pass


def _erreur(message, statut=400):
    return JsonResponse({"erreur": message}, status=statut)


def _ouvrir_pdf(octets):
    try:
        pdf = pdfium.PdfDocument(octets)
    except pdfium.PdfiumError as e:
        raise DocumentInvalide("PDF illisible ou protégé par un mot de passe.") from e
    try:
        pages = []
        for i in range(min(len(pdf), settings.PAGES_MAX)):
            page = pdf[i]
            echelle = min(200 / 72, COTE_MAX / max(page.get_size()))
            pages.append(page.render(scale=echelle).to_pil().convert("RGB"))
        return pages, len(pdf)
    finally:
        pdf.close()


def _ouvrir_image(octets):
    try:
        image = Image.open(io.BytesIO(octets), formats=["JPEG", "PNG", "WEBP"])
        if image.width * image.height > Image.MAX_IMAGE_PIXELS:
            raise DocumentInvalide("Image trop grande (40 mégapixels maximum).")
        image = ImageOps.exif_transpose(image)
        if image.mode in ("RGBA", "LA", "P"):  # captures d'écran : fond blanc
            image = image.convert("RGBA")
            fond = Image.new("RGBA", image.size, "white")
            image = Image.alpha_composite(fond, image)
        image = image.convert("RGB")
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as e:
        raise DocumentInvalide("Format non supporté : envoie un JPG, PNG, WebP ou PDF.") from e
    image.thumbnail((COTE_MAX, COTE_MAX))
    return [image], 1


def _apercu(image):
    vignette = image.copy()
    vignette.thumbnail((1300, 1300))
    tampon = io.BytesIO()
    vignette.save(tampon, "JPEG", quality=70)
    return "data:image/jpeg;base64," + base64.b64encode(tampon.getvalue()).decode()


@require_GET
def sante(request):
    return JsonResponse({"statut": "ok", "llm": llm_configure()})


@require_POST
def extraire(request):
    fichier = request.FILES.get("fichier")
    contexte = request.POST.get("contexte", "").strip()[:CONTEXTE_MAX]
    if not fichier:
        return _erreur("Ajoute un fichier à analyser.")
    if fichier.size > settings.TAILLE_MAX_FICHIER:
        return _erreur("Fichier trop lourd (4 Mo maximum).", 413)

    octets = fichier.read()
    try:
        ouvrir = _ouvrir_pdf if octets[:1024].lstrip().startswith(b"%PDF") else _ouvrir_image
        images, total = ouvrir(octets)
    except DocumentInvalide as e:
        return _erreur(str(e))

    try:
        pages, textes = [], []
        for image in images:
            lignes = []
            for mots in extraire_page(image):
                textes.append(" ".join(m["texte"] for m in mots))
                lignes.append({"numero": len(textes), "texte": textes[-1], "mots": mots})
            pages.append(
                {"apercu": _apercu(image), "largeur": image.width, "hauteur": image.height, "lignes": lignes}
            )
    except Exception:
        journal.exception("Échec OCR")
        return _erreur("L'OCR a échoué sur ce document.", 500)

    structure, avertissements = None, []
    if total > len(images):
        avertissements.append(f"Seules les {len(images)} premières pages sur {total} ont été lues.")
    if not textes:
        avertissements.append("Aucun texte détecté. Essaie une image plus nette ou mieux cadrée.")
    elif not llm_configure():
        avertissements.append(
            "GROQ_API_KEY n'est pas configurée : seul le texte brut est disponible, sans tenir compte du contexte."
        )
    else:
        try:
            structure = structurer_avec_llm(textes, contexte)
        except ErreurLLM as e:
            avertissements.append(f"{e} Le texte brut reste disponible.")

    reponse = JsonResponse({"pages": pages, "structure": structure, "avertissements": avertissements})
    reponse["Cache-Control"] = "no-store"
    return reponse
