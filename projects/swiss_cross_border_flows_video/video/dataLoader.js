(function () {
  function loadText(path) {
    const request = new XMLHttpRequest();
    request.open("GET", path, false);
    request.send(null);
    if (request.status !== 200 && request.status !== 0) {
      throw new Error(`Could not load ${path}: ${request.status}`);
    }
    return request.responseText;
  }

  function parseCsv(text) {
    const lines = text.trim().split(/\r?\n/);
    const headers = lines.shift().split(",");
    return lines.map((line) => {
      const values = line.split(",");
      const row = {};
      headers.forEach((header, index) => {
        row[header] = values[index];
      });
      return row;
    });
  }

  window.videoData = {
    cantons: JSON.parse(loadText("../data/processed/cantons_2026_simplified.geojson")),
    flows: JSON.parse(loadText("../data/processed/flow_points.json")),
    cantonTotals: parseCsv(loadText("../data/processed/canton_totals_latest.csv")),
    countryFlows: parseCsv(loadText("../data/processed/country_to_canton_flows_latest.csv")),
    relativeShares: parseCsv(loadText("../data/processed/canton_relative_shares_latest.csv")),
    genevaSeries: parseCsv(loadText("../data/processed/geneva_relative_share_timeseries.csv")),
  };
})();
