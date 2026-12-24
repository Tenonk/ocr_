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

// Positions des mots de la ligne qui portent la valeur. La plus longue suite
// commune est préférée : dans « 1 Alloco 1 000 », « 1 000 » ne marque pas la quantité.
function reperer(valeur, mots) {
  const morceaux = mots.flatMap((mot, i) => decouper(mot.texte).map((texte) => ({ texte, i })))
  let suite = []
  morceaux.forEach((_, debut) => {
    valeur.forEach((_, depart) => {
      let n = 0
      while (depart + n < valeur.length && morceaux[debut + n]?.texte === valeur[depart + n]) n++
      if (n > suite.length) suite = morceaux.slice(debut, debut + n)
    })
  })
  const trouves = suite.length > 1 ? suite : morceaux.filter((m) => valeur.includes(m.texte))
  return [...new Set(trouves.map((m) => m.i))]
}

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
    const valeur = decouper(champ.valeur)
    for (const numero of champ.lignes) {
      const ligne = lignes.get(numero)
      if (!ligne) continue
      const positions = ligne.mots.map((_, i) => i)
      const exacts = reperer(valeur, ligne.mots)
      for (const i of exacts.length ? exacts : positions) mots[`${numero}-${i}`] ??= index
      if (exacts.some((i) => ligne.mots[i].confiance < SEUIL_CONFIANCE)) douteux.add(index)
    }
  })
  return { mots, douteux }
}
