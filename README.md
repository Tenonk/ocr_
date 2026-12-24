# Doc Tr+

Envoie une photo ou un PDF, décris le contexte (rôle, tâche, format, contraintes) et récupère exactement les informations demandées, avec leur emplacement dans le document.

React (Vite) · Django · docTR en ONNX · Groq · Redis (facultatif) · Vercel

## Organisation

```
frontend/src
  pages/         Accueil, Extraire, Guide, À propos, Confidentialité, 404
  composants/    éléments d'interface
  lib/           appels API, hooks, modèles de contexte, export
  site.js        nom du site, auteur, liens

backend
  extraction/
    views.py         HTTP uniquement
    contexte.py      validation du contexte
    middleware.py    origine, erreurs, en-têtes
    services/
      extraction.py  enchaînement OCR -> cache -> LLM (dépendances injectées)
      cache.py       cache chiffré à deux niveaux
      limiteur.py    limites par IP et quota global
      documents.py   ouverture sûre des fichiers
  pipeline/          OCR et LLM, indépendants de Django
  tests/
```

## Déployer

```bash
npx vercel@latest login
npx vercel@latest link
npx vercel@latest env add GROQ_API_KEY production
npx vercel@latest env add VERCEL_SUPPORT_LARGE_FUNCTIONS production   # valeur : 1
npx vercel@latest --prod
```

### Redis (recommandé)

Sans Redis, le cache et les compteurs vivent dans la mémoire de chaque instance Vercel : ils se perdent au redémarrage et ne sont pas partagés. Avec Redis (par exemple Upstash, depuis l'onglet Storage de Vercel) :

```bash
npx vercel@latest env add REDIS_URL production           # si l'intégration ne l'a pas créée
npx vercel@latest env add DJANGO_SECRET_KEY production   # 32 caractères minimum
```

Générer la clé : `python -c "import secrets; print(secrets.token_urlsafe(48))"`. L'adresse Redis doit commencer par `redis://` ou `rediss://`.

## Lancer en local

```bash
cd backend
cp .env.example .env        # renseigner GROQ_API_KEY
uv sync
uv run python telecharger_modeles.py
uv run python manage.py runserver
```

```bash
cd frontend
npm install
npm run dev                 # http://localhost:5173
```

Vérifications : `uv run python manage.py test` et `uvx ruff check .`

## API

`POST /api/extraire` (multipart)

| Champ | Valeur |
| --- | --- |
| `fichier` | JPG, PNG, WebP ou PDF ; 4 Mo, 5 pages |
| `role`, `tache`, `contraintes` | texte libre (200, 1500 et 800 caractères) |
| `format` | `champs`, `tableau`, `texte` ou `json` |
| `cles` | clés séparées par des virgules, obligatoires avec `json` |
| `langue` | `document`, `fr` ou `en` |
| `sans_trace` | `1` pour ne rien mettre en cache |

`GET /api/sante` : état du service.

## Sécurité

- Fichiers identifiés par leur contenu ; taille, pixels et pages limités ; rien n'est écrit sur le disque.
- Cache chiffré avec une clé dérivée du secret serveur et du fichier ; durée d'une heure (`CACHE_DUREE`).
- 6 demandes par minute et 60 par jour par IP, 800 analyses par jour pour tout le site (`LIMITE_*`). Seule une empreinte de l'IP est conservée.
- Appels depuis d'autres sites refusés, CSP stricte, HSTS, aucune iframe. Pas de cookie, donc pas de CSRF.
- Erreurs internes journalisées sans le contenu des documents et jamais renvoyées au client.
- Le contenu du document est traité comme une donnée par le LLM et sa sortie suit un schéma strict. Cela réduit le risque d'instructions cachées dans un document sans l'éliminer : relire les informations importantes.

## Crédits

[docTR](https://github.com/mindee/doctr) (Mindee) et [OnnxTR](https://github.com/felixdittrich92/OnnxTR) (Felix Dittrich), licence Apache 2.0.
