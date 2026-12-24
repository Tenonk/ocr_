import { SITE } from '../site.js'
import { useTitre } from '../lib/useTitre.js'

export default function APropos() {
  useTitre('À propos')
  return (
    <div className="large lecture">
      <h1>Né d’un formulaire trop long</h1>
      <p className="chapo">
        Nom, prénoms, date de naissance, numéro de pièce : les formulaires d’inscription redemandent
        ce qui est déjà écrit sur nos documents.
      </p>
      <section className="partie">
        <h2>Le projet</h2>
        <p>
          J’ai d’abord construit un outil qui lisait les cartes d’identité ivoiriennes, pour aller plus vite
          et éviter les fautes de saisie. Puis l’idée s’est élargie : si l’on peut dire à l’outil ce qu’on
          cherche, il peut lire une facture, un relevé de notes ou un CV de la même façon.
        </p>
      </section>
      <section className="partie">
        <h2>Qui je suis</h2>
        <p>
          Je m’appelle {SITE.auteur}. Je suis en troisième année de Licence TWIN à l’ESATIC, à Abidjan,
          une filière à la croisée du design et du développement. Je suis aussi membre de la cellule
          d’innovation et passionné par le Machine Learning.
        </p>
        <p><a href={SITE.github}>Voir mes projets sur GitHub</a></p>
      </section>
      <section className="partie">
        <h2>Comment ça marche</h2>
        <ol className="etapes">
          <li><strong>Repérer.</strong> Un premier modèle docTR localise chaque mot sur la page.</li>
          <li><strong>Lire.</strong> Un second modèle transforme chaque image de mot en texte.</li>
          <li><strong>Comprendre.</strong> Un modèle de langage hébergé par Groq applique ton contexte au texte lu.</li>
          <li><strong>Montrer.</strong> Chaque information garde un lien vers les lignes d’où elle vient.</li>
        </ol>
        <p>L’interface est en React et le serveur en Django.</p>
      </section>
    </div>
  )
}
