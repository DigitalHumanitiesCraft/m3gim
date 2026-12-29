/**
 * M³GIM Normalization Utilities
 * Shared name normalization and categorization logic, plus the diacritic-folding
 * text match every facet autocomplete uses.
 */

/* ------------------------------------------------------------------ */
/*  Diakritika-faltender Textabgleich der Facetten-Autovervollstaendigung */
/* ------------------------------------------------------------------ */

/**
 * Folded form of a single character. Umlauts and accents lose their combining
 * mark (NFD + strip), the Eszett becomes `ss`, so that a query typed without
 * German special characters still reaches "Böhm, Karl" or "Ančerl".
 * @param {string} ch
 * @returns {string} may be empty (a bare combining mark) or longer than one
 */
function foldChar(ch) {
  const lower = ch.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  return lower === 'ß' ? 'ss' : lower;
}

const UMLAUTS = Object.freeze({ ä: 'ae', ö: 'oe', ü: 'ue' });

/** The other German replacement form: an umlaut as two letters. */
function expandChar(ch) {
  return UMLAUTS[ch.toLowerCase()] || foldChar(ch);
}

/**
 * Folded form of a text, for comparison only.
 * @param {string} value
 * @param {(ch: string) => string} [fold]
 * @returns {string}
 */
export function foldText(value, fold = foldChar) {
  let out = '';
  for (const ch of String(value == null ? '' : value)) out += fold(ch);
  return out;
}

/**
 * Folded text plus, per folded character, the index of the source character it
 * came from. The map is what lets a match be marked in the original label.
 * @param {string} value
 * @returns {{folded: string, map: number[], chars: string[]}}
 */
function foldWithMap(value, fold) {
  const chars = [...String(value == null ? '' : value)];
  const map = [];
  let folded = '';
  chars.forEach((ch, i) => {
    const f = fold(ch);
    for (let k = 0; k < f.length; k += 1) map.push(i);
    folded += f;
  });
  return { folded, map, chars };
}

/** The query as its whitespace-separated words, each in both folded forms. */
function queryTerms(query) {
  return String(query == null ? '' : query).split(/\s+/).filter(Boolean)
    .map(word => [...new Set([foldText(word), foldText(word, expandChar)])])
    .filter(forms => forms[0]);
}

/**
 * One query against many texts. Both sides are compared in both folded forms,
 * so "Bohm", "Boehm" and "Böhm" reach each other.
 * @param {string} query
 * @returns {{empty: boolean, every: (text: string) => boolean,
 *   some: (text: string) => boolean}}
 */
export function textMatcher(query) {
  const terms = queryTerms(query);
  const test = text => {
    const hays = [foldText(text), foldText(text, expandChar)];
    return forms => forms.some(form => hays.some(hay => hay.includes(form)));
  };
  return {
    empty: terms.length === 0,
    every: text => terms.every(test(text)),
    some: text => terms.some(test(text)),
  };
}

/** Is the whole text the query, in one of the folded forms? */
export function equalsQuery(text, query) {
  return foldText(text) === foldText(query)
    || foldText(text, expandChar) === foldText(query, expandChar);
}

/**
 * Does every word of the query appear somewhere in the label? Word order is
 * irrelevant, so "herbert karajan" reaches "Karajan, Herbert von".
 * @param {string} label
 * @param {string} query  empty query matches everything
 * @returns {boolean}
 */
export function matchesQuery(label, query) {
  return textMatcher(query).every(label);
}

/**
 * The character ranges of the label that the query words cover, merged and in
 * reading order. Indices count characters of the label (code points), so a
 * surrogate pair stays one position.
 * @param {string} label
 * @param {string} query
 * @returns {Array<[number, number]>} half-open [start, end) ranges
 */
export function matchRanges(label, query) {
  const terms = queryTerms(query);
  if (terms.length === 0) return [];
  const spans = [];
  for (const fold of [foldChar, expandChar]) {
    const { folded, map, chars } = foldWithMap(label, fold);
    for (const term of terms.flat()) {
      let at = folded.indexOf(term);
      while (at !== -1) {
        const start = map[at];
        // The end is the source character after the last folded one; a folded
        // expansion ("ss" from one Eszett) must not cut the source character.
        const lastFolded = at + term.length - 1;
        const end = lastFolded < map.length ? map[lastFolded] + 1 : chars.length;
        if (start != null) spans.push([start, end]);
        at = folded.indexOf(term, at + 1);
      }
    }
  }
  spans.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const merged = [];
  for (const span of spans) {
    const last = merged[merged.length - 1];
    if (last && span[0] <= last[1]) last[1] = Math.max(last[1], span[1]);
    else merged.push([span[0], span[1]]);
  }
  return merged;
}
