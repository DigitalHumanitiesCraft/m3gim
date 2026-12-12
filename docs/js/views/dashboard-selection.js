import { el } from '../utils/dom.js';
import { createSelectionDetail } from '../ui/selection-detail.js';
import { detailDisclosure } from '../ui/detail-disclosure.js';
import { getFilter, setFilter } from '../ui/filter-state.js';
import { navigateToView } from '../ui/router.js';
import { isInKorb, toggleKorb } from '../ui/basket.js';
import { formatDate } from '../utils/date-parser.js';
import { formatSignatur, roleLabel } from '../utils/format.js';
import { aggregateExportRows } from './statistik-data.js';
import { downloadCsv, downloadJson, unitLabel } from './dashboard-shared.js';

const WITNESS_KINDS = Object.freeze({
  record: 'Dokument', doctype: 'Dokumenttyp', 'document-type': 'Dokumenttyp',
  work: 'Werkangabe', composer: 'Komponistenangabe', 'work-composer': 'Werk und Komponist',
  person: 'Personenangabe', institution: 'Institutionsangabe', agent: 'Akteursangabe',
  'agent-role': 'Akteur und Rolle', 'place-statement': 'Ortsaussage', place: 'Ortsangabe',
  placerole: 'Ortsrolle', 'primary-anchor': 'Dokumentdatum', time: 'Zeitangabe',
  stagepart: 'Bühnenrolle', 'performance-part': 'Werk und Bühnenrolle',
  'set-membership': 'Mengenzugehörigkeit', annotation: 'Datierte Aussage',
});

function witnessKind(item) {
  if (item.kind === 'place-statement' && item.roleLabel) {
    return item.roleLabel[0].toLocaleUpperCase('de-AT') + item.roleLabel.slice(1);
  }
  const side = item.filterSide === 'A' || item.filterSide === 'B' ? `${item.filterSide} – ` : '';
  return side + (WITNESS_KINDS[item.kind] || WITNESS_KINDS[item.sourceRef?.kind]
    || WITNESS_KINDS[item.dimension] || 'Beleg');
}

function witnessText(store, item) {
  if (item.kind === 'place-statement' && item.roleLabel) {
    return [item.place || item.label, formatDate(item.date)].filter(Boolean).join(', ');
  }
  const main = item.label || item.value || item.originalValue || 'Ohne Anzeigeform';
  const role = item.roleLabel || (item.role ? roleLabel(store, item.role) : '');
  const details = [role, item.anchorDate || item.date,
    item.association === 'derived-single-work' ? 'aus genau einem Werk im Dokument abgeleitet' : null,
    item.association === 'unassigned' ? 'keinem Werk zugeordnet' : null]
    .filter(value => value && !String(main).includes(String(value)));
  return details.length ? `${main} (${details.join(', ')})` : main;
}

function witnessSource(item) {
  return item.source || item.sourceRef || null;
}

function witnessList(store, items, emptyLabel, selectedLabel) {
  if (!items.length) return el('p', { className: 'dashboard-selection__empty-evidence' }, emptyLabel);
  const list = el('ul', { className: 'dashboard-selection__witnesses' });
  for (const item of items) {
    const record = store.records.get(item.recordId);
    const source = witnessSource(item);
    const hasOriginal = !!(source?.sheet && source?.row != null);
    const value = witnessText(store, item);
    const samePlace = item.kind === 'place-statement' && value === selectedLabel;
    list.appendChild(el('li', {},
      el('span', { className: 'dashboard-selection__witness-kind' }, witnessKind(item)),
      samePlace ? null : el('span', {}, value),
      el('button', { type: 'button', className: 'ui-action', onClick: () => navigateToView('bestand', {
        recordId: item.recordId, preserveFilter: true,
      }) }, record ? formatSignatur(record['rico:identifier']) : 'Dokument ohne Signatur'),
      el('span', { className: 'dashboard-selection__source-state' },
        hasOriginal ? `${source.sheet}, Zeile ${source.row}` : 'Originalstelle nicht erfasst',
        item.recordedRole === 'Aufführung' && !item.role ? ', Wortlaut der Rolle „Aufführung“' : null)));
  }
  return list;
}

