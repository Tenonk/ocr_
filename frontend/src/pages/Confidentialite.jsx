import { useTitre } from '../lib/useTitre.js'

export default function Confidentialite() {
  useTitre('Confidentialité')
  return (
    <div className="large lecture">
      <h1>Ce que deviennent tes documents</h1>
      <p className="chapo">Ton fichier est lu en mémoire puis oublié. Voici le détail, y compris ce qui sort du site.</p>
      <section className="partie">
        <h2>Le fichier</h2>
        <p>L’image ou le PDF n’est jamais enregistré, ni sur le disque, ni dans le cache.</p>
      </section>
      <section className="partie">
        <h2>Le texte envoyé à Groq</h2>
        <p>
          Le texte lu et ton contexte sont transmis à Groq, un service externe, qui produit la réponse.
          L’image ne lui est pas envoyée. N’envoie pas un document que tu n’as pas le droit de partager.
        </p>
      </section>
      <section className="partie">
        <h2>Le cache</h2>
        <p>
          Pour répondre plus vite si tu renvoies le même fichier, le texte et le résultat sont gardés chiffrés
          pendant une heure. Il faut le fichier d’origine pour les relire. Coche « Ne rien garder dans le cache » pour
          t’en passer : l’envoi à Groq, lui, reste nécessaire.
        </p>
      </section>
      <section className="partie">
        <h2>Ton adresse IP</h2>
        <p>
          Elle sert à limiter le nombre de demandes. Le compteur utilise une empreinte de l’adresse et
          disparaît au bout d’un jour. L’hébergeur, Vercel, tient ses propres journaux techniques.
        </p>
      </section>
      <section className="partie">
        <h2>Cookies</h2>
        <p>Le site n’en dépose aucun et n’utilise pas d’outil de mesure d’audience.</p>
      </section>
    </div>
  )
}
