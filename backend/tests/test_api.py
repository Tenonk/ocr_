"""python manage.py test (télécharger les modèles avant)."""
import io
import json
import os
from types import SimpleNamespace
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase
from PIL import Image, ImageDraw, ImageFont

from pipeline.ocr import _fusionner


def document(format_, nom, mode="RGB", taille=(900, 400), pages=1):
    image = Image.new(mode, taille, "white")
    dessin = ImageDraw.Draw(image)
    dessin.text((60, 60), "Facture 2026", fill="black", font=ImageFont.load_default(60))
    dessin.text((60, 200), "Total 24250 FCFA", fill="black", font=ImageFont.load_default(60))
    tampon = io.BytesIO()
    options = {"save_all": True, "append_images": [image] * (pages - 1)} if format_ == "PDF" else {}
    image.save(tampon, format_, **options)
    return SimpleUploadedFile(nom, tampon.getvalue())


class ApiTest(SimpleTestCase):
    def envoyer(self, fichier, contexte="", cle=""):
        with patch.dict(os.environ, {"GROQ_API_KEY": cle}):
            return self.client.post("/api/extraire", {"fichier": fichier, "contexte": contexte})

    def textes(self, reponse):
        return [l["texte"] for p in reponse.json()["pages"] for l in p["lignes"]]

    def test_image_sans_cle(self):
        r = self.envoyer(document("PNG", "a.png", "RGBA"))
        self.assertEqual(self.textes(r), ["Facture 2026", "Total 24250 FCFA"])
        self.assertIsNone(r.json()["structure"])
        self.assertIn("GROQ_API_KEY", r.json()["avertissements"][0])

    def test_pdf_limite_a_cinq_pages(self):
        r = self.envoyer(document("PDF", "a.pdf", pages=6))
        self.assertEqual(len(r.json()["pages"]), 5)
        self.assertIn("sur 6", r.json()["avertissements"][0])

    def test_page_blanche(self):
        tampon = io.BytesIO()
        Image.new("RGB", (300, 300), "white").save(tampon, "PNG")
        r = self.envoyer(SimpleUploadedFile("b.png", tampon.getvalue()))
        self.assertIn("Aucun texte", r.json()["avertissements"][0])

    def test_fichiers_refuses(self):
        self.assertEqual(self.client.post("/api/extraire").status_code, 400)
        self.assertEqual(self.envoyer(SimpleUploadedFile("a.png", b"abc")).status_code, 400)
        self.assertEqual(self.envoyer(SimpleUploadedFile("a.pdf", b"%PDF-1.4 abc")).status_code, 400)
        self.assertEqual(self.envoyer(SimpleUploadedFile("a.png", b"0" * (4 * 1024 * 1024 + 1))).status_code, 413)

    def test_contexte_transmis_au_llm(self):
        contenu = {
            "type_document": "Facture",
            "champs": [{"nom": "Total", "valeur": "24250 FCFA", "lignes": [2, 99]}],
            "tableaux": [],
        }
        with patch("pipeline.llm.Groq") as groq:
            creer = groq.return_value.chat.completions.create
            creer.return_value = SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(contenu)))]
            )
            r = self.envoyer(document("JPEG", "a.jpg"), "je veux le total", "x")
            message = creer.call_args.kwargs["messages"][1]["content"]
        self.assertIn("je veux le total", message)
        self.assertIn("2: Total 24250 FCFA", message)
        self.assertEqual(r.json()["structure"]["champs"][0]["lignes"], [2])

    def test_panne_llm_garde_le_texte(self):
        with patch("pipeline.llm.Groq", side_effect=RuntimeError("panne")):
            r = self.envoyer(document("JPEG", "a.jpg"), "", "x")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(self.textes(r)), 2)
        self.assertIn("échoué", r.json()["avertissements"][0])

    def test_mot_large(self):
        image = Image.new("RGB", (1500, 200), "white")
        ImageDraw.Draw(image).text((40, 60), "anticonstitutionnellement@exemple.com", fill="black", font=ImageFont.load_default(60))
        tampon = io.BytesIO()
        image.save(tampon, "PNG")
        r = self.envoyer(SimpleUploadedFile("c.png", tampon.getvalue()))
        self.assertEqual(self.textes(r), ["anticonstitutionnellement@exemple.com"])

    def test_fusion(self):
        self.assertEqual(_fusionner("anticonst", "constitut", 5), "anticonstitut")
