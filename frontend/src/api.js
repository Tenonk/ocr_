const TAILLE_MAX = 4 * 1024 * 1024
const COTE_MAX = 2400

// Réduit les photos avant l'envoi : Vercel limite la taille des requêtes.
async function preparer(fichier) {
  const estPdf = fichier.type === 'application/pdf' || /\.pdf$/i.test(fichier.name)
  if (estPdf) {
    if (fichier.size > TAILLE_MAX) throw new Error('Ce PDF dépasse 4 Mo. Compresse-le ou envoie moins de pages.')
    return fichier
  }
  let image
  try {
    image = await createImageBitmap(fichier, { imageOrientation: 'from-image' })
  } catch {
    throw new Error('Format non supporté : envoie un JPG, PNG, WebP ou PDF.')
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

export async function extraire(fichier, contexte, signal) {
  const donnees = new FormData()
  donnees.append('fichier', await preparer(fichier))
  donnees.append('contexte', contexte)
  let reponse
  try {
    reponse = await fetch('/api/extraire', { method: 'POST', body: donnees, signal })
  } catch (e) {
    if (e.name === 'AbortError') throw e
    throw new Error('Serveur injoignable. Vérifie ta connexion et réessaie.')
  }
  const corps = await reponse.json().catch(() => null)
  if (!reponse.ok || !corps) {
    throw new Error(corps?.erreur || `Le serveur a répondu avec une erreur (${reponse.status}). Réessaie.`)
  }
  return corps
}
