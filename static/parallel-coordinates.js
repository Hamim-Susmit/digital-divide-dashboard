class ParallelCoordinates {
  constructor({containerId}) {
    this.host = d3.select('#' + containerId);
    this.order = [];
    this.hidden = new Set();
  }

  updateChart(rows, metric) {
    if (!rows.length) return;
    if (!this.order.length) {
      this.order = Object.keys(rows[0]).filter(k =>
        !['Geo_ID', 'State', 'state_id'].includes(k) && rows.some(d => Number.isFinite(+d[k])));
      if (this.order.includes(metric)) this.order = [metric, ...this.order.filter(k => k !== metric)];
    }
    const redraw = () => this.updateChart(rows, metric);
    this.host.selectAll('*').remove();
    this.host.append('h3').text('Compare states across indicators');
    this.host.append('p').text('Each axis uses the selected states’ range. Drag a metric button to reorder it, or use the left and right arrow keys. Click to toggle.');
    const active = this.order.filter(k => !this.hidden.has(k));
    const move = (key, position) => {
      if (position < 0 || position >= this.order.length) return;
      this.order.splice(this.order.indexOf(key), 1);
      this.order.splice(position, 0, key);
      redraw();
      this.host.selectAll('button').nodes()[position].focus();
    };
    this.host.append('div').selectAll('button').data(this.order).join('button')
      .text(k => (active.includes(k) ? (active.indexOf(k)+1) + '. ' : '') + k)
      .attr('aria-pressed', k => active.includes(k)).attr('draggable', true)
      .on('dragstart', (e,k) => e.dataTransfer.setData('text/plain', k))
      .on('dragover', e => e.preventDefault())
      .on('drop', (e,k) => {
        e.preventDefault();
        const key = e.dataTransfer.getData('text/plain');
        if (this.order.includes(key)) move(key, this.order.indexOf(k));
      })
      .on('keydown', (e,k) => {
        if (['ArrowLeft','ArrowRight'].includes(e.key)) {
          e.preventDefault();
          move(k, this.order.indexOf(k) + (e.key === 'ArrowLeft' ? -1 : 1));
        }
      })
      .on('click', (e,k) => {
        if (this.hidden.has(k)) this.hidden.delete(k);
        else if (active.length > 2) this.hidden.add(k);
        redraw();
        this.host.selectAll('button').nodes()[this.order.indexOf(k)].focus();
      });
    const color = d3.scaleOrdinal(rows.map(d => d.State), d3.schemeTableau10);
    this.host.append('div').selectAll('span').data(rows).join('span')
      .style('color', d => color(d.State)).style('margin-right','1rem').text(d => '● ' + d.State);
    const width = Math.max(660, active.length * 110);
    const svg = this.host.append('div').attr('class','plot').append('svg')
      .attr('viewBox', [0,0,width,330]).style('min-width', width+'px');
    const x = d3.scalePoint(active, [60,width-60]);
    const y = new Map(active.map(k => [k,d3.scaleLinear(d3.extent(rows,d=>+d[k]),[290,45]).nice()]));
    svg.selectAll('.series').data(rows).join('path').attr('class','series')
      .attr('fill','none').attr('stroke-width',2.5).attr('stroke',d=>color(d.State))
      .attr('d',d=>d3.line().defined(k=>d[k] !== '' && Number.isFinite(+d[k]))
        .x(k=>x(k)).y(k=>y.get(k)(+d[k]))(active))
      .append('title').text(d=>d.State+' • '+active.map(k=>k+' '+d[k]).join(' / '));
    active.forEach((k,i)=>{
      const axis = svg.append('g').attr('class','axis').attr('transform','translate('+x(k)+',0)');
      axis.call(d3.axisLeft(y.get(k)).ticks(5));
      axis.append('text').attr('y',25).attr('fill','currentColor').text(i+1).append('title').text(k);
    });
  }
}
