// main.js - Initializes and connects the components

document.addEventListener('DOMContentLoaded', function() {
  const dataStatus = document.getElementById('data-status');

  // Initialize the map component
  const map = new ChoroplethMap({
    svgId: 'map-svg',
    tooltipClass: 'tooltip',
    legendId: 'legend',
    metricDropdownId: 'metric',
    dataUrl: '/static/D_T_with_state_id.csv',
    topoUrl: '/static/states-albers-10m.json',
    onStateSelected: handleStateSelection,
    onMultipleStatesSelected: handleMultipleStatesSelection,
    onDataStatus: handleDataStatus
  });

  // Initialize the bar chart component for single state
  const barChart = new StateBarChart({
    containerId: 'barchart',
    tooltipClass: 'tooltip',
    onMetricSelected: handleMetricSelection
  });

  // Initialize the comparison chart component for multiple states
  const comparisonChart = new ComparisonChart({
    containerId: 'comparison-chart',
    tooltipClass: 'tooltip',
    onMetricSelected: handleMetricSelection
  });

  // Initialize the parallel coordinates component for multiple states
  const parallelCoordinates = new ParallelCoordinates({
    containerId: 'parallel-coordinates',
    tooltipClass: 'tooltip',
    onMetricSelected: handleMetricSelection
  });

  // Handler for when a single state is selected on the map
  function handleStateSelection(stateData, currentMetric) {
    barChart.updateChart(stateData, currentMetric);

    // Hide multi-state visualizations
    document.getElementById('comparison-chart').style.display = 'none';
    document.getElementById('parallel-coordinates').style.display = 'none';
    document.getElementById('barchart').style.display = 'block';
  }

  // Handler for when multiple states are selected on the map
  function handleMultipleStatesSelection(statesData, currentMetric) {
    if (statesData.length === 0) {
      // No states selected, hide all comparison visualizations
      document.getElementById('comparison-chart').style.display = 'none';
      document.getElementById('parallel-coordinates').style.display = 'none';
      document.getElementById('barchart').style.display = 'block';
    } else if (statesData.length === 1) {
      // Single state, show bar chart
      barChart.updateChart(statesData[0], currentMetric);
      document.getElementById('comparison-chart').style.display = 'none';
      document.getElementById('parallel-coordinates').style.display = 'none';
      document.getElementById('barchart').style.display = 'block';
    } else {
      // Multiple states, show comparison visualizations
      comparisonChart.updateChart(statesData, currentMetric);
      parallelCoordinates.updateChart(statesData, currentMetric);
      document.getElementById('comparison-chart').style.display = 'block';
      document.getElementById('parallel-coordinates').style.display = 'block';
      document.getElementById('barchart').style.display = 'none';
    }
  }

  // Handler for when a metric is selected in any of the charts
  function handleMetricSelection(metricName) {
    map.setMetric(metricName);

    // Update both charts with the new metric
    const selectedStates = map.getSelectedStates();

    if (selectedStates.length <= 1) {
      const stateData = map.getSelectedState() || (selectedStates.length === 1 ? selectedStates[0] : null);
      if (stateData) {
        barChart.setMetric(metricName);
      }
    } else {
      comparisonChart.setMetric(metricName);
      parallelCoordinates.setMetric(metricName);
    }
  }

  function handleDataStatus(message, isFallback) {
    if (!dataStatus) return;
    dataStatus.textContent = message;
    dataStatus.classList.toggle('error', Boolean(isFallback));
  }
});
