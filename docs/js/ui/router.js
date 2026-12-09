/**
 * M³GIM Router — Tab switching and URL hash state.
 * Info pages (about, projekt, impressum) are standalone HTML files.
 *
 * Hash-Grammatik `#<tab>[/<recordId>][?<query>]`. Der Query-Teil traegt den
 * geteilten Filter (filter-url.js) und wird abgetrennt, bevor der Pfad an `/`
 * aufgeteilt wird; die bestehenden Deep-Links auf einen Datensatz bleiben
 * dadurch unveraendert gueltig. Geschrieben wird mit replaceState, damit ein
 * Sliderschritt keinen History-Eintrag erzeugt.
 */

import { splitHash, buildHash, parseFilterQuery, viewParams, hasFilterQuery } from './filter-url.js';
import { getFilter, replaceFilter, addFacetValue, subscribe as subscribeFilter } from './filter-state.js';
import { initTabKeyboard, setRovingTabindex, initBarOverflowHint } from './tabs.js';

// Vollstaendiger Katalog -- alle Tabs bleiben im TAB_RENDERERS registriert,
// damit Hash-URLs und Code-Pfade nicht brechen.
const TABS = ['bestand', 'chronik', 'statistik', 'indizes', 'karte', 'netzwerk', 'korb'];
const ALL_VIEWS = [...TABS, 'archiv']; // 'archiv' als Legacy-Alias fuer alte Bookmarks/Hash-URLs

// Die Register der Indizes; sie besetzen dort den zweiten Pfadteil, den jeder
// andere Tab als Datensatz liest (E-226).
const INDEX_REGISTERS = ['personen', 'organisationen', 'orte', 'werke'];

const state = {
  activeTab: 'bestand',
  selectedRecord: null,
  indexRegister: INDEX_REGISTERS[0],
  preserveRecordFilter: false,
};
const savedViewParams = new Map();

let onTabChange = null;
let onRecordSelect = null;

export function initRouter({ onTab, onRecord } = {}) {
  onTabChange = onTab;
  onRecordSelect = onRecord;

  // Set up tab click handlers
  for (const tab of TABS) {
    const btn = document.querySelector(`[data-tab="${tab}"]`);
    if (btn) btn.addEventListener('click', () => switchTab(tab));
  }

  // Arrow/Home/End across the whole tablist; the groups are visual only.
  initTabKeyboard(document.querySelector('.tab-bar'), (tab) => switchTab(tab));
  initBarOverflowHint(document.querySelector('.topbar'));

  // Parse initial hash
  parseHash();
  applyState();
  emitIndexRegister();

  // Listen for hash changes (back/forward)
  window.addEventListener('hashchange', () => {
    parseHash();
    applyState();
    emitIndexRegister();
    emitViewParams();
  });

  // Der Schnitt gehoert in die Adresszeile: jede Filteraenderung schreibt den
  // Query-Teil nach, damit ein Befund zitierbar bleibt und den Reload
  // ueberlebt. Der Router ist die einzige Stelle, die in die Adresszeile
  // schreibt, also abonniert er selbst, statt sich von main.js rufen zu lassen.
  subscribeFilter(() => updateHash());
}

function switchTab(tab) {
  if (!ALL_VIEWS.includes(tab)) return;
  state.activeTab = tab;
  state.selectedRecord = null;
  state.preserveRecordFilter = false;
  updateHash();
  applyState();
}

export function selectRecord(recordId) {
  state.selectedRecord = recordId;
  updateHash();
  if (onRecordSelect) onRecordSelect(recordId);
}

export function navigateToView(tab, context = {}) {
  if (!ALL_VIEWS.includes(tab)) return;
  state.activeTab = tab;
  // A jump that names a record keeps it in the hash. Every record jump goes
  // through here so buildHash writes the query part; the sites that assigned
  // window.location.hash themselves dropped the shared filter silently
  // (user-story audit 2026-09-03).
  state.selectedRecord = context.recordId ? resolveRecordId(context.recordId) : null;
  state.preserveRecordFilter = Boolean(context.preserveFilter);
  // Ein Sprung in die Indizes nennt sein Register im Pfad; der Eintrag reist
  // als Navigationskontext und bleibt aus dem geteilten Filter heraus (E-226).
  if (tab === 'indizes' && INDEX_REGISTERS.includes(context.register)) {
    state.indexRegister = context.register;
  }
  updateHash();
  applyState();
  requestAnimationFrame(() => {
    window.dispatchEvent(new CustomEvent('m3gim:navigate', {
      detail: { tab, ...context },
    }));
  });
}

