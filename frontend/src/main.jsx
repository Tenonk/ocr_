import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router'
import '@fontsource-variable/fredoka'
import '@fontsource-variable/figtree'
import '@fontsource/ibm-plex-mono'
import './styles/base.css'
import './styles/pages.css'
import './styles/extraire.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <BrowserRouter>
    <App />
  </BrowserRouter>,
)
