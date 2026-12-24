"""Ouverture sûre des fichiers reçus : le contenu fait foi, pas le nom ni le type annoncé."""

import base64
import io

import pypdfium2 as pdfium
from django.conf import settings
from PIL import Image, ImageOps

from ..erreurs import RequeteInvalide

PIXELS_MAX = 40_000_000
COTE_MAX = 2400
Image.MAX_IMAGE_PIXELS = PIXELS_MAX


def ouvrir(octets: bytes) -> tuple[list[Image.Image], int]:
    """Renvoie les pages en RGB et le nombre total de pages du document."""
    if octets[:1024].lstrip().startswith(b"%PDF"):
        return _ouvrir_pdf(octets)
    return [_ouvrir_image(octets)], 1


def _ouvrir_pdf(octets):
    try:
        pdf = pdfium.PdfDocument(octets)
    except pdfium.PdfiumError as e:
        raise RequeteInvalide("PDF illisible ou protégé par un mot de passe.") from e
    try:
        pages = []
        for i in range(min(len(pdf), settings.PAGES_MAX)):
            page = pdf[i]
            echelle = min(200 / 72, COTE_MAX / max(page.get_size()))
            pages.append(page.render(scale=echelle).to_pil().convert("RGB"))
        return pages, len(pdf)
    except (pdfium.PdfiumError, ValueError, ZeroDivisionError) as e:
        raise RequeteInvalide("Une page de ce PDF ne peut pas être affichée.") from e
    finally:
        pdf.close()


def _ouvrir_image(octets):
    try:
        image = Image.open(io.BytesIO(octets), formats=["JPEG", "PNG", "WEBP"])
        if image.width * image.height > PIXELS_MAX:  # avant tout décodage
            raise RequeteInvalide("Image trop grande (40 mégapixels maximum).")
        image = ImageOps.exif_transpose(image)
        if image.mode in ("RGBA", "LA", "P"):  # captures d'écran : fond blanc
            image = image.convert("RGBA")
            image = Image.alpha_composite(Image.new("RGBA", image.size, "white"), image)
        image = image.convert("RGB")
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as e:
        raise RequeteInvalide("Format non supporté : envoie un JPG, PNG, WebP ou PDF.") from e
    image.thumbnail((COTE_MAX, COTE_MAX))
    return image


def apercu(image: Image.Image) -> str:
    vignette = image.copy()
    vignette.thumbnail((1300, 1300))
    tampon = io.BytesIO()
    vignette.save(tampon, "JPEG", quality=70)
    return "data:image/jpeg;base64," + base64.b64encode(tampon.getvalue()).decode()
