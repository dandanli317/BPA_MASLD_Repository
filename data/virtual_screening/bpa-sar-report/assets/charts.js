(function() {
  var style = getComputedStyle(document.documentElement);
  var accent = style.getPropertyValue('--accent').trim();
  var accent2 = style.getPropertyValue('--accent2').trim();
  var ink = style.getPropertyValue('--ink').trim();
  var muted = style.getPropertyValue('--muted').trim();
  var rule = style.getPropertyValue('--rule').trim();
  var bg2 = style.getPropertyValue('--bg2').trim();

  // --- Chart: Binding Energy Ranking ---
  var chartEnergy = echarts.init(document.getElementById('chart-energy'), null, { renderer: 'svg' });

  var compounds = [
    { name: 'TMBPA', energy: -1.50, cat: 'Alkylated' },
    { name: 'BPA-pyridine', energy: -1.40, cat: 'Heterocyclic' },
    { name: '3-Me-BPA', energy: -1.38, cat: 'Alkylated' },
    { name: '3-Et-BPA', energy: -1.35, cat: 'Alkylated' },
    { name: 'BPA', energy: -1.34, cat: 'Parent' },
    { name: 'BPA-NH2', energy: -1.34, cat: 'Functionalized' },
    { name: '3-Cl-BPA', energy: -1.32, cat: 'Halogenated' },
    { name: '3-Br-BPA', energy: -1.32, cat: 'Halogenated' },
    { name: 'TCBPA', energy: -1.31, cat: 'Other' },
    { name: '3,5-diBr-BPA', energy: -1.30, cat: 'Halogenated' },
    { name: 'BPF', energy: -1.29, cat: 'Bisphenol Analog' },
    { name: 'BPE', energy: -1.29, cat: 'Bisphenol Analog' },
    { name: '3,5-diCl-BPA', energy: -1.28, cat: 'Halogenated' },
    { name: 'BPA-COOH', energy: -1.27, cat: 'Functionalized' },
    { name: 'TBBPA', energy: -1.25, cat: 'Other' },
    { name: 'BPA-sulfone', energy: -1.25, cat: 'Functionalized' },
    { name: 'BPA-thiophene', energy: -1.22, cat: 'Heterocyclic' },
    { name: 'BPA-CH3', energy: -1.20, cat: 'Alkylated' },
    { name: '4-tert-butylphenol', energy: -1.19, cat: 'Single-ring' },
    { name: 'BPA-ether', energy: -1.18, cat: 'Functionalized' },
    { name: 'BPP', energy: -1.18, cat: 'Bisphenol Analog' },
    { name: 'BPAF', energy: -1.17, cat: 'Bisphenol Analog' },
    { name: 'BPS', energy: -1.15, cat: 'Bisphenol Analog' },
    { name: 'BPZ', energy: -1.14, cat: 'Bisphenol Analog' },
    { name: 'BPA-OCH3-2', energy: -1.13, cat: 'Alkylated' },
    { name: 'BPB', energy: -1.10, cat: 'Bisphenol Analog' },
    { name: '4-octylphenol', energy: -0.79, cat: 'Single-ring' },
    { name: '4-nonylphenol', energy: -0.76, cat: 'Single-ring' }
  ];

  // Reverse for horizontal bar chart (bottom = best)
  var data = compounds.slice().reverse();
  var names = data.map(function(d) { return d.name; });
  var energies = data.map(function(d) { return d.energy; });
  var categories = data.map(function(d) { return d.cat; });

  // Category color mapping
  var catColors = {
    'Alkylated': accent,
    'Heterocyclic': accent2,
    'Halogenated': '#7c3aed',
    'Parent': '#0f172a',
    'Functionalized': '#d97706',
    'Other': '#475569',
    'Bisphenol Analog': '#0891b2',
    'Single-ring': '#dc2626'
  };

  var barColors = categories.map(function(c) { return catColors[c] || muted; });

  chartEnergy.setOption({
    animation: false,
    tooltip: {
      appendToBody: true,
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: function(params) {
        var p = params[0];
        return '<strong>' + p.name + '</strong><br/>' +
               'Vina Energy: ' + p.value.toFixed(2) + ' kcal/mol<br/>' +
               'Category: ' + categories[data.length - 1 - p.dataIndex];
      }
    },
    grid: {
      left: 160,
      right: 60,
      top: 20,
      bottom: 30
    },
    xAxis: {
      type: 'value',
      name: 'Binding Energy (kcal/mol)',
      nameLocation: 'middle',
      nameGap: 35,
      nameTextStyle: { color: muted, fontSize: 12 },
      axisLabel: {
        formatter: '{value}',
        color: muted,
        fontSize: 11
      },
      axisLine: { lineStyle: { color: rule } },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: rule, type: 'dashed' } },
      min: -1.60,
      max: -0.70
    },
    yAxis: {
      type: 'category',
      data: names,
      axisLabel: {
        color: ink,
        fontSize: 12,
        fontWeight: 500,
        width: 140,
        overflow: 'truncate'
      },
      axisLine: { lineStyle: { color: rule } },
      axisTick: { show: false },
      inverse: false
    },
    series: [{
      type: 'bar',
      data: energies,
      itemStyle: {
        color: function(params) {
          return barColors[params.dataIndex];
        },
        borderRadius: [0, 4, 4, 0],
        borderWidth: 0
      },
      label: {
        show: true,
        position: 'right',
        formatter: function(p) { return p.value.toFixed(2); },
        color: ink,
        fontSize: 11,
        fontWeight: 600
      },
      barMaxWidth: 20,
      emphasis: {
        itemStyle: { opacity: 0.85 }
      }
    }]
  });

  window.addEventListener('resize', function() { chartEnergy.resize(); });
})();