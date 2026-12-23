import { test } from 'node:test';
import assert from 'node:assert/strict';
import { sectionFromHash } from './navigation';
test('la URL determina la sección y lo desconocido abre la exploración', () => {
  assert.deepEqual(['#modelos', '#comparaciones', '#explorar', '', '#', '#otra'].map(sectionFromHash), ['models', 'comparisons', 'explore', 'explore', 'explore', 'explore']);
});
