import { Route, Routes } from 'react-router'
import Gabarit from './composants/Gabarit.jsx'
import Accueil from './pages/Accueil.jsx'
import APropos from './pages/APropos.jsx'
import Confidentialite from './pages/Confidentialite.jsx'
import Extraire from './pages/Extraire.jsx'
import Guide from './pages/Guide.jsx'
import Introuvable from './pages/Introuvable.jsx'

export default function App() {
  return (
    <Routes>
      <Route element={<Gabarit />}>
        <Route index element={<Accueil />} />
        <Route path="extraire" element={<Extraire />} />
        <Route path="guide" element={<Guide />} />
        <Route path="a-propos" element={<APropos />} />
        <Route path="confidentialite" element={<Confidentialite />} />
        <Route path="*" element={<Introuvable />} />
      </Route>
    </Routes>
  )
}
