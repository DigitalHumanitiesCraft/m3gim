/**
 * The one gate between recorded values and the reader view.
 *
 * Cataloguing notes, index notes, vocabulary labels and dates arrive in their
 * working form: archival identifiers inside an index note, a note that repeats
 * its own label, shorthand the cataloguing team uses for itself, lowercase
 * vocabulary tokens and ISO dates. Every view that prints such a value routes
 * it through this module, so what reaches the reader is decided here and not
 * case by case (acceptance reader, 2026-12-09). The dataset and every export
 * keep the recorded values unchanged.
 */

import { formatDate } from './date-parser.js';

/**
 * Notes that only record the cataloguing workflow: the row type of a mention,
 * a transcription marker or an open question. They say nothing to a reader
 * that the chip does not already say, and they stay in data and exports.
 * Compared after trimming and lowercasing.
 */
const WORKING_NOTES = new Set([
  'erwähnt', 'erwaehnt', 'aufführung', 'auffuehrung', 'sic!', 'sic', '???',
  'dokument', 'tippfehler übernommen',
]);

// Archival identifier with an optional folio reference, as the cataloguing
// team writes it into index notes ("UAKUG/NIM_004, Folio 16").
const ARCHIVAL_ID = /UAKUG\/NIM_\w+(?: \d\w*)?(?:,\s*Folio\s*[\w.]+)?/g;

/** A note as the reader sees it, or null when nothing readable remains. */
export function readerNote(value) {
  if (value == null) return null;
  let text = String(value).trim();
  // The recorded note sometimes carries its own label; the interface adds the
  // label once ("Anmerkung: Anmerkung: immer").
  while (/^anmerkung\s*:/i.test(text)) text = text.replace(/^anmerkung\s*:\s*/i, '');
  if (!text || WORKING_NOTES.has(text.toLocaleLowerCase('de-AT'))) return null;
  return text;
}

/** An index note without the archival identifiers the index uses as pointers. */
export function readerIndexNote(value) {
  if (value == null) return null;
  const text = String(value)
    .replace(ARCHIVAL_ID, '')
    .replace(/\(\s*([^()]*?)[\s:,;]*\)/g, (_, inner) => (inner.trim() ? `(${inner.trim()})` : ''))
    .replace(/\s*-{2,}\s*/g, ', ')
    .replace(/\s+([,;)])/g, '$1')
    .replace(/[\s,;:]+$/, '')
    .replace(/\s{2,}/g, ' ')
    .trim();
  return readerNote(text);
}

/** A vocabulary label in reading form: the recorded token with a capital. */
export function readerTerm(value) {
  const text = value == null ? '' : String(value).trim();
  return text ? text.charAt(0).toLocaleUpperCase('de-AT') + text.slice(1) : '';
}

/** An ISO calendar value as a German date; any other value passes unchanged. */
export function readerDate(value) {
  if (value == null || value === '') return '';
  const text = String(value).trim();
  return /^[+-]?\d{4}(?:-\d{2}){0,2}(?:T[\d:]+Z?)?$/.test(text)
    ? formatDate(text.replace(/^\+/, '').replace(/T.*$/, '')) || text
    : text;
}

/** A record signature without the fonds prefix, its sub-numbers dotted the way
 *  the Bestand table numbers a folio ("UAKUG/NIM_073 30_1" -> "NIM_073 30.1"). */
export function readerSignature(identifier) {
  if (!identifier) return '';
  const short = String(identifier).replace(/^UAKUG\//, '');
  const space = short.indexOf(' ');
  return space < 0 ? short : `${short.slice(0, space)} ${short.slice(space + 1).replace(/_/g, '.')}`;
}
