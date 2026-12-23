import type { Baseline } from '../types/experiment';
import { classLabel, type ClassLabels } from './classMetadata';
import { directionalGap } from './generalization';
import { formatMetric, METRIC_INFO } from './modelResults';

/** Orientative signal: the largest class is at least four times the smallest. */
export const IMBALANCE_RATIO = 4;
export const CLASS_WEIGHT_NOTE = 'Ajustado dando más peso a las clases minoritarias. Es normal que accuracy quede por debajo de la referencia: revisa F1 macro y el recall por clase. Las probabilidades no reflejan la frecuencia real de las clases.';
export function classBalance(counts: ReadonlyMap<string, number>) {
  const sorted = [...counts].sort((a, b) => b[1] - a[1]);
  if (sorted.length < 2) return null;
  const total = sorted.reduce((sum, [, n]) => sum + n, 0), [majority, most] = sorted[0]!, [minority, least] = sorted.at(-1)!;
  return { majority, majorityShare: most / total, minority, minorityCount: least, minorityShare: least / total, imbalanced: most >= IMBALANCE_RATIO * least };
}
export function baselineName(baseline: Baseline<unknown>, labels: ClassLabels = {}) {
  return baseline.strategy === 'majority_class' ? `predecir siempre «${classLabel(String(baseline.value), labels)}»`
    : `predecir siempre la media de train (${Number(baseline.value).toLocaleString('es-ES', { maximumSignificantDigits: 5 })})`;
}
/** Positive means the model is better, for both maximised and minimised metrics. */
export const improvement = (metric: string, model: number | null | undefined, reference: number | null | undefined) => directionalGap(metric, model, reference);
export function formatImprovement(metric: string, value: number | null) {
  if (value === null) return '—';
  const text = formatMetric(metric, value).replace(' %', ' pp');
  return value > 0 ? `+${text}` : text;
}
/** States the observed fact only; it is not a significance test. */
export function baselineObservation(metric: string, model: number | null | undefined, reference: number | null | undefined) {
  const gain = improvement(metric, model, reference);
  if (gain === null) return null;
  const label = METRIC_INFO[metric]?.label ?? metric, values = `${formatMetric(metric, model!)} frente a ${formatMetric(metric, reference!)}`;
  return Math.abs(gain) < 1e-9 ? { beats: false, text: `${label}: el modelo iguala a la referencia (${values}).` }
    : gain > 0 ? { beats: true, text: `${label}: el modelo mejora la referencia (${values}).` }
    : { beats: false, text: `${label}: el modelo queda por debajo de la referencia (${values}).` };
}
