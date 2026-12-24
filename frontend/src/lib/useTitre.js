import { useEffect } from 'react'
import { SITE } from '../site.js'

export function useTitre(titre) {
  useEffect(() => {
    document.title = titre ? `${titre} | ${SITE.nom}` : `${SITE.nom} : lis tes documents, garde l’essentiel`
  }, [titre])
}
