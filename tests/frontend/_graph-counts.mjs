/**
 * Expected totals, counted on the raw shipped graph. Nothing here calls the
 * frontend, so a wrong total cannot confirm itself, and a corrected source
 * table moves both sides together. `_graph_counts.py` is the browser-side twin.
 */

import { readFileSync } from 'node:fs';

const list = value => (Array.isArray(value) ? value : value == null ? [] : [value]);
const LINKS = ['m3gim-ontology:hasAssociatedAgent', 'rico:hasOrHadSubject',
  'rico:hasOrHadLocation', 'm3gim-ontology:hasAnnotation',
  'm3gim-ontology:hasPerformance', 'm3gim-ontology:hasDetail'];
const NAMED = LINKS.slice(0, 3);

const graph = JSON.parse(readFileSync(
  new URL('../../docs/data/m3gim.jsonld', import.meta.url), 'utf-8'))['@graph'];

/** The documents with at least one link row, the base of every view. */
export const documents = graph.filter(node => node['@type'] === 'rico:Record'
  && LINKS.some(key => list(node[key]).length > 0));

/** One entry per source row naming a place. */
export const places = documents.flatMap(record => list(record['rico:hasOrHadLocation'])
  .map(location => ({ record: record['@id'], name: location.name,
    city: location.name.split(',')[0].trim().toLowerCase(), role: location.role?.['@id'] ?? null })));

export const placesIn = city => places.filter(place => place.city === city.toLowerCase());
export const documentsIn = (city, role) => new Set(placesIn(city)
  .filter(place => role === undefined || place.role === role).map(place => place.record));
export const documentsWithPlaceRole = role => new Set(places
  .filter(place => place.role === role).map(place => place.record));

const documentsWhere = test => new Set(documents.filter(test).map(record => record['@id']));

/** Documents linking an entity of the type, for example `rico:Person`. */
export const documentsNaming = type => documentsWhere(record => NAMED.slice(0, 2)
  .some(key => list(record[key]).some(entry => entry['@type'] === type)));

/** Documents with the text in signature, title or a linked name. */
export const documentsContaining = text => documentsWhere(record => [
  record['rico:identifier'], record['rico:title'],
  ...NAMED.flatMap(key => list(record[key]).map(entry => entry.name)),
].some(value => String(value ?? '').toLowerCase().includes(text.toLowerCase())));
