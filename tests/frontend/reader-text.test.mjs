/**
 * The reader-text gate (docs/js/utils/reader-text.js) decides which recorded
 * values reach the reader view. The fixed cases pin each rule; the sweep runs
 * every tooltip line of the record detail over the shipped dataset, so a new
 * leak in the data fails here and not in the next acceptance reading.
 *
 * Lauf: node --test tests/frontend/reader-text.test.mjs
 */

import { test } from 'node:test';
import assert from 'node:assert/strict';

import {
  readerNote, readerIndexNote, readerTerm, readerDate, readerSignature,
} from '../../docs/js/utils/reader-text.js';
import { nodeTipLines, qualityTipLines, partitionRecord } from '../../docs/js/views/record-detail-data.js';
import { ensureArray } from '../../docs/js/utils/format.js';
import { storeFromShipped } from './_shipped.mjs';

test('notes lose a doubled label and cataloguing markers', () => {
  assert.equal(readerNote('Anmerkung: Anmerkung: immer'), 'immer');
  assert.equal(readerNote('Anmerkung: Verlängerung von 1965'), 'Verlängerung von 1965');
  for (const marker of ['erwähnt', 'Aufführung', 'sic!', ' ??? ', '']) assert.equal(readerNote(marker), null);
  assert.equal(readerNote('Vertrag nicht eingehalten'), 'Vertrag nicht eingehalten');
});

test('index notes lose archival identifiers and keep their wording', () => {
  assert.equal(readerIndexNote('Wagner, Richard (UAKUG/NIM_007_4)'), 'Wagner, Richard');
  assert.equal(readerIndexNote('Kritiker (unvollständig: UAKUG/NIM_004, Folio 16)'), 'Kritiker (unvollständig)');
  assert.equal(readerIndexNote('UAKUG/NIM_007_10 Regierungsrat (Intendanz Bayerische Staatsoper)'),
    'Regierungsrat (Intendanz Bayerische Staatsoper)');
  assert.equal(readerIndexNote('Sänger'), 'Sänger');
});

test('labels, dates and signatures take their reading form', () => {
  assert.equal(readerTerm('lohnbestätigung'), 'Lohnbestätigung');
  assert.equal(readerDate('1737-11-04'), '4. November 1737');
  assert.equal(readerDate('+1737-11-04T00:00:00Z'), '4. November 1737');
  assert.equal(readerDate('um 1900'), 'um 1900');
  assert.equal(readerSignature('UAKUG/NIM_073 30_1'), 'NIM_073 30.1');
  assert.equal(readerSignature('UAKUG/NIM_005'), 'NIM_005');
});

test('shipped data: no detail tooltip carries an identifier, a doubled label or an ISO date', async () => {
  const store = await storeFromShipped();
  const offending = [];
  const check = (where, lines) => {
    for (const line of lines) {
      if (/UAKUG\//.test(line) || /Anmerkung:\s*Anmerkung/i.test(line)
        || /:\s*\d{4}-\d{2}-\d{2}\b/.test(line)
        || /^Anmerkung: (erwähnt|Aufführung|sic!)$/i.test(line)) offending.push(`${where}: ${line}`);
    }
  };
  for (const record of store.records.values()) {
    const id = record['rico:identifier'];
    const nodes = [
      ...ensureArray(record['m3gim-ontology:hasAssociatedAgent']),
      ...ensureArray(record['rico:hasOrHadSubject']),
      ...ensureArray(record['rico:hasOrHadLocation']),
    ];
    for (const node of nodes) check(id, nodeTipLines(node));
    const { details, eventDatings, mentionedDatings } = partitionRecord(record, store);
    for (const d of [...eventDatings, ...mentionedDatings]) check(id, qualityTipLines(d.qualityFlag, d.description));
    for (const d of details) check(id, qualityTipLines(null, d.description));
  }
  assert.deepEqual(offending, []);
});
