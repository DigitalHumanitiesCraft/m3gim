import { el, clear } from '../utils/dom.js';
import { aggregatePlaceSankey } from './statistik-data.js';
import { CHART_COLORS, svgEl, bindSvgAction, appendAccessibleList, emptyState, setHighlighted } from './dashboard-shared.js';

const PIXELS_PER_STATEMENT = 0.72;
const NODE_GAP = 26;

const ROLE_INK = new Map([
  ['m3gim-vocab:contractPlace', CHART_COLORS[1]],
  ['m3gim-vocab:mentioned', CHART_COLORS[0]],
  ['m3gim-vocab:performancePlace', CHART_COLORS[2]],
  ['m3gim-vocab:performance', CHART_COLORS[3]],
]);

function roleInk(key) {
  return ROLE_INK.get(key) || 'var(--color-text-tertiary)';
}

function layout(model, width) {
  const stageX = [18, width / 2 - 9, width - 36];
  const laid = new Map();
  model.stages.forEach((stage, stageIndex) => {
    const sorted = [...stage.nodes].sort((a, b) => b.count - a.count || a.label.localeCompare(b.label, 'de'));
    let cursor = 12;
    for (const node of sorted) {
      const h = node.statementCount * PIXELS_PER_STATEMENT;
      laid.set(`${stage.stage}:${node.key.replace(`${stage.stage}:`, '')}`, { ...node, x: stageX[stageIndex], y: cursor, h, w: 18 });
      cursor += h + NODE_GAP;
    }
  });
  return laid;
}

export function renderSankey(host, context) {
  clear(host);
  const focus = context.config.focus || null;
  const model = aggregatePlaceSankey(context.store, context.cutIds, context.placeStatements, focus);
  if (!model.statementCount) {
    emptyState(host, 'Keine Ortsangaben für diese Auswahl.');
    if (focus) host.appendChild(el('button', { type: 'button', className: 'ui-action',
      onClick: () => context.onConfig({ focus: null }) }, 'Gesamten Fluss zeigen'));
    return { aggregates: [], destroy() { clear(host); } };
  }
  const width = 540;
  const height = 20 + Math.max(300, ...model.stages.map(stage => (
    model.statementCount * PIXELS_PER_STATEMENT + Math.max(0, stage.nodes.length - 1) * NODE_GAP
  )));
  const svg = svgEl('svg', { class: 'dashboard-svg dashboard-sankey', viewBox: `0 0 ${width} ${height}`,
    role: 'group', 'aria-label': `Sankey der Ortsaussagen. ${model.statementCount} Aussagen in ${model.recordIds.length} Dokumenten.` });
  const nodes = layout(model, width);
  const linkOffsets = new Map();
  // Order each edge by the opposite endpoint, so ribbons do not cross inside a node.
  const endpoint = (link, side) => nodes.get(`${link[side + 'Stage']}:${link[side].key}`);
  const links = model.links.sort((a, b) => endpoint(a, 'left').y - endpoint(b, 'left').y
    || endpoint(a, 'right').y - endpoint(b, 'right').y);
  for (const link of links) {
    const leftStage = link.leftStage;
    const rightStage = link.rightStage;
    const left = endpoint(link, 'left'), right = endpoint(link, 'right');
    const ink = roleInk((leftStage === 'role' ? link.left : link.right).key);
    const lk = `${leftStage}:${link.left.key}:out`, rk = `${rightStage}:${link.right.key}:in`;
    const lo = linkOffsets.get(lk) || 0, ro = linkOffsets.get(rk) || 0;
    const lh = link.statementCount * PIXELS_PER_STATEMENT;
    const rh = lh;
    linkOffsets.set(lk, lo + lh); linkOffsets.set(rk, ro + rh);
    const x0 = left.x + left.w, x1 = right.x, y0 = left.y + lo + lh / 2, y1 = right.y + ro + rh / 2;
    const path = svgEl('path', { class: 'dashboard-mark dashboard-sankey__link',
      d: `M${x0},${y0} C${(x0 + x1) / 2},${y0} ${(x0 + x1) / 2},${y1} ${x1},${y1}`,
      fill: 'none', stroke: ink, 'stroke-width': lh, opacity: 0.43 });
    setHighlighted(path, link, context.highlightedIds); bindSvgAction(path, link, context); svg.appendChild(path);
  }
  model.stages.forEach((stage, stageIndex) => {
    for (const item of stage.nodes) {
      const node = nodes.get(`${stage.stage}:${item.key.replace(`${stage.stage}:`, '')}`);
      if (!node) continue;
      const group = svgEl('g', { class: 'dashboard-mark dashboard-sankey__node' });
      group.append(svgEl('rect', { x: node.x, y: node.y, width: node.w, height: node.h,
        fill: stage.stage === 'role' ? roleInk(item.key.slice(5)) : 'var(--color-text-secondary)' }));
      const anchor = ['start', 'middle', 'end'][stageIndex];
      const tx = [node.x + node.w + 5, width / 2, node.x - 5][stageIndex];
      group.append(svgEl('text', { x: tx, y: node.y + node.h / 2 + 5,
        'text-anchor': anchor, class: 'dashboard-sankey__label' }, `${item.label[0].toLocaleUpperCase('de-AT')}${item.label.slice(1)} ${item.statementCount}`));
      setHighlighted(group, item, context.highlightedIds); bindSvgAction(group, item, context); svg.appendChild(group);
    }
  });
  host.appendChild(el('div', { className: 'dashboard-drawing' }, svg));
  const controls = el('div', { className: 'dashboard-local-focus' });
  if (focus) controls.appendChild(el('button', { type: 'button', className: 'ui-action', onClick: () => context.onConfig({ focus: null }) }, 'Gesamten Fluss zeigen'));
  else {
    const select = el('select', { className: 'ui-select dashboard-panel__select', 'aria-label': 'Sankey-Zweig für lokalen Fokus' });
    for (const node of model.stages.flatMap(stage => stage.nodes)) select.appendChild(el('option', { value: node.key }, node.label));
    controls.append(select, el('button', { type: 'button', className: 'ui-action', onClick: () => context.onConfig({ focus: select.value }) }, 'Zweig lokal fokussieren'));
  }
  host.appendChild(controls);
  const unit = model.statementCount === 1 ? 'Ortsangabe' : 'Ortsangaben';
  const overview = `${model.statementCount} ${unit}. Eine Nennung belegt weder Reise noch Auftritt.`;
  const aggregates = [...model.stages.flatMap(stage => stage.nodes), ...model.links, ...model.pathAggregates];
  appendAccessibleList(host, aggregates, context);
  return { aggregates, coverage: { overview }, destroy() { clear(host); } };
}
