const fs = require('fs');
const { JSDOM } = require('jsdom');

const html = fs.readFileSync('index.html', 'utf8');

// We need a basic mocked DOM environment
const dom = new JSDOM(html, {
  url: "http://localhost/",
  runScripts: "dangerously",
  resources: "usable",
  beforeParse(window) {
    window.matchMedia = window.matchMedia || function() {
        return { matches: false, addListener: function() {}, removeListener: function() {} };
    };
    window.Chart = class {
      constructor(ctx, config) { this.ctx = ctx; this.config = config; }
      destroy() {}
      update() {}
    };
    window.Chart.defaults = { color: '', borderColor: '', font: { family: '', size: 0 }, plugins: { legend: { labels: {} } }, scale: { grid: {} } };

    window.L = {
      map: () => ({ setView: () => {}, removeLayer: () => {}, invalidateSize: () => {} }),
      tileLayer: () => ({ addTo: () => {} }),
      circleMarker: () => ({ bindPopup: () => ({ addTo: () => {} }), addTo: () => {} }),
      layerGroup: () => ({ addTo: () => {}, removeLayer: () => {} }),
      marker: () => ({ addTo: () => {} }),
      divIcon: () => ({})
    };
    
    window.d3 = {
      select: () => ({ attr: () => ({ attr: () => ({ selectAll: () => ({ remove: () => {}, data: () => ({ join: () => ({ text: () => ({ attr: () => ({ attr: () => ({ attr: () => ({ attr: () => ({ attr: () => ({ style: () => ({ style: () => ({}) }) }) }) }) }) }) }) }) }) }) }) }) }),
      selectAll: () => ({ remove: () => {} }),
      forceSimulation: () => ({ force: () => ({ force: () => ({ force: () => ({ force: () => ({ on: () => ({}) }) }) }) }), on: () => ({}) }),
      forceLink: () => ({ id: () => ({ distance: () => ({}) }) }),
      forceManyBody: () => ({ strength: () => ({}) }),
      forceCenter: () => ({}),
      forceCollide: () => ({ radius: () => ({}) }),
      drag: () => ({ on: () => ({ on: () => ({ on: () => ({}) }) }) })
    };

    // Mock fetch
    window.fetch = async function(url) {
        if (url === './dashboard_data.json') {
            const data = fs.readFileSync('dashboard_data.json', 'utf8');
            return {
                json: async () => JSON.parse(data)
            };
        }
        throw new Error("Not found: " + url);
    };
  }
});

dom.window.document.addEventListener('DOMContentLoaded', () => {
  console.log("DOM loaded. Waiting for init...");
  
  setTimeout(() => {
      const window = dom.window;
      console.log("DASHBOARD_DATA loaded?", !!window.DASHBOARD_DATA);
      if (window.switchView) {
        const views = ['overview', 'map', 'network', 'trends', 'anomalies', 'risk', 'simulator', 'analyser'];
        views.forEach(v => {
          try {
            window.switchView(v);
            console.log(`View ${v} loaded successfully.`);
          } catch (e) {
            console.error(`Error loading view ${v}:`, e.message, e.stack);
          }
        });
      } else {
        console.log("switchView function not found on window.");
      }
      process.exit(0);
  }, 1000);
});
