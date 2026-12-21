'use strict';
const $ = id => document.getElementById(id);
const count = n => Number(n).toLocaleString('en-US');
const pct = n => Number(n).toFixed(2) + '%';
const pp = n => Number(n).toFixed(2) + ' pp';
const palette = ['#fee3bc','#f6b26c','#e88858','#45a59e','#00675f'];
const layers = {
  rate: ['Broadband subscriptions', [75,80,85,90], pct],
  gap: ['Households without broadband', [500,2000,5000,15000], count],
  offline_pct: ['No internet access', [5,10,15,20], pct],
  cell_pct: ['Cellular-only subscription', [5,10,15,20], pct],
  moe: ['Approximate 90% margin', [1,2,3,5], pp],
  change: ['Change since 2018–2022', [0,2,4,6], pp],
  cluster: ['Adoption clusters', [], String],
  income: ['Median household income', [45000,60000,75000,90000], v => '$'+count(v)],
  poverty: ['Poverty rate', [8,12,16,20], pct],
  college: ['Bachelor’s or higher', [15,20,30,40], pct],
  device_gap: ['No computer', [3,6,9,12], pct],
  low_income_rate: ['Broadband below $20k', [50,60,70,80], pct],
  rural_share: ['Rural population share', [20,40,60,80], pct],
  priority: ['Balanced priority', [40,60,75,90], n=>Number(n).toFixed(1)],
  equity: ['Rate-first priority', [40,60,75,90], n=>Number(n).toFixed(1)],
  reach: ['Count-first priority', [40,60,75,90], n=>Number(n).toFixed(1)]
};
const scenarios = ['priority','equity','reach'];
const historical = new Set(['rate','gap','offline_pct','cell_pct','moe','change']);
const signals = {'Low':'#ba421e','High':'#00675f','No signal':'#cfdae2','Untested':'#88868d'};
const map = L.map('map',{preferCanvas:true,zoomSnap:0.1,minZoom:1,maxZoom:12,scrollWheelZoom:false});
map.attributionControl.addAttribution('US Census Bureau');
let features, filtered, layer, chosen, descending = false;
const year = () => $('year').value;
const metric = () => $('metric').value;
const nameOf = p => p.county+', '+p.state;
const value = (p,k=metric()) => k==='change' ? p[year()].rate-p['2022'].rate :
  historical.has(k) ? p[year()][k] : p[k];
