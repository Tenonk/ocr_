import { useEffect, useState } from 'react'

const poids = (o) => (o > 1e6 ? `${(o / 1e6).toFixed(1).replace('.', ',')} Mo` : `${Math.max(1, Math.round(o / 1e3))} Ko`)

export default function Depot({ fichier, erreur, onChoix, onRetirer, onExemple }) {
  const [vignette, setVignette] = useState(null)
  const [survol, setSurvol] = useState(false)

  useEffect(() => {
    if (!fichier?.type.startsWith('image/')) return setVignette(null)
    const url = URL.createObjectURL(fichier)
    setVignette(url)
    return () => URL.revokeObjectURL(url)
  }, [fichier])

  return (
    <div className={erreur ? 'invalide' : ''}>
      <label
        className={`depot ${survol ? 'survol' : ''} ${fichier ? 'rempli' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setSurvol(true) }}
        onDragLeave={() => setSurvol(false)}
        onDrop={(e) => {
          e.preventDefault()
          setSurvol(false)
          if (e.dataTransfer.files[0]) onChoix(e.dataTransfer.files[0])
        }}
      >
        <input
          id="fichier"
          type="file"
          accept="image/jpeg,image/png,image/webp,application/pdf,.pdf"
          aria-describedby={erreur ? 'fichier-erreur' : 'fichier-aide'}
          aria-invalid={erreur ? true : undefined}
          onChange={(e) => {
            if (e.target.files[0]) onChoix(e.target.files[0])
            e.target.value = ''
          }}
        />
        {vignette && <img src={vignette} alt="" />}
        <span className="depot-texte">
          <strong>{fichier ? fichier.name : 'Choisir un document'}</strong>
          <span id="fichier-aide">
            {fichier ? `${poids(fichier.size)}. Touche ici pour le remplacer.` : 'Ou dépose-le ici. JPG, PNG, WebP ou PDF, 4 Mo et 5 pages maximum.'}
          </span>
        </span>
      </label>
      {erreur && <p className="erreur" id="fichier-erreur">{erreur}</p>}
      <p className="sous-depot">
        {fichier ? (
          <button type="button" className="discret" onClick={onRetirer}>Retirer le document</button>
        ) : (
          <button type="button" className="discret" onClick={onExemple}>Pas de document ? Utiliser un reçu d’exemple</button>
        )}
      </p>
    </div>
  )
}
