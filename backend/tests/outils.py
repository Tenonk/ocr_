import io

from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image, ImageDraw, ImageFont

STRUCTURE = {
    "type_document": "Facture",
    "reponse": "",
    "champs": [{"nom": "Total", "valeur": "24250", "lignes": [1]}],
    "tableaux": [],
}


def document(format_="PNG", mode="RGB", pages=1, lignes=("Facture 2026", "Total 24250 FCFA"), largeur=900):
    image = Image.new(mode, (largeur, 400), "white")
    for i, ligne in enumerate(lignes):
        position = (40, 60 + i * 140)
        ImageDraw.Draw(image).text(position, ligne, fill="black", font=ImageFont.load_default(60))
    tampon = io.BytesIO()
    options = {"save_all": True, "append_images": [image] * (pages - 1)} if format_ == "PDF" else {}
    image.save(tampon, format_, **options)
    return tampon.getvalue()


def fichier(octets=None, nom="doc.png"):
    return SimpleUploadedFile(nom, document() if octets is None else octets)


def fausse_page(_image):
    return [[{"texte": "Total", "confiance": 0.9, "boite": [0, 0, 1, 1]}]]
