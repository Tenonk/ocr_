import { useEffect, useRef, useState } from 'react'
import { Link, useLocation } from 'react-router'
import Depot from '../composants/Depot.jsx'
import FormulaireContexte from '../composants/FormulaireContexte.jsx'
import Resultat from '../composants/Resultat.jsx'
import { CONTEXTE_VIDE, depuisModele, EXEMPLE, MODELES, verifier } from '../lib/contexte.js'
import { useExtraction } from '../lib/useExtraction.js'
import { useTitre } from '../lib/useTitre.js'

export default function Extraire() {
  useTitre('Extraire')
  const depart = useLocation().state
  const [fichier, setFichier] = useState(null)
  const [contexte, setContexte] = useState(() => (depart?.modele in MODELES ? depuisModele(depart.modele) : CONTEXTE_VIDE))
  const [sansTrace, setSansTrace] = useState(false)
  const [erreurs, setErreurs] = useState({})
  const { etat, resultat, erreur, attente, lancer, annuler } = useExtraction()
  const zone = useRef(null)
  const lecture = etat === 'lecture'

  useEffect(() => {
    if (depart?.exemple) chargerExemple()
  }, []) // seulement à l'arrivée sur la page

  useEffect(() => {
    if (etat === 'lecture' || etat === 'fini') {
      zone.current?.focus({ preventScroll: true })
      zone.current?.scrollIntoView({ block: 'start' })
    }
  }, [etat])

  function choisir(f) {
    annuler()
    setFichier(f)
    setErreurs(({ fichier: _, ...reste }) => reste)
  }

  function modifier(suivant) {
    setContexte(suivant)
    // Une erreur déjà affichée disparaît dès qu'elle est corrigée.
    setErreurs((avant) => {
      const restantes = verifier({ fichier, contexte: suivant })
      return Object.fromEntries(Object.entries(restantes).filter(([cle]) => cle in avant))
    })
  }

  async function chargerExemple() {
    try {
      const reponse = await fetch(EXEMPLE.url)
      if (!reponse.ok) throw new Error()
      choisir(new File([await reponse.blob()], EXEMPLE.nom, { type: 'image/png' }))
      setContexte(depuisModele(EXEMPLE.modele))
      setErreurs({})
    } catch {
      setErreurs({ fichier: 'L’exemple n’a pas pu être chargé. Vérifie ta connexion.' })
    }
  }

  function envoyer(e) {
    e.preventDefault()
    if (lecture || attente > 0) return
    const trouvees = verifier({ fichier, contexte })
    setErreurs(trouvees)
    const premiere = Object.keys(trouvees)[0]
    if (premiere) return document.getElementById(premiere)?.focus()
    lancer({ fichier, contexte, sansTrace })
  }

  function recommencer() {
    choisir(null)
    window.scrollTo(0, 0)
  }

  return (
    <div className="large outil">
      <h1>Que veux-tu extraire ?</h1>
      <form className="atelier" onSubmit={envoyer} noValidate>
        <section aria-labelledby="etape-1">
          <h2 id="etape-1"><span className="numero">1</span>Ton document</h2>
          <Depot fichier={fichier} erreur={erreurs.fichier} onChoix={choisir} onRetirer={() => choisir(null)} onExemple={chargerExemple} />
        </section>
        <section aria-labelledby="etape-2">
          <h2 id="etape-2"><span className="numero">2</span>Ta demande</h2>
          <FormulaireContexte contexte={contexte} erreurs={erreurs} onChange={modifier} />
          <label className="case">
            <input type="checkbox" checked={sansTrace} onChange={(e) => setSansTrace(e.target.checked)} />
            <span>Ne rien garder dans le cache<small>Conseillé pour une pièce d’identité.</small></span>
          </label>
          {erreur && <p className="erreur encadre" role="alert">{erreur} Ta demande est conservée.</p>}
          <button className="bouton" aria-disabled={lecture || attente > 0 || undefined}>
            {lecture ? 'Extraction en cours' : attente > 0 ? `Réessaie dans ${attente} s` : 'Extraire'}
          </button>
          <p className="aide">Le texte lu est envoyé à Groq. <Link to="/confidentialite">Voir ce que deviennent tes données</Link></p>
        </section>
      </form>

      <div ref={zone} className="ancre" tabIndex="-1">
        <p className="sr" role="status">{lecture ? 'Extraction en cours' : resultat ? 'Le résultat est prêt' : ''}</p>
        {lecture && (
          <div className="attente">
            <div className="feuille" aria-hidden="true"><i /><i /><i /><i /><i /></div>
            <div>
              <h2>On lit ton document</h2>
              <p>Cela prend en général quelques secondes, un peu plus pour un PDF de plusieurs pages.</p>
              <button className="bouton second" onClick={annuler}>Annuler</button>
            </div>
          </div>
        )}
        {resultat && <Resultat donnees={resultat} nom={fichier.name} onRecommencer={recommencer} />}
      </div>
    </div>
  )
}