function selectionWitnesses(store, items, mark) {
  const list = witnessList(store, items, 'Keine Belege vorhanden.', mark?.label);
  if (mark?.stage !== 'place') return list;
  const counts = new Map();
  for (const item of items) {
    const role = witnessKind(item);
    counts.set(role, (counts.get(role) || 0) + 1);
  }
  if (counts.size < 2) return list;
  const note = el('p', { className: 'dashboard-note', 'aria-live': 'polite' });
  const meanings = new Map([
    ['Aufführungsort', 'Ort ohne eigenes Datum. Ein Auftritt bleibt zu prüfen.'],
    ['Aufführung', 'Ort und Datum in einer Zeile. Auch eine Anfrage kann so erfasst sein.'],
    ['Vertragsort', 'Die Ortsrolle allein belegt keine Vertragserfüllung.'],
  ]);
  const select = el('select', { className: 'dashboard-panel__select', 'aria-label': 'Belege nach Ortsrolle',
    onChange: () => {
      note.textContent = meanings.get(select.value) || '';
      list.classList.toggle('dashboard-selection__witnesses--one-role', Boolean(select.value));
      items.forEach((item, index) => {
        list.children[index].hidden = Boolean(select.value && witnessKind(item) !== select.value);
      });
    } }, el('option', { value: '' }, 'Alle Ortsrollen'),
    ...[...counts].sort((a, b) => b[1] - a[1]).map(([role, count]) =>
      el('option', { value: role }, `${role} (${count})`)));
  return el('div', {}, select,
    el('p', { className: 'dashboard-note' }, 'Die Rolle grenzt nur die Liste ein. Der Export umfasst die ganze Auswahl.'),
    note, list);
}

function mergeMarks(marks) {
  const recordIds = [...new Set(marks.flatMap(mark => mark.recordIds || []))].sort();
  const witnessMap = new Map();
  for (const item of marks.flatMap(mark => mark.witnesses || [])) {
    const key = item.kind === 'place-statement' ? item.key : JSON.stringify([item.id || item.witnessId || item.nodeId || item.key || '',
      item.kind || item.dimension || '', item.recordId || '', item.sourceKey || '',
      item.source?.sheet || '', item.source?.row || '', item.source?.datenpunkt || '']);
    if (!witnessMap.has(key)) witnessMap.set(key, item);
  }
  const sourceMap = new Map();
  const directSources = marks.flatMap(mark => mark.sourceRefs || []);
  const witnessSources = [...witnessMap.values()].filter(item => item.source)
    .map(item => ({ ...item.source, recordId: item.recordId }));
  for (const source of [...directSources, ...witnessSources]) {
    const key = JSON.stringify([source?.recordId || '', source?.sheet || '', source?.row || '', source?.datenpunkt || '']);
    if (!sourceMap.has(key)) sourceMap.set(key, source);
  }
  return { recordIds, witnesses: [...witnessMap.values()], sourceRefs: [...sourceMap.values()] };
}

function markIdentity(mark) {
  return JSON.stringify([
    mark.key || '', mark.descriptor || null, mark.dimensions || null,
    [...new Set(mark.recordIds || [])].sort(),
  ]);
}

