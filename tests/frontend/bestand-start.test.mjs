/**
 * Der ungefilterte Start des Bestands: volle Grundmenge, alle Konvolute zu.
 *
 * Lauf: node --test tests/frontend/bestand-start.test.mjs
 */

import { test, describe } from 'node:test';
import assert from 'node:assert/strict';

import { readFile } from 'node:fs/promises';
import { baseIds, recordsFor } from '../../docs/js/data/records-for.js';
import { getFilter, isFilterActive } from '../../docs/js/ui/filter-state.js';
import { storeFromShipped } from './_shipped.mjs';

describe('Ungefilterter Start (E-253)', () => {
  test('keine Ansicht stellt den Erschliessungsstand vor', async () => {
    const source = await readFile(
      new URL('../../docs/js/views/bestand.js', import.meta.url), 'utf8');
    assert.ok(!/applyViewDefault/.test(source),
      'Der Bestand setzt wieder eine Voreinstellung; sie haelt einen Teil des '
      + 'Bestands hinter einem Filter zurueck, den die Spalte nicht nennt.');
    assert.ok(!/STAND_DEFAULT/.test(source));
  });

  test('der unberuehrte Filter zeigt die volle Grundmenge', async () => {
    const store = await storeFromShipped();
    // Der Filter-State ist frisch, solange keine Ansicht ihn angefasst hat; das
    // ist genau der Zustand des ersten Ladens.
    assert.equal(isFilterActive(), false, 'keine Facette weicht vom Nullpunkt ab');
    assert.equal(recordsFor(store, getFilter()).ids.size, baseIds(store).size);
  });

  test('kein Konvolut oeffnet sich auf diesem Start von selbst', async () => {
    const source = await readFile(
      new URL('../../docs/js/views/bestand.js', import.meta.url), 'utf8');
    // Jeder Kopf wartet auf seinen Chevron (Leseprobe 2026-12-09, loest E-206 ab).
    assert.ok(!/AutoOpen|firstKonvolutId/.test(source));
  });
});
