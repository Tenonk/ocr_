import { useEffect } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router'
import { SITE } from '../site.js'

const LIENS = [
  ['/', 'Accueil'],
  ['/extraire', 'Extraire'],
  ['/guide', 'Guide'],
  ['/a-propos', 'À propos'],
]

export default function Gabarit() {
  const { pathname } = useLocation()
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [pathname])

  return (
    <>
      <a className="evitement" href="#contenu">Aller au contenu</a>
      <header className="entete">
        <div className="large">
          <Link className="marque" to="/"><img src="/icone.svg" alt="" width="34" height="34" />{SITE.nom}</Link>
          <nav aria-label="Navigation principale">
            {LIENS.map(([vers, nom]) => <NavLink key={vers} to={vers} end>{nom}</NavLink>)}
          </nav>
        </div>
      </header>
      <main id="contenu" tabIndex="-1"><Outlet /></main>
      <footer className="pied">
        <div className="large">
          <span>Conçu à Abidjan par {SITE.auteur}</span>
          <span>
            <Link to="/confidentialite">Confidentialité</Link>
            <a href={SITE.code}>Code source</a>
          </span>
        </div>
      </footer>
    </>
  )
}