const fmt = (p,k=metric()) => value(p,k)==='' ? 'Unavailable' : layers[k][2](value(p,k));
function color(p) {
  const v = value(p);
  if (v==='') return '#88868d';
  if (metric()==='cluster') return signals[v];
  return palette[layers[metric()][1].filter(x=>+v>=x).length];
}
function fit() {
  if (!$('state').value) map.fitBounds([[24,-125],[50,-66]],{animate:false});
  else if ($('state').value==='AK') map.fitBounds([[51,-180],[72,-129]],{animate:false});
  else if (filtered.length) map.fitBounds(layer.getBounds(),{animate:false,maxZoom:9});
}
function inspect(feature, zoom) {
  const p = feature.properties;
  if (chosen) layer.resetStyle(chosen);
  chosen = feature.leaflet;
  chosen.setStyle({color:'#122438',weight:3}).bringToFront();
  if (zoom) map.fitBounds(chosen.getBounds(),{maxZoom:9,animate:false,padding:[14,14]});
  const periods = ['2022','2023','2024'].map(y => {
    const r = p[y];
    return '<section><small>'+(+y-4)+'–'+y+'</small><h3>'+pct(r.rate)+' ± '+pp(r.moe)+'</h3>'+
      count(r.gap)+' of '+count(r.households)+' households without broadband</section>';
  }).join('');
  $('detail').innerHTML = '<h2>'+nameOf(p)+' · '+p.fips+'</h2><p>'+p.group+' · '+layers[metric()][0]+
    ' · '+fmt(p)+'</p><div class="cards">'+periods+'</div><p>2020–2024 context · Median income '+
    fmt(p,'income')+' · Poverty '+fmt(p,'poverty')+' · No computer '+fmt(p,'device_gap')+
    ' · Broadband below $20k '+fmt(p,'low_income_rate')+' · Cluster '+p.cluster+'</p>'+
    '<p>Approximate 90% margins apply to subscription shares only. A zero calculated margin does not establish certainty.</p>';
}
function list() {
  const q = $('search').value.trim().toLowerCase();
  const matches = filtered.filter(({properties:p})=>(nameOf(p)+' '+p.fips).toLowerCase().includes(q));
  matches.sort((a,b)=>{
    const x=value(a.properties), y=value(b.properties);
    if (x==='' || y==='') return Number(x==='')-Number(y==='');
    return (descending?-1:1)*(metric()==='cluster'?x.localeCompare(y):x-y);
  });
  const box = $('list');
  box.replaceChildren();
  for (const f of matches.slice(0,100)) {
    const button = document.createElement('button');
    const b = document.createElement('b');
    b.textContent = fmt(f.properties);
    button.append(nameOf(f.properties),b);
    button.onclick = ()=>inspect(f,true);
    box.append(button);
  }
  if (!matches.length) box.textContent='No matching counties';
  if (matches.length>100) box.append('First 100 results. Search to narrow the list.');
  box.scrollTop = 0;
}
function render(recenter=false) {
  for (const option of $('metric').options) option.disabled = year()!=='2024' && !historical.has(option.value);
  if ($('metric').selectedOptions[0].disabled) $('metric').value='rate';
  const k = metric(), screen = scenarios.includes(k);
  const [title,cuts] = layers[k];
  $('heading').textContent=title;
  const rows = features.filter(({properties:p})=>(!$('state').value || $('state').value===p.state) &&
    (!$('group').value || $('group').value===p.group) && (!screen || p.reliable_screen==='True'));
  filtered=rows;
  if (layer) map.removeLayer(layer);
  chosen=null;
  $('detail').textContent='Select a county to see its history and household measures.';
  layer=L.geoJSON(rows,{style:f=>({color:'#fff',weight:0.45,fillOpacity:.97,fillColor:color(f.properties)}),
    onEachFeature(f,l) {
      Object.defineProperty(f,'leaflet',{value:l,configurable:true});
      l.bindTooltip(()=>nameOf(f.properties)+' · '+fmt(f.properties),{sticky:true});
      l.on('click',()=>inspect(f,false));
    }}).addTo(map);
  if (recenter) fit();
  const total = key => rows.reduce((s,f)=>s+Number(f.properties[year()][key]),0);
  const stats = [['Counties',count(rows.length)],['Households',count(total('households'))],
    ['Subscription share',rows.length?pct(100*total('subscribers')/total('households')):'—'],
    ['Without broadband',count(total('gap'))]];
  $('stats').innerHTML=stats.map(([n,v])=>'<div>'+n+'<strong>'+v+'</strong></div>').join('');
  const bins = k==='cluster'?Object.entries(signals):
    palette.map((c,i)=>[i===0?'Below '+count(cuts[0]):i===4?count(cuts[3])+'+':count(cuts[i-1])+' to <'+count(cuts[i]),c]);
  if (rows.some(f=>value(f.properties)==='')) bins.push(['Unavailable','#88868d']);
  $('legend').innerHTML=bins.map(([n,c])=>'<span><i style="background:'+c+'"></i>'+n+'</span>').join('');
  $('note').textContent = screen?'National score out of 100. Counties with a margin over 5 pp are excluded.':
    k==='cluster'?'High and low subscription clusters · Gi* with multiple-test adjustment.':
    k==='rural_share'?'2020 Census population. Connecticut planning regions are unclassified.':
    k==='change'?'Percentage points between overlapping survey windows. Descriptive only.':
    'The list shows the first 100 matches. Search affects only the list. Use the state menu for Alaska and Hawaii.';
  $('sort').textContent=k==='cluster'?(descending?'Z to A':'A to Z'):(descending?'Highest first':'Lowest first');
  $('download').disabled=!rows.length;
  list();
}
function reset() {
  $('state').value=$('group').value=$('search').value='';
  $('year').value='2024';
  $('metric').value='rate';
  descending=false;
  render(true);
}
async function start() {
  const bytes=Uint8Array.from(atob(encodedMap), c=>c.charCodeAt(0));
  const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  features=(await new Response(stream).json()).features;
  for(const state of [...new Set(features.map(f=>f.properties.state))].sort()) $('state').add(new Option(state,state));
  for(const [key,[title]] of Object.entries(layers)) $('metric').add(new Option(title,key));
  $('year').onchange=()=>render();
  $('metric').onchange=()=>{descending=scenarios.includes(metric())||metric()==='gap';render();};
  $('state').onchange=$('group').onchange=()=>{$('search').value='';render(true);};
  $('fit').onclick=fit;
  $('reset').onclick=reset;
  $('search').oninput=list;
  $('sort').onclick=()=>{descending=!descending;render();};
  $('download').onclick=()=>{
    const out=filtered.map(({geometry,properties:p})=>({type:'Feature',geometry,properties:{
      fips:p.fips,county:p.county,state:p.state,year:+year(),indicator:metric(),
      value:value(p)===''?null:metric()==='cluster'?value(p):+value(p),rate:+p[year()].rate,
      households:+p[year()].households,margin_pp:+p[year()].moe,gap:+p[year()].gap}}));
    const a=document.createElement('a');
    a.href=URL.createObjectURL(new Blob([JSON.stringify({type:'FeatureCollection',features:out})],{type:'application/geo+json'}));
    a.download='counties-'+year()+'-'+metric()+'.geojson';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),15000);
  };
  for(const k of scenarios) {
    const top=features.map(f=>f.properties).filter(p=>p.reliable_screen==='True').sort((a,b)=>b[k]-a[k]).slice(0,50);
    const b=document.createElement('button');
    b.innerHTML='<b>'+layers[k][0]+'</b>'+count(top.reduce((s,p)=>s+Number(p.gap),0))+
      ' households without broadband · '+top.filter(p=>p.group==='Majority rural').length+' rural counties';
    b.onclick=()=>{reset();$('metric').value=k;$('metric').onchange();$('filters').scrollIntoView();};
    $('scenarios').append(b);
  }
  reset();
}
start().catch(error=>{$('stats').textContent='Unable to load county data. Use a current browser and keep the data folder beside this page.';console.error(error);});