export function createDashboardSelection({ host, store, fingerprint, getFilterWitnesses, getReference, onHighlight }) {
  let marks = [];
  let lastTrigger = null;
  let lastPanel = null;
  let anchor = null;
  // A side column changes both the panel grid and the SVG's pixel scale.
  function restorePlace() {
    if (!anchor?.node.isConnected) return;
    const { node, body, top } = anchor;
    body.scrollTop += node.getBoundingClientRect().top - top;
    node.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  }
  // The modal covers the other panel. Keep the union while the reader picks the next mark.
  const resume = el('button', { type: 'button', className: 'ui-action', onClick: render },
    'Zur Auswahl zurück');
  const pending = el('span', { className: 'dashboard-selection__pending' },
    'Weitere Markierung wählen. ', resume);
  function extend() {
    detail.close({ notify: false });
    host.querySelector('.dashboard-presets').appendChild(pending);
  }
  const detail = createSelectionDetail({ host, onClose() {
    marks = [];
    onHighlight(new Set());
    anchor?.svg.style.removeProperty('max-width');
    restorePlace();
    anchor = null;
  } });

  function render() {
    pending.remove();
    const merged = mergeMarks(marks);
    const content = el('div', { className: 'dashboard-selection' });
    const actions = el('div', { className: 'dashboard-selection__actions' });
    actions.append(
      el('button', { type: 'button', className: 'ui-action', onClick: applySelection }, 'Auswahl als Filter anwenden'),
      el('button', { type: 'button', className: 'ui-action', onClick: addToBasket }, 'Dokumente zum Korb hinzufügen'),
      el('button', { type: 'button', className: 'ui-action', onClick: downloadSelectionCsv }, 'Auswahl CSV'),
      el('button', { type: 'button', className: 'ui-action', onClick: () => downloadSelectionSources(merged) }, 'Quellen JSON'));
    actions.appendChild(el('button', { type: 'button', className: 'ui-action dashboard-selection__extend',
      onClick: extend }, 'Auswahl erweitern'));
    content.appendChild(actions);
    if (marks.length > 1) {
      content.appendChild(el('p', { className: 'dashboard-selection__union' },
        `ODER-Auswahl aus ${marks.length} Markierungen`));
      const chips = el('ul', { className: 'dashboard-selection__marks' });
      marks.forEach((mark, index) => {
        const label = mark.stage === 'place'
          ? `${mark.label} (${mark.unit === 'documents' ? 'Ortskarte' : 'Ortsrollen'})` : mark.label;
        chips.appendChild(el('li', {}, el('span', {}, label), el('button', { type: 'button', className: 'ui-action',
          'aria-label': `${label} aus der Auswahl entfernen`, onClick: () => remove(index) }, '×')));
      });
      content.appendChild(chips);
    }
    content.appendChild(el('p', { className: 'dashboard-selection__evidence' },
      merged.witnesses.length === merged.sourceRefs.length
        ? `${merged.witnesses.length} ${merged.witnesses.length === 1 ? 'Beleg' : 'Belege'}`
        : `${merged.witnesses.length} ${merged.witnesses.length === 1 ? 'Beleg' : 'Belege'}, ${merged.sourceRefs.length} ${merged.sourceRefs.length === 1 ? 'Quellenstelle' : 'Quellenstellen'}`));
    const bindings = new Set(marks.map(mark => mark.dimensions?.binding));
    const associations = new Set(merged.witnesses.map(item => item.association));
    if (bindings.has('co-mention')) content.appendChild(el('p', { className: 'dashboard-note' },
      'Die ausgewählten Angaben stehen im selben Dokument. Ihr Zusammenhang bleibt quellenabhängig.'));
    if (bindings.has('derived') || associations.has('derived-single-work')) {
      content.appendChild(el('p', { className: 'dashboard-note' },
        'Enthält abgeleitete Zuordnungen. Ihre Grundlage steht in den Belegen für diese Auswahl.'));
    }
    if (associations.has('unassigned')) content.appendChild(el('p', { className: 'dashboard-note' },
      'Enthält Bühnenrollen ohne gesicherte Werkzuordnung.'));
    const queryWitnesses = filterEvidence();
    if (queryWitnesses.length) content.appendChild(detailDisclosure(
      `Warum passen diese Dokumente zum Filter? (${queryWitnesses.length})`,
      witnessList(store, queryWitnesses, 'Keine Trefferbelege vorhanden.')));
    if (merged.witnesses.length) {
      content.appendChild(detailDisclosure('Belege für diese Auswahl',
        selectionWitnesses(store, merged.witnesses, marks.length === 1 ? marks[0] : null)));
    }
    const list = el('ul', { className: 'dashboard-selection__records' });
    for (const id of merged.recordIds) {
      const record = store.records.get(id);
      const open = el('button', { type: 'button', className: 'ui-action', dataset: { recordId: id }, onClick: () => navigateToView('bestand', {
        recordId: id, preserveFilter: true,
      }) }, record ? `${formatSignatur(record['rico:identifier'])} – ${record['rico:title'] || '(ohne Titel)'}` : 'Dokument ohne Signatur');
      list.appendChild(el('li', {}, open));
    }
    const count = merged.recordIds.length;
    const documents = `${count} ${unitLabel('documents', count)}`;
    content.appendChild(detailDisclosure('Quellen ansehen', list));
    if (lastTrigger?.matches('.dashboard-sankey__node') && host.clientWidth >= 900) {
      const svg = lastTrigger.ownerSVGElement;
      if (anchor?.svg !== svg) {
        anchor?.svg.style.removeProperty('max-width');
        svg.style.maxWidth = `${svg.getBoundingClientRect().width}px`;
      }
      anchor = { svg, node: lastTrigger, body: lastTrigger.closest('.dashboard-panel__body'),
        top: lastTrigger.getBoundingClientRect().top };
    } else {
      anchor?.svg.style.removeProperty('max-width');
      anchor = null;
    }
    detail.open({ title: marks.length === 1 ? marks[0].label : 'Kombinierte Belegauswahl',
      subtitle: documents,
      content, trigger: lastTrigger });
    onHighlight(new Set(merged.recordIds));
    restorePlace();
  }

  function replace(mark, trigger) {
    if (pending.isConnected) return add(mark, trigger);
    marks = [mark]; lastTrigger = trigger || lastTrigger;
    lastPanel = trigger?.closest?.('.dashboard-panel') || lastPanel;
    render();
  }

  function add(mark, trigger) {
    const identity = markIdentity(mark);
    if (!marks.some(item => markIdentity(item) === identity)) marks = [...marks, mark];
    lastTrigger = trigger || lastTrigger;
    lastPanel = trigger?.closest?.('.dashboard-panel') || lastPanel;
    render();
  }

  function remove(index) {
    marks = marks.filter((_, itemIndex) => index !== itemIndex);
    if (marks.length) render(); else detail.close();
  }

  function applySelection() {
    const merged = mergeMarks(marks);
    const semantic = marks.length === 1 && marks[0].descriptor?.type === 'set-membership'
      ? marks[0].descriptor : { type: 'records', ids: merged.recordIds };
    const current = getFilter();
    const retained = (current.predicates || []).filter(predicate => !['records', 'set-membership'].includes(predicate.type));
    setFilter({ predicates: [...retained, semantic] });
  }

  function addToBasket() {
    const merged = mergeMarks(marks);
    for (const id of merged.recordIds) if (!isInKorb(id)) toggleKorb(id);
  }

  function filterEvidence() {
    const rows = marks.flatMap(getFilterWitnesses);
    return [...new Map(rows.map(row => [JSON.stringify([row.filterSide, row.id]), row])).values()];
  }

  function downloadSelectionCsv() {
    downloadCsv('m3gim-dashboard-auswahl.csv', aggregateExportRows(marks, {
      filter: getFilter(), fingerprint, getFilterWitnesses, reference: getReference?.() || null,
    }));
  }

  function downloadSelectionSources(merged) {
    downloadJson('m3gim-dashboard-quellen.json', {
      dataset: fingerprint, filter: getFilter(), reference: getReference?.() || null,
      marks: marks.map(mark => ({ key: mark.key, label: mark.label,
        unit: mark.unit, count: mark.count, denominator: mark.denominator, recordIds: mark.recordIds,
        descriptor: mark.descriptor || null, dimensions: mark.dimensions || null,
        comparisonSide: mark.comparisonSide || null, referenceFilter: mark.referenceFilter || null,
        denominatorA: mark.denominatorA ?? null, denominatorB: mark.denominatorB ?? null,
        witnesses: mark.witnesses || [], sourceRefs: mark.sourceRefs || [],
      })),
      selectionWitnesses: merged.witnesses, filterWitnesses: filterEvidence(),
      recordIds: merged.recordIds,
    });
  }

  return { replace, add, retarget(trigger) {
    if (!marks.length || trigger !== lastPanel) return;
    lastTrigger = trigger; detail.setFocusTarget?.(trigger);
  },
    close: () => detail.close(), clear() { pending.remove(); marks = []; detail.close(); onHighlight(new Set()); },
    destroy: () => detail.destroy(), get recordIds() { return new Set(mergeMarks(marks).recordIds); } };
}
