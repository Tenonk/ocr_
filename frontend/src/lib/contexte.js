// Doit rester aligné avec backend/extraction/contexte.py
export const CONTEXTE_VIDE = { role: '', tache: '', format: 'champs', cles: '', contraintes: '', langue: 'document' }

export const FORMATS = [
  ['champs', 'Fiche', 'Une liste d’informations nommées'],
  ['tableau', 'Tableau', 'Des lignes et des colonnes'],
  ['texte', 'Texte', 'Une réponse rédigée'],
  ['json', 'JSON', 'Tes clés exactes, pour un programme'],
]

export const LANGUES = [
  ['document', 'Celle du document'],
  ['fr', 'Français'],
  ['en', 'Anglais'],
]

export const MODELES = {
  Reçu: {
    role: 'Tu tiens les comptes de la maison.',
    tache: 'Relève le commerce, la date, le total payé et la liste des achats avec leur prix.',
    format: 'champs',
    contraintes: 'Garde les montants avec leur devise.',
  },
  Facture: {
    role: 'Tu es comptable dans une petite entreprise.',
    tache: 'Relève le fournisseur, le client, le numéro, la date, chaque article avec son prix et le total à payer.',
    format: 'champs',
    contraintes: 'Garde les montants avec leur devise. Dates au format JJ/MM/AAAA.',
  },
  'Pièce d’identité': {
    role: 'Tu es agent d’inscription.',
    tache: 'Relève les informations nécessaires pour remplir un formulaire d’inscription.',
    format: 'json',
    cles: 'nom, prenoms, date_naissance, lieu_naissance, numero_document, date_expiration',
    contraintes: 'Dates au format AAAA-MM-JJ. Recopie le numéro du document sans rien corriger.',
  },
  'Relevé de notes': {
    role: 'Tu es responsable de scolarité.',
    tache: 'Liste chaque matière avec son coefficient et sa note.',
    format: 'tableau',
    contraintes: 'Notes sur 20, avec une virgule. Une rangée par matière.',
  },
  CV: {
    role: 'Tu es chargé de recrutement.',
    tache: 'Présente le parcours, les compétences principales et les expériences de la personne.',
    format: 'texte',
    contraintes: 'Trois paragraphes courts, sans jugement sur la personne.',
  },
}

export const depuisModele = (nom) => ({ ...CONTEXTE_VIDE, ...MODELES[nom] })

export const EXEMPLE = { url: '/exemple-recu.png', nom: 'exemple-recu.png', modele: 'Reçu' }

// Vérifie le formulaire avant l'envoi : { champ: message }
export function verifier({ fichier, contexte }) {
  const erreurs = {}
  if (!fichier) erreurs.fichier = 'Ajoute un document pour continuer.'
  if (!contexte.tache.trim() && !contexte.cles.trim()) {
    erreurs.tache = 'Dis ce que tu cherches, par exemple « le total et la date ».'
  }
  if (contexte.format === 'json' && !contexte.cles.trim()) {
    erreurs.cles = 'Indique au moins une clé, par exemple « total ».'
  }
  return erreurs
}
