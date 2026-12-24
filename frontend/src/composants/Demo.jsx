import { useState } from 'react'
import { couleurDe } from '../lib/couleurs.js'

// Reçu fictif : chaque texte porte le numéro de la question à laquelle il répond.
const RECU = [
  [['MAQUIS EXEMPLE', 3]],
  [['Cocody, Abidjan', 3]],
  [['Le 18/12/2026', 1]],
  [['2 Attiéké poisson', 2], ['5 000']],
  [['3 Jus de bissap', 2], ['1 500']],
  [['1 Alloco', 2], ['1 000']],
  [['TOTAL'], ['7 500 FCFA', 0]],
]
const QUESTIONS = [
  ['Combien ai-je payé ?', '7 500 FCFA'],
  ['C’était quand ?', 'Le 18 décembre 2026'],
  ['Qu’est-ce qu’on a pris ?', '2 attiéké poisson, 3 jus de bissap et 1 alloco'],
  ['Où était-ce ?', 'Au Maquis Exemple, à Cocody'],
]

export default function Demo() {
  const [choix, setChoix] = useState(0)
  return (
    <div className="demo">
      <div className="recu" role="img" aria-label="Reçu fictif d’un maquis, avec la réponse surlignée">
        {RECU.map((ligne, i) => (
          <p key={i}>
            {ligne.map(([texte, sujet]) => (
              <span key={texte} className={sujet === choix ? `trouve ${couleurDe(sujet + 1)}` : ''}>{texte}</span>
            ))}
          </p>
        ))}
      </div>
      <div className="demo-questions">
        <div role="group" aria-label="Choisis une question">
          {QUESTIONS.map(([texte], i) => (
            <button key={texte} className="puce" aria-pressed={i === choix} onClick={() => setChoix(i)}>{texte}</button>
          ))}
        </div>
        <p aria-live="polite"><mark className={couleurDe(choix + 1)}>{QUESTIONS[choix][1]}</mark></p>
      </div>
    </div>
  )
}
