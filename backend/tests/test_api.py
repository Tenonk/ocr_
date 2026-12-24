"""Tests de bout en bout avec le véritable OCR (modèles requis)."""

import os
from unittest.mock import patch

from django.core.cache import cache
from django.test import Client, SimpleTestCase, override_settings

from pipeline.ocr import _fusionner

from .outils import document, fichier


@patch.dict(os.environ, {"GROQ_API_KEY": ""})
@override_settings(LIMITE_MINUTE=50)
class ApiTest(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def envoyer(self, octets=None, nom="doc.png", entetes=None, **champs):
        return self.client.post("/api/extraire", {"fichier": fichier(octets, nom), **champs}, headers=entetes)

    def textes(self, reponse):
        return [ligne["texte"] for page in reponse.json()["pages"] for ligne in page["lignes"]]

    def test_image_transparente(self):
        r = self.envoyer(document(mode="RGBA"))
        self.assertEqual(self.textes(r), ["Facture 2026", "Total 24250 FCFA"])
        self.assertIn("GROQ_API_KEY", r.json()["avertissements"][0])

    def test_pdf_limite_a_cinq_pages(self):
        r = self.envoyer(document("PDF", pages=6), "a.pdf")
        self.assertEqual(len(r.json()["pages"]), 5)
        self.assertIn("sur 6", r.json()["avertissements"][0])

    def test_mot_large(self):
        r = self.envoyer(document(lignes=["anticonstitutionnellement@exemple.com"], largeur=1500))
        self.assertEqual(self.textes(r), ["anticonstitutionnellement@exemple.com"])
        self.assertEqual(_fusionner("anticonst", "constitut", 5), "anticonstitut")

    def test_page_blanche(self):
        self.assertIn("Aucun texte", self.envoyer(document(lignes=[])).json()["avertissements"][0])

    def test_refus(self):
        self.assertEqual(self.client.post("/api/extraire").status_code, 400)
        self.assertEqual(self.client.get("/api/extraire").status_code, 405)
        self.assertEqual(self.envoyer(b"abc").status_code, 400)
        self.assertEqual(self.envoyer(b"%PDF-1.4 abc", "a.pdf").status_code, 400)
        self.assertEqual(self.envoyer(b"0" * (4 * 1024 * 1024 + 1)).status_code, 413)
        self.assertEqual(self.envoyer(format="xml").status_code, 400)

    def test_autre_site_refuse(self):
        self.assertEqual(self.envoyer(entetes={"Sec-Fetch-Site": "cross-site"}).status_code, 403)

    @override_settings(LIMITE_MINUTE=1)
    def test_debit(self):
        self.envoyer(b"abc")
        r = self.envoyer(b"abc")
        self.assertEqual(r.status_code, 429)
        self.assertGreater(int(r["Retry-After"]), 0)

    def test_erreur_interne_masquee(self):
        with patch("extraction.views.service.executer", side_effect=RuntimeError("secret")):
            r = Client(raise_request_exception=False).post("/api/extraire", {"fichier": fichier()})
        self.assertEqual(r.status_code, 500)
        self.assertNotIn("secret", r.content.decode())

    def test_entetes(self):
        r = self.client.get("/api/sante")
        self.assertIn("default-src 'none'", r["Content-Security-Policy"])
        self.assertEqual((r["X-Frame-Options"], r["X-Content-Type-Options"]), ("DENY", "nosniff"))
        self.assertEqual(r["Cache-Control"], "no-store")
