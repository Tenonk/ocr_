"""OCR docTR sans PyTorch.

Mêmes modèles que le dépôt ocr-doctr-fastapi-test (détection db_resnet50,
reconnaissance crnn_vgg16_bn), exécutés avec onnxruntime pour tenir dans une
fonction Vercel. Pré/post-traitements adaptés de docTR et OnnxTR (Mindee,
Felix Dittrich, licence Apache 2.0).
"""

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageFilter

DOSSIER = Path(__file__).resolve().parent.parent / "modeles"
VOCAB = (
    "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~°£€¥¢฿"
    "àâéèêëîïôùûüçÀÂÉÈÊËÎÏÔÙÛÜÇ"
)
DET_TAILLE = 1024
DET_MOYENNE, DET_ECART = (0.798, 0.785, 0.772), (0.264, 0.2749, 0.287)
RECO_H, RECO_L = 32, 128
RECO_MOYENNE, RECO_ECART = (0.694, 0.695, 0.693), (0.299, 0.296, 0.301)
SEUIL_PIXEL, SEUIL_BOITE, DILATATION = 0.3, 0.1, 1.5
LOT = 64


@lru_cache(maxsize=1)
def charger_modeles():
    """Charge les modèles une seule fois par instance."""
    options = ort.SessionOptions()
    options.enable_cpu_mem_arena = False  # garde la mémoire basse
    return tuple(
        ort.InferenceSession(str(DOSSIER / nom), options, providers=["CPUExecutionProvider"])
        for nom in ("db_resnet50.onnx", "crnn_vgg16_bn.onnx")
    )


def _normaliser(images, moyenne, ecart):
    x = np.stack(images).astype(np.float32) / 255
    x = (x - np.float32(moyenne)) / np.float32(ecart)
    return x.transpose(0, 3, 1, 2)


def _composantes(masque):
    """Boîtes englobantes des composantes 8-connexes, par segments de ligne."""
    parent, boites = [], []

    def racine(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    bords = np.diff(np.pad(masque.astype(np.int8), ((0, 0), (1, 1))), axis=1)
    precedents = []
    for y in range(masque.shape[0]):
        debuts = np.flatnonzero(bords[y] == 1).tolist()
        fins = np.flatnonzero(bords[y] == -1).tolist()
        courants, j = [], 0
        for a, b in zip(debuts, fins, strict=False):
            i = len(parent)
            parent.append(i)
            boites.append([a, y, b, y + 1])
            while j < len(precedents) and precedents[j][1] < a:
                j += 1
            k = j
            while k < len(precedents) and precedents[k][0] <= b:
                r, s = racine(precedents[k][2]), racine(i)
                if r != s:
                    parent[s] = r
                    p, q = boites[r], boites[s]
                    boites[r] = [min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])]
                k += 1
            courants.append((a, b, i))
        precedents = courants
    return [boites[i] for i in range(len(parent)) if parent[i] == i]


def _detecter(image):
    """Renvoie les boîtes des mots, en pixels de l'image d'origine."""
    largeur, hauteur = image.size
    echelle = DET_TAILLE / max(largeur, hauteur)
    nl, nh = max(1, round(largeur * echelle)), max(1, round(hauteur * echelle))
    dx, dy = (DET_TAILLE - nl) // 2, (DET_TAILLE - nh) // 2
    toile = Image.new("RGB", (DET_TAILLE, DET_TAILLE))
    toile.paste(image.resize((nl, nh), Image.Resampling.BILINEAR), (dx, dy))

    det, _ = charger_modeles()
    logits = det.run(None, {"input": _normaliser([np.asarray(toile)], DET_MOYENNE, DET_ECART)})[0][0, 0]
    proba = 1 / (1 + np.exp(-np.clip(logits, -50, 50)))
    # Ouverture morphologique 3x3 : retire les pixels isolés.
    masque = Image.fromarray(((proba >= SEUIL_PIXEL) * 255).astype(np.uint8))
    masque = np.asarray(masque.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))) > 0

    boites = []
    for x0, y0, x1, y1 in _composantes(masque):
        bl, bh = x1 - x0, y1 - y0
        if bl < 3 or bh < 3 or proba[y0:y1, x0:x1].mean() < SEUIL_BOITE:
            continue
        d = bl * bh * DILATATION / (2 * (bl + bh))
        boite = (
            max(0, math.floor((x0 - d - dx) / echelle)),
            max(0, math.floor((y0 - d - dy) / echelle)),
            min(largeur, math.ceil((x1 + d - dx) / echelle)),
            min(hauteur, math.ceil((y1 + d - dy) / echelle)),
        )
        if boite[2] - boite[0] > 1 and boite[3] - boite[1] > 1:
            boites.append(boite)
    return boites


