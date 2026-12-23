import { test } from 'node:test';
import assert from 'node:assert/strict';
import { baselineName, baselineObservation, classBalance, formatImprovement, improvement } from './baseline';

test('el desbalanceo es una señal por proporción entre clases, no un error', () => {
  const heavy = classBalance(new Map([['si', 20], ['no', 380]]))!;
  assert.equal(heavy.majority, 'no'); assert.equal(heavy.majorityShare, .95); assert.equal(heavy.minorityCount, 20); assert.equal(heavy.imbalanced, true);
  assert.equal(classBalance(new Map([['0', 809], ['1', 500]]))!.imbalanced, false);
  assert.equal(classBalance(new Map([['a', 80], ['b', 20]]))!.imbalanced, true);
  assert.equal(classBalance(new Map([['a', 5]])), null);
});
test('la mejora es positiva cuando el modelo es mejor, también en métricas de error', () => {
  assert.equal(improvement('rmse', 2, 5), 3); assert.equal(improvement('accuracy', .75, .5), .25);
  assert.equal(formatImprovement('accuracy', .25), '+25,00 pp'); assert.equal(formatImprovement('rmse', null), '—'); assert.equal(formatImprovement('r2', -.00001), '0,0000');
});
test('igualar o empeorar la referencia se dice expresamente y lo indefinido no se interpreta', () => {
  assert.deepEqual(baselineObservation('accuracy', .95, .95), { beats: false, text: 'Accuracy: el modelo iguala a la referencia (95,00 % frente a 95,00 %).' });
  assert.equal(baselineObservation('rmse', 4, 5)!.beats, true); assert.equal(baselineObservation('r2', -.1, 0)!.beats, false);
  assert.equal(baselineObservation('roc_auc', .8, null), null);
  assert.equal(baselineName({ strategy: 'majority_class', value: '0', metrics: {} }, { '0': 'No sobrevivió' }), 'predecir siempre «No sobrevivió (0)»');
});