/**
 * Setzt eine Facette im geteilten Filter und wechselt in den Record-Tab, der
 * sie zeigt (Chronik, wenn sie aktiv ist, sonst Bestand).
 *
 * Der Schnitt wird hier direkt geschrieben, statt ihn als Detail eines
 * Navigations-Events an die Ansicht zu reichen: der Umweg lief ueber einen
 * eigenen Kanal, dessen Handler unter dem Schluessel `archiv` gesucht wurde,
 * den keine Ansicht je registriert hat, sodass die Facette aus den Indizes nie
 * ankam.
 *
 * `location` ist der Altname der Ortsfacette; die aufrufenden Ansichten nennen
 * ihn weiter.
 * @param {'person'|'location'|'ort'|'werk'|'institution'|'docType'} facet
 * @param {string|string[]} value
 */
export function applyArchivFilter(facet, value) {
  if (!facet || !value) return;
  addFacetValue(facet === 'location' ? 'ort' : facet, value);
  navigateToView(state.activeTab === 'chronik' ? 'chronik' : 'bestand');
}

export function getState() {
  return { ...state };
}

/** Patch presentation parameters through the router's sole address writer. */
export function setViewParams(patch) {
  const current = viewParams(splitHash(window.location.hash).query);
  const params = new URLSearchParams(current);
  for (const [key, value] of Object.entries(patch || {})) {
    if (value == null || value === '') params.delete(key);
    else params.set(key, String(value));
  }
  const extra = params.toString().replace(/\+/g, '%20');
  savedViewParams.set(state.activeTab, extra);
  const tail = state.activeTab === 'indizes' ? state.indexRegister : state.selectedRecord;
  const hash = buildHash(state.activeTab, tail, getFilter(), extra);
  if (window.location.hash !== hash) history.replaceState(null, '', hash);
}

// Instanzen trugen bis zur Namensraum-Dreiteilung (E-138) den Praefix
// `m3gim:`. Geteilte Links und Bookmarks aus der Zeit davor nennen ihn weiter;
// ohne Aufloesung oeffnet ein solcher Link die Anwendung und zeigt nichts an,
// ohne einen Fehler zu melden.
const LEGACY_ID_PREFIX = 'm3gim:';
const ID_PREFIX = 'm3gim-data:';

export function resolveRecordId(id) {
  if (typeof id !== 'string') return id;
  return id.startsWith(LEGACY_ID_PREFIX)
    ? ID_PREFIX + id.slice(LEGACY_ID_PREFIX.length)
    : id;
}

/**
 * Liest die Hash-Grammatik `#<tab>[/<recordId>][?<query>]` in den Router-State
 * und den geteilten Filter. Exportiert, damit die Grammatik ohne Browser
 * pruefbar ist; die Anwendung ruft sie nur ueber initRouter und hashchange.
 */
export function parseHash() {
  const { path, query } = splitHash(window.location.hash);
  state.preserveRecordFilter = new URLSearchParams(query).get('quellansicht') === '1';
  // Der Pfad wird vor dem Query gelesen: die Filteruebernahme dispatcht an die
  // Subscriber, und der Router schreibt aus dieser Subscription die Adresszeile
  // zurueck. Lief sie vor dem Pfad, schrieb sie den Datensatz des vorigen Hash
  // in den neuen (Projektleitung, 2026-09-04).
  if (path) {
    const parts = path.split('/');
    let t = parts[0];
    if (t === 'archiv') t = 'bestand'; // Legacy-Alias
    // Legacy-Alias: der Tab heisst jetzt 'karte'; alte mobilitaet/-atlas-Bookmarks
    // landen auf der Karte (der Atlas war der hier abgeloeste Vorgaenger).
    if (t === 'mobilitaet' || t === 'mobilitaets-atlas') t = 'karte';
    // Legacy-Alias: Verknuepfungen ist mit E-160 im Netzwerk aufgegangen. Der
    // Query-Teil traegt den geteilten Schnitt und ueberlebt die Umleitung, damit
    // ein geteilter Link denselben Befund oeffnet.
    if (t === 'verknuepfungen') t = 'netzwerk';
    if (TABS.includes(t)) state.activeTab = t;
    // Ein Hash ohne Datensatzteil nennt keinen offenen Datensatz. Ohne das
    // Loeschen blieb der vorige stehen, und applyState oeffnete ihn im neuen
    // Tab wieder. Der zweite Pfadteil ist bei den Indizes das Register, sonst
    // der Datensatz (E-226); ein unbekanntes Register laesst das bisherige
    // stehen.
    if (t === 'indizes') {
      const register = parts[1] ? decodeURIComponent(parts[1]) : '';
      if (INDEX_REGISTERS.includes(register)) state.indexRegister = register;
      state.selectedRecord = null;
    } else {
      state.selectedRecord = (parts[1] && ALL_VIEWS.includes(parts[0]))
        ? resolveRecordId(decodeURIComponent(parts[1]))
        : null;
    }
  }
  // Der Filter kommt aus der URL, bevor die Views rendern; ein geteilter Link
  // zeigt sonst kurz den vollen Bestand und springt dann.
  applyFilterFromQuery(query);
}

