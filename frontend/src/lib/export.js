// Met le résultat sous une forme copiable ou téléchargeable.
export function versTexte(pages) {
  return pages.map((p) => p.lignes.map((l) => l.texte).join('\n')).join('\n\n')
}

export function versJson({ pages, structure, format }) {
  let sortie
  if (!structure) sortie = { lignes: pages.flatMap((p) => p.lignes.map((l) => l.texte)) }
  else if (format === 'json') sortie = Object.fromEntries(structure.champs.map((c) => [c.nom, c.valeur]))
  else {
    const { type_document, reponse, champs, tableaux } = structure
    sortie = { type_document }
    if (reponse) sortie.reponse = reponse
    if (champs.length) sortie.champs = champs.map(({ nom, valeur }) => ({ nom, valeur }))
    if (tableaux.length) sortie.tableaux = tableaux
  }
  return JSON.stringify(sortie, null, 2)
}

export function telecharger(contenu, nom, extension) {
  const type = extension === 'json' ? 'application/json' : 'text/plain'
  const url = URL.createObjectURL(new Blob([contenu], { type }))
  const a = document.createElement('a')
  a.href = url
  a.download = `${nom.replace(/\.[^.]+$/, '')}.${extension}`
  a.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
