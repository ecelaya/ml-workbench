import type { ComparisonResult } from '../../types/comparison';
import { Note, Panel } from '../eda/Shared';
import type { ClassLabels } from '../../lib/classMetadata';
import { CLASS_WEIGHT_NOTE } from '../../lib/baseline';
import { BaselinePanel } from './BaselinePanel';
import { Generalization } from './Generalization';
export function ModelCVResults({ result, busy, attempted, onEvaluate, targetUnits, classLabels }: { classLabels?: ClassLabels; result: ComparisonResult; busy: boolean; attempted: boolean; onEvaluate: () => void; targetUnits?: string }) {
  const means = (metrics: ComparisonResult['models'][number]['metrics'] = {}) => Object.fromEntries(Object.entries(metrics).map(([name, stat]) => [name, stat.valid_folds === result.folds ? stat.mean : null]));
  return <>{result.baseline && <BaselinePanel baseline={result.baseline} reference={means(result.baseline.metrics)} model={means(result.models[0]?.metrics)} metrics={result.metric_names} task={result.metric_names.includes('rmse') ? 'regression' : 'classification'} scope="Medias de validación en los mismos folds; test no se ha consultado." labels={classLabels}/>}<Generalization cv={result} targetUnits={targetUnits}/><Panel title="CV sobre train completada" detail={`${result.splitter}, shuffle, semilla ${result.seed}; ${result.sizes.train} registros para CV, ${result.sizes.test} reservados para test.`}>
    <Note>Duración global: {result.duration_seconds.toFixed(2)} s. Cada fold ajustó un Pipeline nuevo, sin utilizar test. Sesión válida hasta {new Date(result.expires_at * 1000).toLocaleTimeString('es-ES')}.</Note>
    {result.class_weight && <Note>{CLASS_WEIGHT_NOTE}</Note>}
    {result.warnings.map((warning, i) => <Note key={i}>{warning}</Note>)}
    {result.models[0]?.folds.map(f => f.warnings.length > 0 && <Note key={f.fold}>Fold {f.fold}: {f.warnings.join(' · ')}</Note>)}
    <div className="eda-controls"><button className="primary" disabled={busy || attempted} onClick={onEvaluate}>Reajustar con todo train y evaluar una vez en test</button></div>
    <Note>Opcional: esta confirmación consume el intento de evaluación, también si falla o agota el tiempo durante la ejecución. Si el servidor está ocupado y la rechaza, podrás reintentarla. No se cambia el modelo automáticamente según test.</Note>
  </Panel></>;
}
