import { Note } from '../eda/Shared';
export function ClassWeightOption({ checked, onChange, shared = false }: { checked: boolean; onChange: (value: boolean) => void; shared?: boolean }) {
  return <>
    <div className="eda-controls"><label className="model-check"><input type="checkbox" checked={checked} onChange={e => onChange(e.target.checked)}/>Dar más peso a las clases minoritarias</label></div>
    <Note>Opcional. Equivocarse en una clase poco frecuente cuenta más durante el ajuste; no se crean ni eliminan registros y los pesos se calculan solo con los datos de ajuste.{shared && ' Se aplica a todos los candidatos.'} Suele subir el recall de la clase minoritaria a costa de su precision y de accuracy. Las probabilidades dejan de reflejar la frecuencia real de las clases.</Note>
  </>;
}
