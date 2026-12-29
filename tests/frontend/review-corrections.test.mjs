/**
 * Corrections of the review of 2026-12-29 (section O), each against the silent
 * defect it closes. Totals are derived from the shipped data, so a corrected
 * source table does not break them.
 *
 * Run: node --test tests/frontend/review-corrections.test.mjs
 */

import { test, describe, before } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

import { buildOccurrences, groupPlaces, hasGeo } from '../../docs/js/data/place-evidence.js';
import { documentDateBounds } from '../../docs/js/data/loader.js';
import * as recordsForModule from '../../docs/js/data/records-for.js';
import * as karteMap from '../../docs/js/views/karte-map.js';
import * as strip from '../../docs/js/ui/sidebar-strip.js';
import * as dates from '../../docs/js/utils/date-parser.js';
import { searchSuggestions } from '../../docs/js/ui/search-data.js';
import { nodeTipLines } from '../../docs/js/views/record-detail-data.js';
import { aggregateUpSet, aggregateExportRows } from '../../docs/js/views/statistik-data.js';
import { landSection } from '../../docs/js/ui/sidebar-facets.js';
import { buildBibTeX } from '../../docs/js/views/korb.js';
import { storeFromShipped } from './_shipped.mjs';

const { recordsFor, facetInventory, baseRecords } = recordsForModule;

let store;
before(async () => { store = await storeFromShipped(); });

describe('O1 country facet', () => {
  test('documents with a place but no country at all are named in the tooltip', () => {
    const occurrences = buildOccurrences(store);
    const withPlace = new Set(occurrences.map(item => item.recordId));
    const countries = facetInventory(store, 'land').map(entry => entry.value)
      .filter(value => value !== '__missing__');
    const withCountry = recordsFor(store, { land: countries }).ids;
    const without = [...withPlace].filter(id => !withCountry.has(id)).length;
    assert.ok(without > 1, 'the shipped data no longer has the gap');
    const tip = landSection(store, []).tip();
    assert.match(tip, new RegExp(`Bei ${without} Dokumenten fehlt es allen`));
    assert.doesNotMatch(tip, /deren Orte in diesem Land liegen|erbt das Land/);
  });
});

describe('O2 one city grouping', () => {
  test('every place has the same documents in Orte and behind its filter', () => {
    const groups = groupPlaces(buildOccurrences(store));
    assert.ok(groups.length > 50);
    for (const group of groups) {
      assert.deepEqual([...recordsFor(store, { ort: [group.city] }).ids].sort(),
        [...group.records].sort(), group.city);
    }
  });

  test('a rare case variant keeps its wording and its own entry', () => {
    const variant = buildOccurrences(store).find(item => item.place === 'wien');
    assert.ok(variant, 'the shipped data no longer has the variant');
    assert.ok(store.locations.has('wien'));
    const [group] = groupPlaces([variant]);
    assert.equal(group.city, 'Wien', 'a cut with the variant alone names the city of the filter');
    assert.equal(group.evidence[0].place, 'wien');
  });
});

describe('O3 undated documents in a time window', () => {
  test('the window counts exactly the documents without a date', () => {
    const undated = baseRecords(store).filter(record => !documentDateBounds(record)).length;
    const cut = recordsFor(store, { zeitfenster: [1950, 1955] });
    assert.ok(undated > 0);
    assert.equal(cut.undatedKept, undated);
    assert.ok(cut.undatiert > undated, 'qualified dates are no missing dates');
    assert.equal(recordsFor(store, {}).undatedKept, 0);
  });

  test('the chip says it, and stays short without undated documents', () => {
    assert.equal(strip.windowLabel(1950, 1955, 46), 'Zeitraum: 1950–1955 (und 46 ohne Datum)');
    assert.equal(strip.windowLabel(1950, 1955, 0), 'Zeitraum: 1950–1955');
  });
});

describe('O4 opening frame of the map', () => {
  test('the two cities overseas do not widen the frame of the shipped places', () => {
    const points = groupPlaces(buildOccurrences(store).filter(hasGeo)).map(group => ({
      city: group.city, x: group.evidence[0].placeLon, y: group.evidence[0].placeLat }));
    const overseas = points.filter(point => point.x < -30);
    assert.ok(overseas.length > 0, 'the shipped data no longer has a city overseas');
    const frame = karteMap.openingBounds(points, 17);
    for (const { city, x, y } of points) {
      const inside = x >= frame.x0 && x <= frame.x1 && y >= frame.y0 && y <= frame.y1;
      assert.equal(inside, x >= -30, city);
    }
  });
  test('few points are never dropped', () => {
    assert.deepEqual(karteMap.openingBounds([{ x: 0, y: 0 }, { x: -200, y: 5 }], 45),
      { x0: -200, x1: 0, y0: 0, y1: 5 });
  });
});

