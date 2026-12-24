import { useEffect, useMemo, useRef, useState } from 'react'
import { couleurDe, relier } from '../lib/couleurs.js'
import { telecharger, versJson, versTexte } from '../lib/export.js'

function Page({ page, index, liens, actif }) {
  return (
    <figure className="page">
      <img src={page.apercu} width={page.largeur} height={page.hauteur} alt={`Page ${index + 1} du document`} />
      <svg viewBox="0 0 1 1" preserveAspectRatio="none" aria-hidden="true">
        {page.lignes.flatMap((ligne) =>
          ligne.mots.map(({ boite: [x0, y0, x1, y1] }, i) => {
            const champ = liens[`${ligne.numero}-${i}`]
            if (champ === undefined) return null
            const etat = actif === null ? '' : actif === champ ? 'actif' : 'efface'
            return (
              <rect
                key={`${ligne.numero}-${i}`}
                data-champ={champ}
                x={x0} y={y0} width={x1 - x0} height={y1 - y0}
                className={`${couleurDe(champ)} ${etat}`}
              />
            )
          }),
        )}
      </svg>
    </figure>
  )
}

function Champs({ champs, douteux, actif, onActiver }) {
  return (
    <ul className="fiche">
      {champs.map((c, i) =>
        c.valeur === null ? (
          <li key={i} className="absent"><span>{c.nom}</span><em>Non trouvé dans le document</em></li>
        ) : (
          <li key={i}>
            <button aria-pressed={actif === i} onClick={() => onActiver(actif === i ? null : i)}>
              <span>{c.nom}</span>
              <strong><mark className={couleurDe(i)}>{c.valeur}</mark></strong>
              {douteux.has(i) && <small>Lecture incertaine, à vérifier</small>}
            </button>
          </li>
        ),
      )}
    </ul>
  )
}

function Tableau({ titre, colonnes, rangees }) {
  return (
    <div className="tableau" tabIndex="0" role="region" aria-label={titre || 'Tableau'}>
      <table>
        <caption>{titre}</caption>
        <thead><tr>{colonnes.map((c, i) => <th key={i} scope="col">{c}</th>)}</tr></thead>
        <tbody>{rangees.map((r, i) => <tr key={i}>{r.map((v, j) => <td key={j}>{v}</td>)}</tr>)}</tbody>
      </table>
    </div>
  )
}

const SANS_CHAMPS = []

export default function Resultat({ donnees, nom, onRecommencer }) {
  const { pages, structure, format, avertissements, cache } = donnees
  const champs = structure?.champs ?? SANS_CHAMPS
  const vues = { ...(structure && { reponse: 'Réponse' }), texte: 'Texte lu', json: 'JSON' }
  const [vue, setVue] = useState(!structure ? 'texte' : format === 'json' ? 'json' : 'reponse')
  const [actif, setActif] = useState(null)
  const [message, setMessage] = useState('')
  const cadre = useRef(null)

  const { mots, douteux } = useMemo(() => relier(champs, pages), [champs, pages])
  const texte = useMemo(() => versTexte(pages), [pages])
  const json = useMemo(() => versJson(donnees), [donnees])
  const [contenu, extension] =
    vue === 'texte' ? [texte, 'txt'] : vue === 'reponse' && format === 'texte' ? [structure.reponse, 'txt'] : [json, 'json']
  const vide = structure && !structure.reponse && !champs.length && !structure.tableaux.length

  // Amène le passage choisi au milieu du document, sans déplacer la page.
  useEffect(() => {
    const cible = actif !== null && cadre.current?.querySelector(`[data-champ="${actif}"]`)
    if (!cible) return
    const boite = cadre.current.getBoundingClientRect()
    cadre.current.scrollTop += cible.getBoundingClientRect().top - boite.top - boite.height / 2
  }, [actif])

  useEffect(() => {
    if (!message) return
    const minuterie = setTimeout(() => setMessage(''), 2500)
    return () => clearTimeout(minuterie)
  }, [message])

  async function copier() {
    try {
      await navigator.clipboard.writeText(contenu)
      setMessage('Copié dans le presse-papiers')
    } catch {
      setMessage('Copie refusée par le navigateur')
    }
  }

  return (
    <section className="resultat" aria-labelledby="resultat-titre">
      <div className="resultat-tete">
        <div>
          <h2 id="resultat-titre">{structure?.type_document || 'Texte lu'}</h2>
          {cache.llm && <p className="aide">Même document et même demande : résultat repris du cache.</p>}
        </div>
        <button className="bouton second" onClick={onRecommencer}>Nouveau document</button>
      </div>
      {avertissements.map((a) => <p className="alerte" key={a}>{a}</p>)}

      <div className="resultat-corps">
        <div className="pages" ref={cadre} tabIndex="0" role="region" aria-label="Document surligné">
          {pages.map((p, i) => <Page key={i} page={p} index={i} liens={mots} actif={actif} />)}
        </div>

        <div className="panneau">
          <div className="barre">
            <div className="vues" role="group" aria-label="Affichage du résultat">
              {Object.entries(vues).map(([cle, libelle]) => (
                <button key={cle} aria-pressed={vue === cle} onClick={() => setVue(cle)}>{libelle}</button>
              ))}
            </div>
            <div className="actions">
              <button className="discret" onClick={copier}>Copier</button>
              <button className="discret" onClick={() => telecharger(contenu, nom, extension)}>Télécharger</button>
            </div>
          </div>
          <p className="message" role="status">{message}</p>

          {vue === 'reponse' && (
            <>
              {structure.reponse && <p className="redige">{structure.reponse}</p>}
              {champs.length > 0 && (
                <>
                  <p className="aide">Touche une information pour la situer dans le document.</p>
                  <Champs champs={champs} douteux={douteux} actif={actif} onActiver={setActif} />
                </>
              )}
              {structure.tableaux.map((t, i) => <Tableau key={i} {...t} />)}
              {vide && <p>Rien ne correspond à ta tâche dans ce document. Précise-la, ou consulte le texte lu.</p>}
            </>
          )}
          {vue === 'texte' && <pre>{texte || 'Aucun texte.'}</pre>}
          {vue === 'json' && <pre>{json}</pre>}
        </div>
      </div>
    </section>
  )
}
