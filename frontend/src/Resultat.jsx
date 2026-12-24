import { useState } from 'react'

function Page({ page, index, actives }) {
  return (
    <figure className="page">
      <img src={page.apercu} width={page.largeur} height={page.hauteur} alt={`Page ${index + 1} du document`} />
      <svg viewBox="0 0 1 1" preserveAspectRatio="none" aria-hidden="true">
        {page.lignes.flatMap((ligne) =>
          ligne.mots.map(({ boite: [x0, y0, x1, y1] }, i) => (
            <rect
              key={`${ligne.numero}-${i}`}
              x={x0} y={y0} width={x1 - x0} height={y1 - y0}
              className={actives.includes(ligne.numero) ? 'actif' : ''}
            />
          )),
        )}
      </svg>
    </figure>
  )
}

export default function Resultat({ donnees, nom }) {
  const { pages, structure, avertissements } = donnees
  const [onglet, setOnglet] = useState(structure ? 'champs' : 'texte')
  const [actives, setActives] = useState([])
  const [copie, setCopie] = useState('')

  const lignes = pages.flatMap((p) => p.lignes)
  const texte = pages.map((p) => p.lignes.map((l) => l.texte).join('\n')).join('\n\n')
  const nbMots = lignes.reduce((n, l) => n + l.mots.length, 0)
  const json = JSON.stringify(
    structure
      ? {
          type_document: structure.type_document,
          champs: structure.champs.map(({ nom, valeur }) => ({ nom, valeur })),
          tableaux: structure.tableaux.map((t) => ({
            titre: t.titre,
            colonnes: t.colonnes,
            rangees: t.rangees,
          })),
        }
      : { lignes: lignes.map((l) => l.texte) },
    null,
    2,
  )
  const contenu = onglet === 'texte' ? texte : json

  async function copier() {
    try {
      await navigator.clipboard.writeText(contenu)
      setCopie('Copié')
    } catch {
      setCopie('Copie refusée')
    }
    setTimeout(() => setCopie(''), 1800)
  }

  function telecharger() {
    const estTexte = onglet === 'texte'
    const url = URL.createObjectURL(new Blob([contenu], { type: estTexte ? 'text/plain' : 'application/json' }))
    const a = document.createElement('a')
    a.href = url
    a.download = `${nom.replace(/\.[^.]+$/, '')}.${estTexte ? 'txt' : 'json'}`
    a.click()
    URL.revokeObjectURL(url)
  }

  const onglets = structure ? { champs: 'Informations', texte: 'Texte brut', json: 'JSON' } : { texte: 'Texte brut', json: 'JSON' }

  return (
    <section className="resultat">
      <div className="pages">
        {pages.map((p, i) => <Page key={i} page={p} index={i} actives={actives} />)}
      </div>

      <div className="panneau">
        <h2>{structure?.type_document || 'Texte extrait'}</h2>
        <p className="note">{nbMots} mots lus{structure && '. Survole ou touche une information pour la retrouver dans le document.'}</p>
        {avertissements.map((a) => <p className="alerte" key={a}>{a}</p>)}

        <div className="barre">
          <div role="group" aria-label="Affichage">
            {Object.entries(onglets).map(([cle, libelle]) => (
              <button key={cle} aria-pressed={onglet === cle} onClick={() => setOnglet(cle)}>{libelle}</button>
            ))}
          </div>
          <div>
            <button onClick={copier}>{copie || 'Copier'}</button>
            <button onClick={telecharger}>Télécharger</button>
          </div>
        </div>

        {onglet === 'champs' && (
          <>
            <ul className="champs">
              {structure.champs.map((c, i) => (
                <li key={i}>
                  <button
                    onMouseEnter={() => setActives(c.lignes)}
                    onMouseLeave={() => setActives([])}
                    onFocus={() => setActives(c.lignes)}
                    onBlur={() => setActives([])}
                    onClick={() => setActives(c.lignes)}
                  >
                    <span>{c.nom}</span>
                    {c.valeur === null ? <em>Non trouvé</em> : <strong>{c.valeur}</strong>}
                  </button>
                </li>
              ))}
            </ul>
            {structure.tableaux.map((t, i) => (
              <div className="tableau" key={i}>
                <h3>{t.titre}</h3>
                <table>
                  <thead><tr>{t.colonnes.map((c, j) => <th key={j}>{c}</th>)}</tr></thead>
                  <tbody>
                    {t.rangees.map((r, j) => <tr key={j}>{r.map((v, k) => <td key={k}>{v}</td>)}</tr>)}
                  </tbody>
                </table>
              </div>
            ))}
          </>
        )}
        {onglet === 'texte' && (
          <ol className="lignes">
            {lignes.map((l) => (
              <li key={l.numero} onMouseEnter={() => setActives([l.numero])} onMouseLeave={() => setActives([])}>{l.texte}</li>
            ))}
          </ol>
        )}
        {onglet === 'json' && <pre>{json}</pre>}
      </div>
    </section>
  )
}
