import { Link } from 'react-router'
import Demo from '../composants/Demo.jsx'
import { couleurDe } from '../lib/couleurs.js'
import { useTitre } from '../lib/useTitre.js'

const DOSSIERS = [
  ['Reçu', 'Retrouve le total et la liste des achats.'],
  ['Pièce d’identité', 'Remplis un formulaire sans tout retaper.'],
  ['Relevé de notes', 'Passe d’une photo à un tableau propre.'],
  ['CV', 'Obtiens une présentation courte du parcours.'],
]
const CONSIGNE = [
  ['Rôle', 'Tu es comptable.'],
  ['Tâche', 'Relève les articles et le total de cette facture'],
  ['Format', 'dans un tableau,'],
  ['Contraintes', 'avec les montants en FCFA.'],
]

export default function Accueil() {
  useTitre()
  return (
    <>
      <section className="hero">
        <div className="large">
          <div>
            <h1>Tes documents te répondent.</h1>
            <p className="chapo">Envoie une photo ou un PDF, dis ce que tu cherches. Doc Tr+ trouve l’information et la surligne.</p>
            <div className="boutons">
              <Link className="bouton" to="/extraire">Extraire un document</Link>
              <Link className="bouton second" to="/extraire" state={{ exemple: true }}>Essayer avec un exemple</Link>
            </div>
          </div>
          <Demo />
        </div>
      </section>

      <section className="large bloc">
        <h2>Quel document as-tu ?</h2>
        <p className="chapo">Choisis un dossier : la demande est déjà écrite, tu n’as plus qu’à l’ajuster.</p>
        <ul className="dossiers">
          {DOSSIERS.map(([nom, texte], i) => (
            <li key={nom}>
              <Link className={couleurDe(i)} to="/extraire" state={{ modele: nom }}><strong>{nom}</strong><span>{texte}</span></Link>
            </li>
          ))}
        </ul>
      </section>

      <section className="consigne">
        <div className="large">
          <h2>Une demande claire en quatre morceaux</h2>
          <dl>
            {CONSIGNE.map(([nom, texte], i) => (
              <div key={nom}><dt>{nom}</dt><dd><mark className={couleurDe(i)}>{texte}</mark></dd></div>
            ))}
          </dl>
          <Link to="/guide">Apprendre à écrire une bonne demande</Link>
        </div>
      </section>
    </>
  )
}
