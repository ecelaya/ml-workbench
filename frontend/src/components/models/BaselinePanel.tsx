import type { Baseline, Task } from '../../types/experiment';
import type { ClassLabels } from '../../lib/classMetadata';
import { baselineName, baselineObservation, formatImprovement, improvement } from '../../lib/baseline';
import { formatMetric, METRIC_INFO } from '../../lib/modelResults';
import { Note, Panel, Table } from '../eda/Shared';

interface Props { baseline: Baseline<unknown>; reference: Record<string, number | null | undefined>; model: Record<string, number | null | undefined>; metrics: string[]; task: Task; scope: string; labels?: ClassLabels }
const show = (metric: string, value: number | null | undefined) => typeof value === 'number' && Number.isFinite(value) ? formatMetric(metric, value) : '—';
export function BaselinePanel({ baseline, reference, model, metrics, task, scope, labels }: Props) {
  const key = task === 'regression' ? ['rmse'] : ['accuracy', 'f1_macro'];
  const observations = key.flatMap(metric => baselineObservation(metric, model[metric], reference[metric]) ?? []);
  return <Panel title="¿Aporta algo el modelo?" detail={`Comparación con una referencia que ignora los predictores: ${baselineName(baseline, labels)}. ${scope}`}>
    {observations.map(item => item.beats ? <Note key={item.text}>{item.text}</Note> : <div className="model-notice baseline-notice" key={item.text}>{item.text}</div>)}
    <Table headers={['Métrica', 'Modelo', 'Referencia', 'Mejora (positiva = mejor modelo)']} rows={metrics.map(metric => [METRIC_INFO[metric]?.label ?? metric, show(metric, model[metric]), show(metric, reference[metric]), formatImprovement(metric, improvement(metric, model[metric], reference[metric]))])}/>
    <Note>{task === 'regression' ? 'La media procede solo de train.' : 'La clase mayoritaria procede solo de train. Las métricas de la clase positiva pueden ser 0 o indefinidas para la referencia, o tener recall 1 si la positiva es la mayoritaria.'} Superarla es el mínimo exigible, no una prueba de que el modelo sea útil ni de significación estadística.</Note>
  </Panel>;
}
