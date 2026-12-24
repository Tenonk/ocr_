"""Tests rapides : OCR et LLM remplacés par des doublures."""

import copy
import json
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.core.cache import cache, caches
from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase, override_settings

from extraction.contexte import Contexte
from extraction.erreurs import RequeteInvalide, TropDeRequetes
from extraction.services import limiteur
from extraction.services.cache import CacheDocument
from extraction.services.extraction import ServiceExtraction
from pipeline import llm

from .outils import STRUCTURE, document, fausse_page


class Base(SimpleTestCase):
    def setUp(self):
        cache.clear()
        caches["local"].clear()


class ContexteTest(Base):
    def test_valide(self):
        c = Contexte.depuis_formulaire({"role": " comptable\x00 ", "format": "json", "cles": "a, b\na;"})
        self.assertEqual((c.role, c.cles), ("comptable", ("a", "b")))

    def test_refus(self):
        for donnees in (
            {"format": "xml"},
            {"langue": "xx"},
            {"format": "json"},
            {"tache": "x" * 1501},
            {"cles": ",".join(map(str, range(31)))},
        ):
            with self.subTest(donnees), self.assertRaises(RequeteInvalide):
                Contexte.depuis_formulaire(donnees)


class CacheTest(Base):
    def test_chiffre_et_lie_au_fichier(self):
        CacheDocument(b"un").ecrire("ocr", {"nom": "KONE"})
        self.assertEqual(CacheDocument(b"un").lire("ocr"), {"nom": "KONE"})
        self.assertIsNone(CacheDocument(b"deux").lire("ocr"))
        self.assertNotIn(b"KONE", repr(cache._cache).encode())

    def test_panne_sans_effet(self):
        with patch("extraction.services.cache.cache", get=Mock(side_effect=OSError), set=Mock(side_effect=OSError)):
            CacheDocument(b"x").ecrire("ocr", 1)
            self.assertIsNone(CacheDocument(b"x").lire("ocr"))


class LimiteurTest(Base):
    def appeler(self, **meta):
        return limiteur.limiter_par_ip(lambda r: HttpResponse())(RequestFactory().post("/", **meta))

    @override_settings(LIMITE_MINUTE=2)
    def test_par_ip(self):
        self.appeler(REMOTE_ADDR="1.1.1.1")
        self.assertEqual(self.appeler(REMOTE_ADDR="1.1.1.1")["RateLimit-Remaining"], "0")
        with self.assertRaises(TropDeRequetes):
            self.appeler(REMOTE_ADDR="1.1.1.1")
        self.appeler(REMOTE_ADDR="2.2.2.2")

    @override_settings(LIMITE_MINUTE=1)
    def test_entete_falsifie_ignore_hors_vercel(self):
        self.appeler(HTTP_X_REAL_IP="1.1.1.1")
        with self.assertRaises(TropDeRequetes):
            self.appeler(HTTP_X_REAL_IP="2.2.2.2")

    @override_settings(LIMITE_MINUTE=1, SUR_VERCEL=True)
    def test_ipv6_regroupee_par_bloc(self):
        self.appeler(HTTP_X_VERCEL_FORWARDED_FOR="2001:db8::1")
        with self.assertRaises(TropDeRequetes):
            self.appeler(HTTP_X_VERCEL_FORWARDED_FOR="2001:db8::2")

    def test_repli_si_redis_en_panne(self):
        panne = Mock(add=Mock(side_effect=OSError))
        with patch.object(limiteur, "caches", {"default": panne, "local": caches["local"]}):
            self.assertTrue(limiteur.consommer("t", "x", 1, 60).autorise)
            self.assertFalse(limiteur.consommer("t", "x", 1, 60).autorise)


class ServiceTest(Base):
    def setUp(self):
        super().setUp()
        self.ocr = Mock(side_effect=fausse_page)
        self.llm = Mock(side_effect=lambda *_: copy.deepcopy(STRUCTURE))
        self.quota = Mock(return_value=True)
        self.service = ServiceExtraction(self.ocr, self.llm, lambda: True, self.quota)
        self.octets = document()

    def test_cache_a_deux_niveaux(self):
        self.service.executer(self.octets, Contexte(tache="a"))
        identique = self.service.executer(self.octets, Contexte(tache="a"))
        self.assertEqual(identique["cache"], {"ocr": True, "llm": True})
        autre = self.service.executer(self.octets, Contexte(tache="b"))
        self.assertEqual(autre["cache"], {"ocr": True, "llm": False})
        self.assertEqual((self.ocr.call_count, self.llm.call_count), (1, 2))

    def test_sans_trace(self):
        self.service.executer(self.octets, Contexte(), utiliser_cache=False)
        self.assertEqual(len(cache._cache), 0)

    def test_quota_atteint_garde_le_texte(self):
        self.quota.return_value = False
        r = self.service.executer(self.octets, Contexte())
        self.assertIsNone(r["structure"])
        self.assertIn("quota", r["avertissements"][0])
        self.llm.assert_not_called()

    def test_erreur_llm_non_mise_en_cache(self):
        self.llm.side_effect = llm.ErreurLLM("Panne.")
        r = self.service.executer(self.octets, Contexte())
        self.assertEqual(r["pages"][0]["lignes"][0]["texte"], "Total")
        self.service.executer(self.octets, Contexte())
        self.assertEqual(self.llm.call_count, 2)


class LlmTest(Base):
    def test_consigne_et_cles(self):
        contenu = copy.deepcopy(STRUCTURE)
        contenu["champs"][0]["lignes"] = [1, 99]
        client = Mock()
        client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(contenu)))]
        )
        contexte = Contexte("comptable", "trouver le total", "json", ("Date", "Total"), "montants sans espace", "fr")
        with patch.object(llm, "_client", return_value=client):
            r = llm.structurer(["Total 24250"], contexte)
        appel = client.chat.completions.create.call_args.kwargs
        message = appel["messages"][1]["content"]
        for attendu in (
            "comptable",
            "trouver le total",
            "Date, Total",
            "sans espace",
            "français",
            "1: Total 24250",
        ):
            self.assertIn(attendu, message)
        self.assertNotIn("comptable", appel["messages"][0]["content"])
        self.assertEqual([c["nom"] for c in r["champs"]], ["Date", "Total"])
        self.assertEqual((r["champs"][0]["valeur"], r["champs"][1]["lignes"]), (None, [1]))
