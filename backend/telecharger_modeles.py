"""Télécharge les deux modèles docTR (format ONNX) dans backend/modeles/."""

import hashlib
import os
import sys
import tempfile
import urllib.request
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent / "modeles"
BASE = "https://github.com/felixdittrich92/OnnxTR/releases/download/"
MODELES = {
    "db_resnet50.onnx": (
        BASE + "v0.0.1/db_resnet50-69ba0015.onnx",
        "69ba00155c16b198d062f5a7b9cdb446c82aed81812d7ff5a74e01ab41421d55",
    ),
    "crnn_vgg16_bn.onnx": (
        BASE + "v0.7.1/crnn_vgg16_bn-743599aa.onnx",
        "743599aa33cb4d254e14f3fe013f1c2a49eaff1329a7ec451844a0caa4f84bc5",
    ),
}


def empreinte(chemin):
    with open(chemin, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    DOSSIER.mkdir(exist_ok=True)
    for nom, (url, sha) in MODELES.items():
        cible = DOSSIER / nom
        if cible.exists() and empreinte(cible) == sha:
            print(f"{nom} : déjà présent")
            continue
        print(f"{nom} : téléchargement…", flush=True)
        fd, temporaire = tempfile.mkstemp(dir=DOSSIER)
        os.close(fd)
        try:
            urllib.request.urlretrieve(url, temporaire)
            if empreinte(temporaire) != sha:
                sys.exit(f"{nom} : fichier corrompu, relance le script.")
            os.chmod(temporaire, 0o644)
            os.replace(temporaire, cible)
        finally:
            if os.path.exists(temporaire):
                os.unlink(temporaire)
        print(f"{nom} : ok")


if __name__ == "__main__":
    main()
