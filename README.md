# Surligne : extraction de texte guidée par contexte

Application React + Django. L'utilisateur envoie une image ou un PDF, décrit le document et ce qu'il cherche, et récupère les informations structurées, le texte brut et le JSON.

Basée sur [ocr-doctr-fastapi-test](https://github.com/Tenonk/ocr-doctr-fastapi-test).

## Déployer sur Vercel

Prérequis : Node.js, un compte Vercel et une clé [Groq](https://console.groq.com/keys). Depuis ce dossier :

```bash
npx vercel@latest login
npx vercel@latest link
npx vercel@latest env add GROQ_API_KEY production
npx vercel@latest env add VERCEL_SUPPORT_LARGE_FUNCTIONS production   # valeur : 1
npx vercel@latest --prod
```

Les modèles OCR (164 Mo) sont téléchargés pendant le build.

## Lancer en local

Python 3.12 et [uv](https://docs.astral.sh/uv/) :

```bash
cd backend
cp .env.example .env          # puis renseigner GROQ_API_KEY
uv sync
uv run python telecharger_modeles.py
uv run python manage.py runserver
```

Dans un second terminal :

```bash
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

Tests : `cd backend && uv run python manage.py test`

## Ce qui change par rapport au dépôt d'origine

| Dépôt d'origine | Ici | Raison |
| --- | --- | --- |
| docTR + PyTorch | mêmes modèles (`db_resnet50`, `crnn_vgg16_bn`) en ONNX | PyTorch est trop lourd pour Vercel |
| Prompt réservé aux CNI | contexte libre + schéma JSON strict | documents de toute nature |
| `llama-3.3-70b-versatile` | `openai/gpt-oss-120b` (`GROQ_MODEL` pour changer) | modèle arrêté par Groq le 16/08/2026 |
| Fichiers écrits dans `data/` | tout reste en mémoire | confidentialité |

## API

`POST /api/extraire` (multipart) : `fichier` (JPG, PNG, WebP, PDF ; 4 Mo, 5 pages) et `contexte` (2000 caractères).
`GET /api/sante` : état du service et présence de la clé Groq.

## Limites

- Texte imprimé en alphabet latin. L'écriture manuscrite et les photos très inclinées sont mal lues.
- L'API est publique : toute personne qui a l'adresse consomme ton quota Groq.

## Crédits

Modèles et traitements : [docTR](https://github.com/mindee/doctr) (Mindee) et [OnnxTR](https://github.com/felixdittrich92/OnnxTR) (Felix Dittrich), licence Apache 2.0.
