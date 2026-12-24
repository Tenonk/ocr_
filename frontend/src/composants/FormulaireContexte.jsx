import { depuisModele, FORMATS, LANGUES, MODELES } from '../lib/contexte.js'
import Champ from './Champ.jsx'

export default function FormulaireContexte({ contexte, erreurs, onChange }) {
  const lier = (nom) => ({
    id: nom,
    value: contexte[nom],
    erreur: erreurs[nom],
    onChange: (e) => onChange({ ...contexte, [nom]: e.target.value }),
  })
  const json = contexte.format === 'json'
  const cles = (
    <Champ
      {...lier('cles')}
      titre="Clés attendues"
      facultatif={!json}
      aide="Sépare-les par des virgules."
      placeholder="numero, date, total"
      autoCapitalize="none"
    />
  )

  return (
    <>
      <div className="modeles" role="group" aria-labelledby="modeles-titre">
        <p id="modeles-titre">Partir d’un modèle</p>
        <div>
          {Object.keys(MODELES).map((nom) => (
            <button
              type="button"
              key={nom}
              className="puce"
              aria-pressed={contexte.role === MODELES[nom].role && contexte.tache === MODELES[nom].tache}
              onClick={() => onChange(depuisModele(nom))}
            >
              {nom}
            </button>
          ))}
        </div>
      </div>

      <Champ {...lier('role')} titre="Rôle" facultatif aide="Qui doit lire le document ?" maxLength="200" placeholder="Tu es comptable dans une petite entreprise." />
      <Champ {...lier('tache')} comme="textarea" titre="Tâche" aide="Quelles informations veux-tu ?" rows="3" maxLength="1500" placeholder="Relève la date, le fournisseur et le total à payer." />

      <fieldset>
        <legend>Format de retour</legend>
        <div className="formats">
          {FORMATS.map(([cle, nom, aide]) => (
            <label key={cle}>
              <input type="radio" name="format" checked={contexte.format === cle} onChange={() => onChange({ ...contexte, format: cle })} />
              <span><strong>{nom}</strong><small>{aide}</small></span>
            </label>
          ))}
        </div>
      </fieldset>
      {json && cles}

      <details className="affiner">
        <summary>Affiner la demande</summary>
        <div>
          <Champ {...lier('contraintes')} comme="textarea" titre="Contraintes" facultatif aide="Les règles à suivre dans la réponse." rows="2" maxLength="800" placeholder="Dates au format JJ/MM/AAAA. Garde la devise." />
          {contexte.format === 'champs' && cles}
          <div className="champ court">
            <label htmlFor="langue">Langue de la réponse</label>
            <select id="langue" value={contexte.langue} onChange={(e) => onChange({ ...contexte, langue: e.target.value })}>
              {LANGUES.map(([cle, nom]) => <option key={cle} value={cle}>{nom}</option>)}
            </select>
          </div>
        </div>
      </details>
    </>
  )
}
