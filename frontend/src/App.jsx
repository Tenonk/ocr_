import { useEffect, useRef, useState } from 'react'
import { extraire } from './api.js'
import Resultat from './Resultat.jsx'

const EXEMPLES = {
  Facture: 'Facture d’un fournisseur. Je veux le numéro, la date, le fournisseur, le client, les articles avec leurs prix et le total à payer.',
  Reçu: 'Reçu de caisse. Je veux le nom du magasin, la date, les achats et le montant payé.',
  'Pièce d’identité': 'Carte d’identité ivoirienne. Je veux le nom, les prénoms, la date et le lieu de naissance, le numéro du document et la date d’expiration.',
  CV: 'CV d’un candidat. Je veux son nom, ses coordonnées, ses expériences, ses diplômes et ses compétences.',
  'Relevé de notes': 'Relevé de notes d’un étudiant. Je veux son nom, sa filière, chaque matière avec sa note et la moyenne.',
}

export default function App() {
  const [fichier, setFichier] = useState(null)
  const [vignette, setVignette] = useState(null)
  const [contexte, setContexte] = useState('')
  const [survol, setSurvol] = useState(false)
  const [enCours, setEnCours] = useState(false)
  const [erreur, setErreur] = useState('')
  const [resultat, setResultat] = useState(null)
  const requete = useRef(null)
  const zoneResultat = useRef(null)

  useEffect(() => {
    if (!fichier?.type.startsWith('image/')) return setVignette(null)
    const url = URL.createObjectURL(fichier)
    setVignette(url)
    return () => URL.revokeObjectURL(url)
  }, [fichier])

  useEffect(() => {
    if (resultat) zoneResultat.current?.scrollIntoView({ block: 'start' })
  }, [resultat])

  function choisir(f) {
    if (!f) return
    requete.current?.abort()
    setFichier(f)
    setResultat(null)
    setErreur('')
  }

  async function lancer(e) {
    e.preventDefault()
    if (!fichier) return setErreur('Ajoute d’abord un document.')
    const controle = new AbortController()
    requete.current = controle
    setEnCours(true)
    setErreur('')
    try {
      const r = await extraire(fichier, contexte, controle.signal)
      if (requete.current === controle && !controle.signal.aborted) setResultat(r)
    } catch (err) {
      if (err.name !== 'AbortError') setErreur(err.message)
    } finally {
      if (requete.current === controle) setEnCours(false)
    }
  }

  return (
    <>
      <header>
        <p className="marque"><mark>Surligne</mark></p>
        <h1>Dis ce que tu cherches, on le trouve dans le document.</h1>
      </header>

      <main>
        <form onSubmit={lancer}>
          <label
            className={`depot ${survol ? 'survol' : ''} ${fichier ? 'rempli' : ''}`}
            onDragOver={(e) => { e.preventDefault(); setSurvol(true) }}
            onDragLeave={() => setSurvol(false)}
            onDrop={(e) => { e.preventDefault(); setSurvol(false); choisir(e.dataTransfer.files[0]) }}
          >
            <input
              type="file"
              accept="image/jpeg,image/png,image/webp,application/pdf,.pdf"
              onChange={(e) => { choisir(e.target.files[0]); e.target.value = '' }}
            />
            {vignette && <img src={vignette} alt="" />}
            <span className="depot-texte">
              <strong>{fichier ? fichier.name : 'Choisis un document'}</strong>
              <span>{fichier ? 'Clique pour en changer' : 'ou dépose-le ici. JPG, PNG, WebP ou PDF (5 pages, 4 Mo).'}</span>
            </span>
          </label>

          <div className="contexte">
            <label htmlFor="contexte">Contexte du document</label>
            <textarea
              id="contexte"
              rows="5"
              maxLength="2000"
              value={contexte}
              onChange={(e) => setContexte(e.target.value)}
              placeholder="Ex. : c’est une ordonnance, je veux le nom du médecin, la date et la liste des médicaments."
            />
            <div className="exemples" role="group" aria-label="Exemples de contexte">
              {Object.entries(EXEMPLES).map(([nom, texte]) => (
                <button type="button" key={nom} onClick={() => setContexte(texte)}>{nom}</button>
              ))}
            </div>
            <button className="principal" disabled={enCours}>
              {enCours ? 'Lecture en cours…' : resultat ? 'Relancer l’extraction' : 'Extraire'}
            </button>
            <p className="note">Le document n’est pas enregistré. Son texte est envoyé à Groq pour être structuré.</p>
            {erreur && <p className="erreur" role="alert">{erreur}</p>}
          </div>
        </form>

        <div ref={zoneResultat} className="ancre" aria-live="polite">
          {enCours && <div className="attente"><i /><i /><i /><i /><span className="sr">Lecture en cours</span></div>}
          {!enCours && resultat && <Resultat donnees={resultat} nom={fichier.name} />}
        </div>
      </main>
    </>
  )
}
