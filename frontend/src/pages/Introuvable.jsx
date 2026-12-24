import { Link } from 'react-router'
import { useTitre } from '../lib/useTitre.js'

export default function Introuvable() {
  useTitre('Page introuvable')
  return (
    <div className="large lecture">
      <h1>Cette page n’existe pas</h1>
      <p className="chapo">L’adresse est peut-être incomplète.</p>
      <Link className="bouton" to="/">Revenir à l’accueil</Link>
    </div>
  )
}
