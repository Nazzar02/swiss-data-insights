window.videoData = {
  load() {
    const path = window.location.pathname.replace(/\\/g, "/");
    const base = path.includes("/video/") ? "../data/processed/" : "./data/processed/";
    return {
      partners: parseCsv(readText(base + "export_partners_top15.csv")),
      sectors: parseCsv(readText(base + "export_partner_sectors_top15.csv")),
      summary: JSON.parse(readText(base + "summary_metrics.json")),
      world: JSON.parse(readText(base + "world_simplified.geojson")),
    };
  },
};

function readText(url) {
  const request = new XMLHttpRequest();
  request.open("GET", url, false);
  request.send(null);
  if (request.status < 200 || request.status >= 300) {
    throw new Error(`Failed to load ${url}: ${request.status}`);
  }
  return request.responseText;
}

function parseCsv(text) {
  const lines = text.trim().split(/\r?\n/);
  const headers = lines.shift().split(",");
  return lines.map((line) => {
    const cells = splitCsvLine(line);
    const row = {};
    headers.forEach((header, index) => {
      const raw = cells[index] ?? "";
      const num = Number(raw);
      row[header] = raw !== "" && Number.isFinite(num) ? num : raw;
    });
    return row;
  });
}

function splitCsvLine(line) {
  const cells = [];
  let cell = "";
  let quoted = false;
  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i];
    if (ch === '"') {
      quoted = !quoted;
    } else if (ch === "," && !quoted) {
      cells.push(cell);
      cell = "";
    } else {
      cell += ch;
    }
  }
  cells.push(cell);
  return cells;
}
