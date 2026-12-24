import { useCallback, useEffect, useRef, useState } from 'react'
import { extraire } from './api.js'

const DEPART = { etat: 'repos', resultat: null, erreur: '' }

// Gère une extraction à la fois : lancement, annulation, attente après une limite.
export function useExtraction() {
  const [suivi, setSuivi] = useState(DEPART)
  const [attente, setAttente] = useState(0)
  const controle = useRef(null)

  const annuler = useCallback(() => {
    controle.current?.abort()
    controle.current = null
    setSuivi(DEPART)
  }, [])

  useEffect(() => () => controle.current?.abort(), [])

  useEffect(() => {
    if (!attente) return
    const minuterie = setTimeout(() => setAttente((s) => s - 1), 1000)
    return () => clearTimeout(minuterie)
  }, [attente])

  const lancer = useCallback(async (demande) => {
    controle.current?.abort()
    const courant = new AbortController()
    controle.current = courant
    setSuivi({ ...DEPART, etat: 'lecture' })
    try {
      const resultat = await extraire({ ...demande, signal: courant.signal })
      if (controle.current === courant) setSuivi({ etat: 'fini', resultat, erreur: '' })
    } catch (e) {
      if (controle.current !== courant || e.name === 'AbortError') return
      if (e.attente > 0 && e.attente <= 60) setAttente(e.attente)
      setSuivi({ etat: 'erreur', resultat: null, erreur: e.message })
    }
  }, [])

  return { ...suivi, attente, lancer, annuler }
}