describe('O9 replacement spelling in the shared search', () => {
  test('Boehm and Zuerich reach every document of Böhm and Zürich, Bohm and Zurich too', () => {
    const cases = [[store.persons, 'Böhm', ['Boehm', 'Bohm']], [store.locations, 'Zürich', ['Zuerich', 'Zurich']]];
    for (const [entries, name, queries] of cases) {
      const expected = [...entries].filter(([key]) => key.includes(name)).flatMap(([, entry]) => [...entry.records]);
      assert.ok(expected.length > 0);
      for (const query of queries) {
        const { ids } = recordsFor(store, { search: query });
        assert.ok(expected.every(id => ids.has(id)), query);
      }
    }
    assert.equal(searchSuggestions(store, {}, 'Zuerich')[0].label, 'Zürich');
    assert.ok(recordsFor(store, { search: 'Zuerich' }).witnesses.some(item => item.value === 'Zürich'));
  });
});

describe('O10 exports', () => {
  test('the UpSet rows name the document list once per mark and lose no evidence', () => {
    const { intersections } = aggregateUpSet(store, recordsFor(store, {}).ids,
      ['person', 'institution', 'werk'].map(value => ({ facet: 'verknuepfung', value })));
    const rows = aggregateExportRows(intersections);
    for (const item of intersections) {
      const own = rows.filter(row => row.key === item.key);
      assert.deepEqual(own.map(row => row.recordIds).filter(Boolean), [item.recordIds.join('|')]);
      assert.equal(own[0].recordIds, item.recordIds.join('|'));
      assert.deepEqual(new Set(own.map(row => row.witnessRecordId)), new Set(item.recordIds));
      assert.ok(own.length >= item.witnesses.length);
    }
  });

  test('BibTeX keeps an institution whole and a person parseable', () => {
    const role = { 'skos:prefLabel': 'verfasser:in' };
    const agent = (type, name) => ({ '@type': type, name, role });
    const record = { '@id': 'x', 'rico:identifier': 'X', 'rico:title': 'T',
      'm3gim-ontology:hasAssociatedAgent': [
        agent('rico:CorporateBody', 'Nord- und Westdeutscher Rundfunkverband'),
        agent('rico:Person', 'Böhm, Karl'), agent('rico:Group', 'A & B')] };
    const bib = buildBibTeX(['x'], { records: new Map([['x', record]]), agentRelations: new Map() });
    assert.match(bib, /author {4}= \{\{Nord- und Westdeutscher Rundfunkverband\} and Böhm, Karl and \{A \\& B\}\}/);
    const single = { ...record, 'm3gim-ontology:hasAssociatedAgent': [agent('rico:CorporateBody', 'KUG')] };
    assert.match(buildBibTeX(['x'], { records: new Map([['x', single]]) }), /author {4}= \{\{KUG\}\}/);
  });
});

describe('O13 contrast of the lightest text tone', () => {
  const css = readFileSync(new URL('../../docs/css/variables.css', import.meta.url), 'utf-8');
  const token = name => css.match(new RegExp(`${name}:\\s*(#[0-9A-Fa-f]{6})`))[1];
  const luminance = hex => [1, 3, 5].map(at => parseInt(hex.slice(at, at + 2), 16) / 255)
    .map(c => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4))
    .reduce((sum, c, i) => sum + c * [0.2126, 0.7152, 0.0722][i], 0);
  const contrast = (a, b) => {
    const [low, high] = [luminance(a), luminance(b)].sort((x, y) => x - y);
    return (high + 0.05) / (low + 0.05);
  };
  // Work area, column and footer, hover rows, selected or hovered chips.
  for (const surface of ['--surface', '--surface-2', '--surface-3', '--accent-soft']) {
    test(`tertiary text on ${surface}`, () => {
      const ratio = contrast(token('--color-text-tertiary'), token(surface));
      assert.ok(ratio >= 4.5, `${ratio.toFixed(2)} to 1`);
    });
  }
  test('the three text tones stay distinct steps', () => {
    const [first, second, third] = ['primary', 'secondary', 'tertiary']
      .map(step => contrast(token(`--color-text-${step}`), token('--surface')));
    assert.ok(first > second && second > third);
  });
});

describe('Years before Christ', () => {
  test('a negative year reads as v. Chr. in dates, life dates and tooltips', () => {
    assert.equal(dates.formatDate('-0496'), '496 v. Chr.');
    assert.equal(dates.formatDate('-406-01'), 'Jänner 406 v. Chr.');
    assert.equal(dates.lifeDates('-0496', '-0406'), '496 v. Chr.–406 v. Chr.');
    assert.equal(dates.lifeDates('1894-08-28', '1981-08-14'), '1894–1981');
    assert.equal(dates.lifeDates('1894-08-28', null, { full: true }), '*1894-08-28');
    assert.deepEqual(nodeTipLines({ 'schema:birthDate': '-0496', 'schema:birthPlace': 'Kolonos' }),
      ['Geburt: 496 v. Chr., Kolonos']);
  });
});
