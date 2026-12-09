/**
 * M³GIM Date Parsing Utilities
 */

// Uncertainty qualifier the source prepends to a date value.
const QUALIFIER = /^(circa|vor|nach|ab|seit)(?::|\s+)/i;

/**
 * Split the qualifier from the date value; the Datierung carries it as its own field.
 * @param {?string} dateStr
 * @returns {{qualifier: ?string, value: ?string}}
 */
export function splitQualifier(dateStr) {
  if (!dateStr) return { qualifier: null, value: dateStr == null ? null : dateStr };
  const s = String(dateStr);
  const m = s.match(QUALIFIER);
  if (!m) return { qualifier: null, value: s };
  return { qualifier: m[1], value: s.slice(m[0].length) };
}

/**
 * Earliest year a value of this collection can plausibly name. The project
 * frame is singers of the nineteenth and twentieth centuries
 * (knowledge/specification.md, Project), and the earliest recorded value that
 * holds up is a mention of 1872. A year before it, or after today, is a typing
 * error in the source, such as 1055 on NIM_011 7, an invoice of 1952/53. The value stays
 * as recorded; the views route it to "Datierung prüfen" instead of placing it
 * on a time axis or into the time filter (acceptance reader, 2026-12-09).
 */
export const PLAUSIBLE_YEAR_MIN = 1800;

/** Whether a year can stand on the time axis of this collection. */
export function isPlausibleYear(year) {
  return Number.isInteger(year) && year >= PLAUSIBLE_YEAR_MIN && year <= new Date().getFullYear();
}

/** Extract the first year (4-digit number) from a date string. */
export function extractYear(dateStr) {
  if (!dateStr) return null;
  const s = String(dateStr);
  // Handle date ranges: take the start part before "/"
  const part = s.includes('/') ? s.split('/')[0] : s;
  const match = part.match(/(\d{4})/);
  return match ? parseInt(match[1], 10) : null;
}

// Full month names (Austrian form with Jaenner), no abbreviations
// -- project lead decision 2026-09-01.
const MONATE = ['J\u00e4nner', 'Februar', 'M\u00e4rz', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'];

/** Format a single ISO date (YYYY, YYYY-MM, YYYY-MM-DD) to human-readable German. */
function humanDate(iso) {
  if (!iso) return '';
  if (/^\d{4}$/.test(iso)) return iso;
  // Month-precise source values (1956-10) carry real precision, not a
  // truncated day date -- show as "Oktober 1956", not raw.
  const ym = iso.match(/^(\d{4})-(\d{2})$/);
  // A month outside 1 to 12 is a source error; the value stays as recorded
  // instead of reading "undefined 1959".
  if (ym) return MONATE[parseInt(ym[2], 10) - 1] ? `${MONATE[parseInt(ym[2], 10) - 1]} ${ym[1]}` : iso;
  const m = iso.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (!m) return iso;
  const [, y, mm, dd] = m;
  const day = parseInt(dd, 10);
  const mon = MONATE[parseInt(mm, 10) - 1];
  if (!mon) return iso;
  return `${day}.\u2009${mon} ${y}`;
}

/** Check if a date is the first day of a month. */
function isMonthStart(iso) { return /^\d{4}-\d{2}-01$/.test(iso); }

/** Check if a date is the last day of its month. */
function isMonthEnd(iso) {
  const m = iso.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (!m) return false;
  const lastDay = new Date(+m[1], +m[2], 0).getDate();
  return +m[3] === lastDay;
}

/** Format a date string for display (strip time artifacts, show range). */
export function formatDate(dateStr) {
  if (!dateStr) return '';
  let s = String(dateStr);
  // Strip time portion (Excel artifacts like " 00:00:00")
  s = s.replace(/\s+\d{2}:\d{2}:\d{2}$/, '');
  // Single date
  if (!s.includes('/')) return humanDate(s.trim());
  // Range
  const [start, end] = s.split('/');
  const st = start.trim();
  const en = end.trim();
  const stM = st.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  const enM = en.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (!stM || !enM) return `${humanDate(st)} \u2013 ${humanDate(en)}`;
  const [, y1, m1, d1] = stM;
  const [, y2, m2, d2] = enM;
  // Full-year same year (1999-01-01/1999-12-31) → "1999"
  if (y1 === y2 && m1 === '01' && d1 === '01' && m2 === '12' && d2 === '31') return y1;
  // Multi-year full ranges (1950-01-01/1960-12-31) → "1950 – 1960"
  if (m1 === '01' && d1 === '01' && m2 === '12' && d2 === '31') return `${y1} \u2013 ${y2}`;
  // Full-month same month (1955-05-01/1955-05-31) → "Mai 1955"
  if (y1 === y2 && m1 === m2 && isMonthStart(st) && isMonthEnd(en)) return `${MONATE[+m1 - 1]} ${y1}`;
  // Same month+year (1958-04-06/1958-04-12) → "6. – 12. April 1958"
  if (y1 === y2 && m1 === m2) return `${+d1}. \u2013 ${+d2}.\u2009${MONATE[+m1 - 1]} ${y1}`;
  // Full-month different months (1959-12-01/1961-02-28) → "Dezember 1959 – Februar 1961"
  if (isMonthStart(st) && isMonthEnd(en)) return `${MONATE[+m1 - 1]} ${y1} \u2013 ${MONATE[+m2 - 1]} ${y2}`;
  // Fallback: full human dates
  return `${humanDate(st)} \u2013 ${humanDate(en)}`;
}
