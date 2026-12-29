// The year axis of the time distribution names the bar it stands under.
import test from 'node:test';
import assert from 'node:assert/strict';
import { timeAxisTicks } from '../../docs/js/views/dashboard-time.js';

test('every year of a short window is labelled once, at the centre of its bar', () => {
  assert.deepEqual(timeAxisTicks(1951, [1951, 1956], 1), [
    { at: 1951.5, label: '1951' }, { at: 1952.5, label: '1952' }, { at: 1953.5, label: '1953' },
    { at: 1954.5, label: '1954' }, { at: 1955.5, label: '1955' },
  ]);
});

test('grouped bars carry their whole span', () => {
  assert.deepEqual(timeAxisTicks(1940, [1940, 1970], 10).map(tick => tick.label),
    ['1940–1949', '1950–1959', '1960–1969']);
});

test('a long span keeps few labels, each still inside its own bar', () => {
  const ticks = timeAxisTicks(1944, [1944, 1969], 1);
  assert.ok(ticks.length <= 12);
  for (const { at, label } of ticks) assert.equal(Math.floor(at), Number(label));
});
