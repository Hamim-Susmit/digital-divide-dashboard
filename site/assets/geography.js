'use strict';

// Geographic layer and the inset overview share the same state objects.
const map = L.map('gis', {zoomSnap: 0.1, minZoom: 1, maxZoom: 11, scrollWheelZoom: false});
map.attributionControl.addAttribution('Boundaries · PublicaMundi');
const layers = new Map();
function paint(state) {
  const active = selected.has(state);
  return {
    color: active ? '#dd5200' : '#506775', weight: active ? 3 : 0.8,
    fillColor: paths.get(state).getAttribute('fill'), fillOpacity: 0.95
  };
}
function describe(state) {
  return state.name + ' · ' + labels[metric] + ' ' + format(state.values[metric]);
}
L.geoJSON(snapshot.layer, {
  style: feature => paint(data[feature.id]),
  onEachFeature(feature, layer) {
    const state = data[feature.id];
    layers.set(state, layer);
    layer.bindTooltip(() => describe(state), {sticky:true});
    layer.on('click', () => {
      toggle(state);
      byId('hint').textContent = describe(state);
    });
  }
}).addTo(map);

layers.forEach((layer,state) => layer.getElement().setAttribute("data-state", state.code));
function refreshGeography() {
  layers.forEach((layer, state) => {
    layer.setStyle(paint(state));
    if (selected.has(state)) layer.bringToFront();
  });
  byId('count').textContent = selected.size ? selected.size + ' selected' : 'All 50 states';
  byId('zoom').disabled = !selected.size;
  byId('hint').textContent = 'Select states on the map or in the rankings to compare them.';
}
document.addEventListener('selectionchangegis', refreshGeography);
refreshGeography();

function extent(bounds) {
  map.fitBounds(bounds, {padding:[8,8], animate:false});
}
function home() { extent([[24.3,-125],[49.5,-66.7]]); }
function alaska() { extent([[51,-180],[72,-129]]); }
byId('home').onclick = home;
byId('ak').onclick = alaska;
byId('hi').onclick = () => extent([[18.8,-160.5],[22.5,-154.6]]);
byId('zoom').onclick = () => {
  if (selected.size === 1 && [...selected][0].code === 'AK') return alaska();
  const bounds = L.latLngBounds();
  selected.forEach(state => bounds.extend(layers.get(state).getBounds()));
  if (bounds.isValid()) extent(bounds);
};
home();
byId('overview').onclick = () => {
  const showInsets = !byId('gis').hidden;
  byId('gis').hidden = byId('tools').hidden = showInsets;
  byId('map').toggleAttribute('hidden', !showInsets);
  byId('overview').textContent = showInsets ? 'GIS map' : 'Inset overview';
  if (!showInsets) map.invalidateSize();
};
byId('export').onclick = () => {
  const features = snapshot.layer.features.filter(f => !selected.size || selected.has(data[f.id]));
  const file = new Blob([JSON.stringify({type:'FeatureCollection', features})],
                        {type:'application/geo+json'});
  const download = document.createElement('a');
  download.href = URL.createObjectURL(file);
  download.download = selected.size ? 'selected-states.geojson' : 'states.geojson';
  download.click();
  setTimeout(() => URL.revokeObjectURL(download.href), 30000);
};
