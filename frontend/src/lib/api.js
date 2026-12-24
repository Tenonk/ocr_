const TAILLE_MAX = 4 * 1024 * 1024
const COTE_MAX = 2400

export class ErreurApi extends Error {
  constructor(message, attente = 0) {
    super(message)
    this.attente = attente
  }
}

// Réduit les photos avant l'envoi : Vercel limite la taille des requêtes.
async function preparer(fichier) {
  if (fichier.type === 'application/pdf' || /\.pdf$/i.test(fichier.name)) {
    if (fichier.size > TAILLE_MAX) throw new ErreurApi('Ce PDF dépasse 4 Mo. Compresse-le ou envoie moins de pages.')
    return fichier
  }
  let image
  try {
    image = await createImageBitmap(fichier, { imageOrientation: 'from-image' })
  } catch {
    throw new ErreurApi('Format non supporté : envoie un JPG, PNG, WebP ou PDF.')
  }
  const echelle = Math.min(1, COTE_MAX / Math.max(image.width, image.height))
  if (echelle === 1 && fichier.size <= TAILLE_MAX) return fichier
  const toile = document.createElement('canvas')
  toile.width = Math.round(image.width * echelle)
  toile.height = Math.round(image.height * echelle)
  const ctx = toile.getContext('2d')
  ctx.fillStyle = '#fff'
  ctx.fillRect(0, 0, toile.width, toile.height)
  ctx.drawImage(image, 0, 0, toile.width, toile.height)
  const blob = await new Promise((ok) => toile.toBlob(ok, 'image/jpeg', 0.9))
  return new File([blob], 'document.jpg', { type: 'image/jpeg' })
}

export async function extraire({ fichier, contexte, sansTrace, signal }) {
  const donnees = new FormData()
  donnees.append('fichier', await preparer(fichier))
  Object.entries(contexte).forEach(([cle, valeur]) => donnees.append(cle, valeur))
  if (sansTrace) donnees.append('sans_trace', '1')

  let reponse
  try {
    reponse = await fetch('/api/extraire', { method: 'POST', body: donnees, signal })
  } catch (e) {
    if (e.name === 'AbortError') throw e
    throw new ErreurApi('Serveur injoignable. Vérifie ta connexion et réessaie.')
  }
  const corps = await reponse.json().catch(() => null)
  if (!reponse.ok || !corps) {
    throw new ErreurApi(
      corps?.erreur || `Le serveur a répondu avec une erreur (${reponse.status}). Réessaie.`,
      reponse.status === 429 ? Number(reponse.headers.get('Retry-After')) || 0 : 0,
    )
  }
  return corps
}