def _lire(vignettes):
    """Reconnaissance CRNN + décodage CTC : liste de (texte, confiance)."""
    _, reco = charger_modeles()
    resultats, vide = [], len(VOCAB)
    for i in range(0, len(vignettes), LOT):
        lot = []
        for v in vignettes[i : i + LOT]:
            e = min(RECO_H / v.height, RECO_L / v.width)
            v = v.resize((max(1, round(v.width * e)), max(1, round(v.height * e))), Image.Resampling.BILINEAR)
            toile = Image.new("RGB", (RECO_L, RECO_H))
            toile.paste(v, (0, 0))
            lot.append(np.asarray(toile))
        logits = reco.run(None, {"input": _normaliser(lot, RECO_MOYENNE, RECO_ECART)})[0]
        exp = np.exp(logits - logits.max(axis=-1, keepdims=True))
        probas = exp.max(axis=-1) / exp.sum(axis=-1)
        for chemin, p in zip(logits.argmax(axis=-1), probas, strict=False):
            debuts = np.flatnonzero(np.r_[True, chemin[1:] != chemin[:-1]])
            lettres, scores = chemin[debuts], np.maximum.reduceat(p, debuts)
            garde = lettres != vide
            texte = "".join(VOCAB[c] for c in lettres[garde])
            resultats.append((texte, float(scores[garde].min()) if texte else 0.0))
    return resultats


def _fusionner(a, b, attendu):
    """Assemble deux lectures qui se chevauchent d'environ `attendu` lettres."""
    tailles = sorted(range(1, min(len(a), len(b)) + 1), key=lambda n: abs(n - attendu))
    for tolerance in (0, 1):  # exact d'abord, puis une lettre d'écart
        for n in tailles:
            ecarts = sum(x != y for x, y in zip(a[-n:], b[:n], strict=False))
            if ecarts <= tolerance and n > 2 * tolerance:
                moitie = n // 2  # au bord d'une découpe, la lecture est moins sûre
                return a[: len(a) - moitie] + b[n - moitie :]
    return a + b


def _reconnaitre(image, boites):
    """Lit chaque boîte ; les mots très larges sont lus en tranches."""
    vignettes, plan = [], []
    for boite in boites:
        v = image.crop(boite)
        debut = len(vignettes)
        if v.width / v.height > 8:
            tranche = v.height * 6
            x = 0
            while x + tranche < v.width:
                vignettes.append(v.crop((x, 0, x + tranche, v.height)))
                x += tranche // 2
            vignettes.append(v.crop((v.width - tranche, 0, v.width, v.height)))
            chevauchement = (x - tranche // 2 + tranche - (v.width - tranche)) / tranche
        else:
            vignettes.append(v)
            chevauchement = 0
        plan.append((debut, len(vignettes), chevauchement))

    lus, mots = _lire(vignettes), []
    for debut, fin, dernier in plan:
        texte, confiance = lus[debut]
        for i in range(debut + 1, fin):
            suite, c = lus[i]
            part = dernier if i == fin - 1 else 0.5
            texte = _fusionner(texte, suite, round(len(suite) * part))
            confiance = min(confiance, c)
        mots.append((texte, confiance))
    return mots


def _en_lignes(mots):
    """Regroupe les mots en lignes visuelles, de haut en bas."""
    if not mots:
        return []
    mediane = float(np.median([m["boite"][3] - m["boite"][1] for m in mots]))

    def centre(m):
        return (m["boite"][1] + m["boite"][3]) / 2

    lignes = []
    for mot in sorted(mots, key=centre):
        meilleure, ecart_min = None, mediane / 2
        for ligne in lignes[-6:]:
            voisin = min(ligne, key=lambda m: abs(m["boite"][0] - mot["boite"][0]))
            ecart = abs(centre(voisin) - centre(mot))
            if ecart < ecart_min:
                meilleure, ecart_min = ligne, ecart
        if meilleure is None:
            lignes.append([mot])
        else:
            meilleure.append(mot)
    for ligne in lignes:
        ligne.sort(key=lambda m: m["boite"][0])
    return lignes


def extraire_page(image):
    """OCR d'une image RGB : lignes de mots, boîtes relatives (0 à 1)."""
    boites = _detecter(image)
    lus = _reconnaitre(image, boites) if boites else []
    mots = [{"texte": t, "confiance": round(c, 3), "boite": b} for b, (t, c) in zip(boites, lus, strict=False) if t]
    lignes = _en_lignes(mots)
    largeur, hauteur = image.size
    for mot in mots:
        x0, y0, x1, y1 = mot["boite"]
        mot["boite"] = [round(x0 / largeur, 5), round(y0 / hauteur, 5), round(x1 / largeur, 5), round(y1 / hauteur, 5)]
    return lignes
