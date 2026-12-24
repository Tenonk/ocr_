import { Link } from 'react-router'
import { couleurDe } from '../lib/couleurs.js'
import { FORMATS } from '../lib/contexte.js'
import { useTitre } from '../lib/useTitre.js'

const PARTIES = [
  ['Rôle', 'Qui doit lire le document ? Le rôle oriente le vocabulaire et ce qui compte.', 'Lis ça.', 'Tu es comptable dans une petite entreprise.'],
  ['Tâche', 'Que faut-il chercher ? Nomme chaque information attendue. C’est la partie la plus importante.', 'Donne-moi les infos.', 'Relève le numéro, la date, le fournisseur et le total à payer.'],
  ['Contraintes', 'Quelles règles suivre ? Format des dates, devise, éléments à ignorer.', 'Fais bien attention.', 'Dates au format JJ/MM/AAAA. Ignore les conditions de vente.'],
]

export default function Guide() {
  useTitre('Guide')
  return (
    <div className="large lecture">
      <h1>Écrire une bonne demande</h1>
      <p className="chapo">Le lecteur de texte voit les mots. Ta demande lui dit lesquels comptent pour toi.</p>

      {PARTIES.map(([nom, texte, vague, precis], i) => (
        <section key={nom} className="partie">
          <h2>{nom}</h2>
          <p>{texte}</p>
          <dl className="comparer">
            <div><dt>Trop vague</dt><dd>{vague}</dd></div>
            <div><dt>Précis</dt><dd><mark className={couleurDe(i)}>{precis}</mark></dd></div>
          </dl>
        </section>
      ))}

      <section className="partie">
        <h2>Format de retour</h2>
        <p>Choisis la forme selon ce que tu feras du résultat.</p>
        <dl className="liste-formats">
          {FORMATS.map(([cle, nom, texte]) => <div key={cle}><dt>{nom}</dt><dd>{texte}</dd></div>)}
        </dl>
        <p>
          En JSON, tu donnes les clés, par exemple <code>nom, date_naissance</code>. Elles reviennent toutes,
          dans le même ordre, avec <code>null</code> si l’information est absente.
        </p>
      </section>

      <section className="partie">
        <h2>Pour une lecture nette</h2>
        <ul>
          <li>Pose le document à plat et cadre-le entièrement.</li>
          <li>Évite les reflets, les ombres et les photos penchées.</li>
          <li>Préfère le texte imprimé : l’écriture à la main est mal lue.</li>
          <li>Relis toujours les numéros, les montants et les dates avant de t’en servir.</li>
        </ul>
      </section>
      <Link className="bouton" to="/extraire">Écrire ma demande</Link>
    </div>
  )
}
