// parallel-coordinates.js - Shows multi-metric comparisons across states
class ParallelCoordinates {
  constructor(config) {
    this.containerId = config.containerId || "parallel-coordinates";
    this.tooltipClass = config.tooltipClass || "tooltip";
    this.onMetricSelected = config.onMetricSelected || function() {};

    this.container = d3.select(`#${this.containerId}`);
    this.tooltip = d3.select(`.${this.tooltipClass}`);

    this.width = config.width || 960;
    this.height = config.height || 400;
    this.margin = { top: 40, right: 40, bottom: 30, left: 40 };

    this.statesData = [];
    this.metrics = [];
    this.currentMetric = null;
  }

  updateChart(statesData, currentMetric) {
    if (!statesData || statesData.length < 2) {
      this.container.html("<p class='no-data-message'>Select two or more states to view the parallel coordinates view.</p>");
      return;
    }

    this.statesData = statesData;
    this.currentMetric = currentMetric;
    this.metrics = Object.keys(statesData[0]).filter(key =>
      !["State", "state_id", "Geo_ID"].includes(key)
    );

    this.drawChart();
  }

  drawChart() {
    this.container.html("");

    this.container.append("h3")
      .text("Parallel Coordinates Comparison")
      .style("text-align", "center")
      .style("margin-bottom", "20px");

    const svg = this.container.append("svg")
      .attr("width", this.width)
      .attr("height", this.height);

    const innerWidth = this.width - this.margin.left - this.margin.right;
    const innerHeight = this.height - this.margin.top - this.margin.bottom;

    const x = d3.scalePoint()
      .domain(this.metrics)
      .range([this.margin.left, this.margin.left + innerWidth])
      .padding(0.5);

    const yScales = new Map(
      this.metrics.map(metric => {
        const extent = d3.extent(this.statesData, d => +d[metric]);
        return [metric, d3.scaleLinear()
          .domain(extent)
          .nice()
          .range([this.margin.top + innerHeight, this.margin.top])];
      })
    );

    const color = d3.scaleOrdinal(d3.schemeTableau10)
      .domain(this.statesData.map(d => d.State));

    const line = d3.line();

    const foreground = svg.append("g")
      .attr("class", "parallel-lines");

    foreground.selectAll("path")
      .data(this.statesData)
      .join("path")
      .attr("d", d => line(this.metrics.map(metric => [
        x(metric),
        yScales.get(metric)(+d[metric])
      ])))
      .attr("fill", "none")
      .attr("stroke", d => color(d.State))
      .attr("stroke-width", 2)
      .attr("opacity", 0.75)
      .on("mouseover", (event, d) => {
        foreground.selectAll("path").attr("opacity", 0.15);
        d3.select(event.currentTarget).attr("opacity", 1).attr("stroke-width", 3);
        this.tooltip.style("display", "block")
          .style("left", `${event.pageX + 10}px`)
          .style("top", `${event.pageY + 10}px`)
          .html(`<strong>${d.State}</strong>`);
      })
      .on("mouseout", () => {
        foreground.selectAll("path").attr("opacity", 0.75).attr("stroke-width", 2);
        this.tooltip.style("display", "none");
      });

    const axisGroup = svg.append("g").attr("class", "parallel-axes");

    axisGroup.selectAll("g")
      .data(this.metrics)
      .join("g")
      .attr("transform", d => `translate(${x(d)},0)`)
      .each((metric, i, nodes) => {
        d3.select(nodes[i]).call(d3.axisLeft(yScales.get(metric)).ticks(5));
      });

    axisGroup.selectAll("text.axis-label")
      .data(this.metrics)
      .join("text")
      .attr("class", "axis-label")
      .attr("x", d => x(d))
      .attr("y", this.margin.top - 10)
      .attr("text-anchor", "middle")
      .style("font-size", "12px")
      .style("font-weight", d => d === this.currentMetric ? "bold" : "normal")
      .style("cursor", "pointer")
      .text(d => d)
      .on("click", (_, metric) => this.onMetricSelected(metric));
  }

  setMetric(metricName) {
    if (this.metrics.includes(metricName)) {
      this.currentMetric = metricName;
      this.drawChart();
      return true;
    }
    return false;
  }
}
