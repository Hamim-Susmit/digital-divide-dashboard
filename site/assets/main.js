'use strict';
const {labels, data, topology} = snapshot;
const byId = id => document.getElementById(id);
const states = Object.values(data);
const selected = new Set();
const paths = new Map();
let metric = 0;
let ascending = true;

function format(value, index = metric) {
  return index === 1 ? '$' + value.toLocaleString('en-US') : value.toFixed(2) + '%';
}

// Decode delta-encoded, preprojected TopoJSON arcs once.
const {scale, translate} = topology.transform;
const arcs = topology.arcs.map(arc => {
  let x = 0, y = 0;
  return arc.map(([dx, dy]) => [
    ((x += dx) * scale[0] + translate[0]).toFixed(2),
    ((y += dy) * scale[1] + translate[1]).toFixed(2)
  ].join(','));
});
function ring(ids) {
  return 'M' + ids.flatMap(i => i < 0 ? arcs[~i].slice().reverse() : arcs[i]).join('L') + 'Z';
}
for (const shape of topology.objects.states.geometries) {
  const state = data[shape.id];
  if (!state) continue;
  const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  const rings = shape.type === 'Polygon' ? shape.arcs : shape.arcs.flat();
  path.setAttribute('d', rings.map(ring).join(''));
  path.setAttribute('fill-rule', 'evenodd');
  path.id = state.code;
  path.onclick = () => toggle(state);
  path.onmouseenter = () => {
    byId('hint').textContent = state.name + ' · ' + format(state.values[metric]);
  };
  const hint = byId('hint').textContent;
  path.onmouseleave = () => byId('hint').textContent = hint;
  paths.set(state, path);
  byId('map').append(path);
}

function toggle(state) {
  if (selected.has(state)) selected.delete(state);
  else selected.add(state);
  renderSelection();
}
function renderSelection() {
  document.dispatchEvent(new Event("selectionchangegis"));
  paths.forEach((path, state) => path.classList.toggle('active', selected.has(state)));
  for (const button of byId('list').querySelectorAll('button')) {
    button.setAttribute('aria-pressed', selected.has(button.state));
  }
  const rows = [...selected];
  renderProfiles(rows);
  const container = byId('compare');
  if (!rows.length) {
    container.textContent = 'Choose one or more states to see all indicators side by side.';
    return;
  }
  const table = document.createElement('table');
  function addRow(items, active, header) {
    const row = table.insertRow();
    if (active) row.className = 'current';
    items.forEach((item, i) => {
      const cell = document.createElement(header || !i ? 'th' : 'td');
      cell.textContent = item;
      row.append(cell);
    });
  }
  addRow(['Indicator', ...rows.map(s => s.name)], false, true);
  labels.forEach((label, i) => addRow([label, ...rows.map(s => format(s.values[i], i))], i === metric));
  container.replaceChildren(table);
}

function render() {
  const value = state => state.values[metric];
  const sorted = states.slice().sort((a,b) => value(b) - value(a));
  const high = value(sorted[0]), low = value(sorted.at(-1));
  const median = (value(sorted[24]) + value(sorted[25])) / 2;
  const gap = metric === 1 ? format(high-low) : (high-low).toFixed(2) + ' pp';
  byId('stats').replaceChildren();
  for (const [name, result] of [['Lowest · ' + sorted.at(-1).name, format(low)],
    ['State median', format(median)], ['Highest · ' + sorted[0].name, format(high)], ['Range', gap]]) {
    const block = document.createElement('div');
    const number = document.createElement('strong');
    number.textContent = result;
    block.append(name, number);
    byId('stats').append(block);
  }
  paths.forEach((path, state) => {
    const t = (value(state)-low)/(high-low || 1);
    path.setAttribute('fill', 'rgb(' + [217*(1-t),241-140*t,236-132*t].join(',') + ')');
  });
  byId('legend').replaceChildren(format(low), document.createElement('i'), format(high));
  const query = byId('search').value.trim().toLowerCase();
  const list = byId('list');
  list.replaceChildren();
  const order = ascending ? sorted.slice().reverse() : sorted;
  for (const state of order) {
    if (!state.name.toLowerCase().includes(query) && state.code.toLowerCase() !== query) continue;
    const button = document.createElement('button');
    const rank = sorted.findIndex(s => value(s) === value(state)) + 1;
    const number = document.createElement('b');
    number.textContent = format(value(state));
    button.append(rank + '. ' + state.name, number);
    button.state = state;
    button.onclick = () => toggle(state);
    list.append(button);
  }
  if (!list.children.length) list.textContent = 'No matching states';
  list.scrollTop = 0;
  renderSelection();
}
labels.forEach(label => byId('metric').add(new Option(label)));
byId('metric').onchange = event => { metric = event.target.selectedIndex; render(); };
byId('search').oninput = render;
byId('order').onclick = () => {
  ascending = !ascending;
  byId('order').textContent = ascending ? 'Lowest first' : 'Highest first';
  render();
};
byId('clear').onclick = () => { selected.clear(); renderSelection(); };
render();

// Each axis spans the observed range of one indicator across all 50 states.
function renderProfiles(rows) {
  const box = byId('profiles');
  box.replaceChildren();
  if (rows.length < 2) return;
  if (rows.length > 6) {
    box.textContent = 'Select up to six states for the chart. All selections appear in the table.';
    return;
  }
  const caption = document.createElement('p');
  caption.textContent = 'Each axis runs from the lowest state value (bottom) to the highest (top). See the table for exact values.';
  const chart = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  chart.setAttribute('viewBox', '0 0 780 220');
  chart.setAttribute('aria-label', 'Relative state profiles across five indicators');
  const axes = [0, 1, 2, 3, 4];
  const titles = ['Broadband', 'Income', 'Poverty', 'Bachelor’s or higher', 'Smartphone only'];
  const x = i => 78 + i * 156;
  function draw(tag, attributes) {
    const el = document.createElementNS(chart.namespaceURI, tag);
    for (const [key, value] of Object.entries(attributes)) el.setAttribute(key, value);
    chart.append(el);
    return el;
  }
  const ranges = axes.map(i => {
    const values = states.map(s => s.values[i]);
    draw('line', {x1:x(i), x2:x(i), y1:12, y2:182, stroke:'#9fb3bc'});
    draw('text', {x:x(i), y:207, 'text-anchor':'middle', 'font-size':14}).textContent = titles[i];
    return [Math.min(...values), Math.max(...values)];
  });
  const key = document.createElement('div');
  rows.forEach((state, n) => {
    const color = ['#006568','#ba4612','#5844ac','#1765a3','#972659','#76620a'][n];
    const points = axes.map(i => {
      const [low, high] = ranges[i];
      return [x(i), 182 - 170 * (state.values[i] - low) / (high - low || 1)].join(',');
    });
    draw('polyline', {points:points.join(' '), fill:'none', stroke:color, 'stroke-width':3});
    const entry = document.createElement('b');
    entry.style.color = color;
    entry.textContent = state.name;
    key.append(entry);
  });
  box.append(caption, key, chart);
}
