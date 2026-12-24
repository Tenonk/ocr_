// Associe chaque information à une couleur de surligneur et aux mots du document.
const NB_COULEURS = 5
const SEUIL_CONFIANCE = 0.6

const decouper = (texte) =>
  texte
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .toLowerCase()
    .split(/[^\p{L}\p{N}]+/u)
    .filter(Boolean)

export const couleurDe = (index) => `fluo-${index % NB_COULEURS}`

/**
 * Renvoie `mots` : { "ligne-position": index du champ } et `douteux` : les champs
 * dont au moins un mot a été lu avec peu de certitude.
 * Dans une ligne citée, seuls les mots de la valeur sont retenus ; si aucun ne
 * correspond (valeur reformulée), toute la ligne l'est.
 */
export function relier(champs, pages) {
  const lignes = new Map(pages.flatMap((p) => p.lignes.map((l) => [l.numero, l])))
  const mots = {}
  const douteux = new Set()
  champs.forEach((champ, index) => {
    if (champ.valeur === null) return
    const valeur = new Set(decouper(champ.valeur))
    for (const numero of champ.lignes) {
      const ligne = lignes.get(numero)
      if (!ligne) continue
      const positions = ligne.mots.map((_, i) => i)
      const exacts = positions.filter((i) => {
        const morceaux = decouper(ligne.mots[i].texte)
        return morceaux.length > 0 && morceaux.some((m) => valeur.has(m))
      })
      for (const i of exacts.length ? exacts : positions) mots[`${numero}-${i}`] ??= index
      if (exacts.some((i) => ligne.mots[i].confiance < SEUIL_CONFIANCE)) douteux.add(index)
    }
  })
  return { mots, douteux }
}
