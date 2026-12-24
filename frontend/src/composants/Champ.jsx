// Étiquette, aide et erreur reliées au contrôle pour les lecteurs d'écran.
export default function Champ({ id, titre, aide, erreur, facultatif, comme: Controle = 'input', ...props }) {
  const decrit = [aide && `${id}-aide`, erreur && `${id}-erreur`].filter(Boolean).join(' ') || undefined
  return (
    <div className={`champ ${erreur ? 'invalide' : ''}`}>
      <label htmlFor={id}>{titre}{facultatif && <small> (facultatif)</small>}</label>
      {aide && <p className="aide" id={`${id}-aide`}>{aide}</p>}
      <Controle id={id} aria-describedby={decrit} aria-invalid={erreur ? true : undefined} {...props} />
      {erreur && <p className="erreur" id={`${id}-erreur`}>{erreur}</p>}
    </div>
  )
}