/**
 * Filter aus dem Query-Teil uebernehmen. Ein leerer Query loest den Filter
 * nicht auf: er heisst "dieser Link nennt keinen Schnitt", nicht "kein
 * Schnitt", und ein Tab-Wechsel darf den gesetzten Filter nicht wegwischen.
 */
function applyFilterFromQuery(query) {
  if (hasFilterQuery(query)) replaceFilter(parseFilterQuery(query), { history: false });
}

/** Setzt das Register der Indizes, schreibt es in die Adresszeile und meldet es
 *  der gezeichneten Ansicht. Seit E-230 ruft das Menue des Indizes-Tabs diese
 *  Funktion, das Register wird also ausserhalb der Ansicht gewaehlt. */
export function setIndexRegister(key) {
  if (!INDEX_REGISTERS.includes(key) || state.indexRegister === key) return;
  state.indexRegister = key;
  updateHash();
  emitIndexRegister();
}

/**
 * Meldet die Ansichtsparameter des Hash an die aktive Ansicht. Eine Ansicht
 * wird nur beim ersten Mal gezeichnet, sie liest ihren eigenen Parameter also
 * genau einmal; ein Hashwechsel im offenen Tab, etwa ein eingefuegter Link auf
 * einen Netzwerkknoten, erreichte sie ohne diesen Kanal nie. Der Filter hat
 * seinen eigenen Weg ueber applyFilterFromQuery und faehrt hier nicht mit.
 */
function emitViewParams() {
  const params = viewParams(splitHash(window.location.hash).query);
  window.dispatchEvent(new CustomEvent('m3gim:navigate', {
    detail: { tab: state.activeTab, viewParams: params },
  }));
}

/** Ein Hashwechsel muss das Register auch an eine bereits gezeichnete Ansicht
 *  melden; renderTab zeichnet einen Tab nur beim ersten Mal. */
function emitIndexRegister() {
  if (state.activeTab !== 'indizes') return;
  window.dispatchEvent(new CustomEvent('m3gim:navigate', {
    detail: { tab: 'indizes', register: state.indexRegister },
  }));
}

function updateHash() {
  // Der zweite Pfadteil traegt bei den Indizes das Register statt eines
  // Datensatzes.
  const tail = state.activeTab === 'indizes' ? state.indexRegister : state.selectedRecord;
  // A view parameter such as the selected Netzwerk node lives in the same query
  // as the shared filter. The rewrite keeps it while the tab stays the same and
  // drops it with the view it belongs to; without that, a hash naming both a
  // filter and a node lost the node before the view could read it.
  const { path, query } = splitHash(window.location.hash);
  const previousTab = path.split('/')[0];
  savedViewParams.set(previousTab, viewParams(query));
  let extra = previousTab === state.activeTab ? viewParams(query) : (savedViewParams.get(state.activeTab) || '');
  const params = new URLSearchParams(extra);
  if (state.activeTab === 'bestand' && state.selectedRecord && state.preserveRecordFilter) params.set('quellansicht', '1');
  else params.delete('quellansicht');
  extra = params.toString().replace(/\+/g, '%20');
  const newHash = buildHash(state.activeTab, tail, getFilter(), extra);
  if (window.location.hash !== newHash) {
    // A change of tab, register or record is a step the reader can return to
    // with the browser's back button; a filter or view-parameter change only
    // rewrites the current entry, so a slider drag leaves no trail. Before this
    // split every write replaced the entry and back left the application
    // (acceptance reader, 2026-11-18).
    const newPath = splitHash(newHash).path;
    // An address without a path is the bare start; filling it in must not add
    // an entry, or back would return to it and be rewritten forward again.
    if (path && newPath !== path) history.pushState(null, '', newHash);
    else history.replaceState(null, '', newHash);
  }
}

function applyState() {
  // Switch tab visibility + ARIA state
  for (const tab of TABS) {
    const section = document.getElementById(`tab-${tab}`);
    const btn = document.querySelector(`[data-tab="${tab}"]`);
    const isActive = tab === state.activeTab;
    if (section) section.classList.toggle('active', isActive);
    if (btn) {
      btn.classList.toggle('active', isActive);
      btn.setAttribute('aria-selected', String(isActive));
    }
  }

  // Roving tabindex follows the active tab, in DOM order rather than TABS
  // order: the bar is grouped, so the two orders differ.
  const buttons = [...document.querySelectorAll('.tab-bar [role="tab"]')];
  const activeIndex = buttons.findIndex(b => b.dataset.tab === state.activeTab);
  if (activeIndex >= 0) setRovingTabindex(buttons, activeIndex);

  if (onTabChange) onTabChange(state.activeTab);
  window.dispatchEvent(new CustomEvent('m3gim:view-change', { detail: { tab: state.activeTab } }));
  if (state.selectedRecord && onRecordSelect) onRecordSelect(state.selectedRecord);
}
