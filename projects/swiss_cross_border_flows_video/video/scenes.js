(function () {
  const WIDTH = 1080;
  const HEIGHT = 1350;
  const data = window.videoData;
  const topRaw = data.cantonTotals.slice(0, 6);
  const topRelative = data.relativeShares.slice(0, 6);
  const rawByAbbr = Object.fromEntries(data.cantonTotals.map((row) => [row.canton_abbr, row]));
  const relativeByAbbr = Object.fromEntries(data.relativeShares.map((row) => [row.canton_abbr, row]));
  const rawOrder = topRaw.map((row) => row.canton_abbr);
  const relativeOrder = topRelative.map((row) => row.canton_abbr);
  const chartRows = Array.from(new Set([...rawOrder, ...relativeOrder])).map((abbr) => ({
    ...(rawByAbbr[abbr] || relativeByAbbr[abbr]),
    canton_abbr: abbr,
    canton_name: (rawByAbbr[abbr] || relativeByAbbr[abbr]).canton_name,
  }));
  const topCantons = Array.from(new Set([...topRaw, ...topRelative].map((row) => row.canton_abbr)));
  const maxWorkers = Math.max(...topRaw.map((row) => Number(row.cross_border_workers)));
  const maxShare = Math.max(...topRelative.map((row) => Number(row.relative_share_percent)));
  const topFlows = data.flows.flows.slice(0, 44);
  const rowHeight = 54;

  function formatWorkers(value) {
    const n = Number(value);
    if (n >= 1000) return `${Math.round(n / 1000).toLocaleString("en-US")}k`;
    return Math.round(n).toLocaleString("en-US");
  }

  function formatPercent(value) {
    return `${Number(value).toFixed(1)}%`;
  }

  function flattenCoordinates(geometry, out) {
    if (geometry.type === "Polygon") {
      geometry.coordinates.forEach((ring) => ring.forEach((point) => out.push(point)));
    } else if (geometry.type === "MultiPolygon") {
      geometry.coordinates.forEach((polygon) => polygon.forEach((ring) => ring.forEach((point) => out.push(point))));
    }
  }

  const allPoints = [];
  data.cantons.features.forEach((feature) => flattenCoordinates(feature.geometry, allPoints));
  Object.values(data.flows.sources).forEach((point) => allPoints.push([point.lon, point.lat]));
  const xs = allPoints.map((point) => point[0]);
  const ys = allPoints.map((point) => point[1]);
  const minLon = Math.min(...xs) - 0.16;
  const maxLon = Math.max(...xs) + 0.16;
  const minLat = Math.min(...ys) - 0.12;
  const maxLat = Math.max(...ys) + 0.12;
  const scale = Math.min(820 / (maxLon - minLon), 730 / (maxLat - minLat));
  const mapWidth = (maxLon - minLon) * scale;
  const mapHeight = (maxLat - minLat) * scale;
  const offsetX = (WIDTH - mapWidth) / 2;
  const offsetY = 310 + (690 - mapHeight) / 2;

  function project(lon, lat) {
    return {
      x: offsetX + (lon - minLon) * scale,
      y: offsetY + (maxLat - lat) * scale,
    };
  }

  function pathForGeometry(geometry) {
    function ringPath(ring) {
      return ring
        .map((point, index) => {
          const p = project(point[0], point[1]);
          return `${index === 0 ? "M" : "L"}${p.x.toFixed(2)},${p.y.toFixed(2)}`;
        })
        .join(" ") + " Z";
    }
    if (geometry.type === "Polygon") return geometry.coordinates.map(ringPath).join(" ");
    return geometry.coordinates.map((polygon) => polygon.map(ringPath).join(" ")).join(" ");
  }

  function createSvg(tag, attrs) {
    const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs).forEach(([key, value]) => el.setAttribute(key, value));
    return el;
  }

  function flowPath(source, target, bend) {
    const sx = source.x;
    const sy = source.y;
    const tx = target.x;
    const ty = target.y;
    const mx = (sx + tx) / 2;
    const my = (sy + ty) / 2 - bend;
    return `M${sx.toFixed(1)},${sy.toFixed(1)} Q${mx.toFixed(1)},${my.toFixed(1)} ${tx.toFixed(1)},${ty.toFixed(1)}`;
  }

  function buildMap() {
    const cantonGroup = document.getElementById("cantons");
    data.cantons.features.forEach((feature) => {
      const abbr = feature.properties.canton_abbr;
      cantonGroup.appendChild(
        createSvg("path", {
          class: `canton ${topCantons.includes(abbr) ? "top" : ""}`,
          "data-canton": abbr,
          d: pathForGeometry(feature.geometry),
        }),
      );
    });

    const flowGroup = document.getElementById("flows-back");
    const particleGroup = document.getElementById("flow-particles");
    topFlows.forEach((flow, index) => {
      const source = project(flow.source.lon, flow.source.lat);
      const target = project(flow.target.lon, flow.target.lat);
      const weight = Number(flow.weight);
      const path = createSvg("path", {
        id: `flow-${index}`,
        class: `flow flow-${flow.canton_abbr}`,
        d: flowPath(source, target, 70 + 110 * weight),
        "stroke-width": (1.2 + 7.5 * Math.sqrt(weight)).toFixed(2),
      });
      flowGroup.appendChild(path);
      particleGroup.appendChild(createSvg("circle", { class: "particle", r: (2.2 + 4.2 * Math.sqrt(weight)).toFixed(2) }));
    });

    const labelGroup = document.getElementById("source-labels");
    const sourceLabelOffsets = {
      France: { dx: 16, dy: -10 },
      Italy: { dx: 14, dy: -12 },
      Germany: { dx: 16, dy: -12 },
      Austria: { dx: 16, dy: -22 },
      Liechtenstein: { dx: 14, dy: 30 },
    };
    Object.entries(data.flows.sources).forEach(([country, point]) => {
      const p = project(point.lon, point.lat);
      const offset = sourceLabelOffsets[country] || { dx: 14, dy: -10 };
      labelGroup.appendChild(createSvg("circle", { class: "source-dot", cx: p.x, cy: p.y, r: 7 }));
      const label = createSvg("text", { class: "source-label", x: p.x + offset.dx, y: p.y + offset.dy });
      label.textContent = country;
      labelGroup.appendChild(label);
    });

    const cantonLabels = document.getElementById("canton-labels");
    ["GE", "TI", "VD", "BS", "BL"].forEach((abbr) => {
      const flow = data.flows.flows.find((item) => item.canton_abbr === abbr);
      if (!flow) return;
      const p = project(flow.target.lon, flow.target.lat);
      const label = createSvg("text", { class: "canton-label", x: p.x + 10, y: p.y - 8 });
      label.textContent = abbr;
      cantonLabels.appendChild(label);
    });
  }

  function rowY(index) {
    return index * rowHeight;
  }

  function applyRowMode(el, mode) {
    const abbr = el.dataset.abbr;
    const raw = rawByAbbr[abbr];
    const share = relativeByAbbr[abbr];
    const fill = el.querySelector(".bar-fill");
    const valueEl = el.querySelector(".bar-value");
    if (mode === "share") {
      const targetPercent = Number(share.relative_share_percent);
      fill.style.width = `${(targetPercent / maxShare) * 100}%`;
      valueEl.textContent = formatPercent(targetPercent);
      return;
    }
    const workers = Number(raw.cross_border_workers);
    fill.style.width = `${(workers / maxWorkers) * 100}%`;
    valueEl.textContent = formatWorkers(workers);
  }

  function makeBarRow(row) {
    const share = relativeByAbbr[row.canton_abbr];
    const workers = Number(row.cross_border_workers || rawByAbbr[row.canton_abbr]?.cross_border_workers || 0);
    const rawIndex = rawOrder.indexOf(row.canton_abbr);
    const div = document.createElement("div");
    div.className = "bar-row";
    div.dataset.abbr = row.canton_abbr;
    div.innerHTML = `
      <div class="bar-label">${row.canton_abbr} ${row.canton_name}</div>
      <div class="bar-track"><div class="bar-fill" style="width: ${(workers / maxWorkers) * 100}%"></div></div>
      <div class="bar-value">${share ? formatWorkers(workers) : ""}</div>
    `;
    gsap.set(div, {
      y: rowY(rawIndex >= 0 ? rawIndex : topRaw.length),
      opacity: rawIndex >= 0 ? 1 : 0,
    });
    return div;
  }

  function renderBars() {
    const bars = document.getElementById("ranking-bars");
    bars.innerHTML = "";
    chartRows.forEach((row) => bars.appendChild(makeBarRow(row)));
  }

  function updateBarsToShare(rows) {
    rows.forEach((row) => {
      const el = document.querySelector(`.bar-row[data-abbr="${row.canton_abbr}"]`);
      const share = relativeByAbbr[row.canton_abbr];
      if (!el || !share) return;
      const valueEl = el.querySelector(".bar-value");
      const targetPercent = Number(share.relative_share_percent);
      valueEl.textContent = formatPercent(targetPercent);
    });
  }

  function swapToRelativeRanking() {
    chartRows.forEach((row) => {
      const el = document.querySelector(`.bar-row[data-abbr="${row.canton_abbr}"]`);
      const targetIndex = relativeOrder.indexOf(row.canton_abbr);
      if (!el) return;
      if (targetIndex >= 0) {
        applyRowMode(el, "share");
        gsap.to(el, {
          y: rowY(targetIndex),
          opacity: 1,
          duration: 0.85,
          ease: "power3.inOut",
        });
      } else {
        gsap.to(el, {
          y: rowY(topRelative.length) + 14,
          opacity: 0,
          duration: 0.52,
          ease: "power2.inOut",
        });
      }
    });
  }

  function buildGenevaChart() {
    const labels = document.getElementById("geneva-labels");
    const points = document.getElementById("geneva-points");
    const grid = document.getElementById("geneva-grid");
    const series = data.genevaSeries;
    const left = 74;
    const right = 150;
    const top = 24;
    const bottom = 82;
    const plotW = 860 - left - right;
    const plotH = 420 - top - bottom;
    const years = series.map((row) => Number(row.year));
    const values = series.map((row) => Number(row.relative_share_percent));
    const minYear = Math.min(...years);
    const maxYear = Math.max(...years);
    const minValue = Math.floor(Math.min(...values) / 5) * 5;
    const maxValue = Math.ceil(Math.max(...values) / 5) * 5;
    const x = (year) => left + ((year - minYear) / (maxYear - minYear)) * plotW;
    const y = (value) => top + (1 - (value - minValue) / (maxValue - minValue)) * plotH;
    grid.appendChild(createSvg("line", { class: "geneva-axis", x1: left, y1: top + plotH, x2: left + plotW, y2: top + plotH }));
    grid.appendChild(createSvg("line", { class: "geneva-axis", x1: left, y1: top, x2: left, y2: top + plotH }));
    for (let year = minYear; year <= maxYear; year += 2) {
      const tick = createSvg("line", { class: "geneva-tick", x1: x(year), y1: top + plotH, x2: x(year), y2: top + plotH + 9 });
      grid.appendChild(tick);
    }
    [20, 25, 30].forEach((value) => {
      if (value < minValue || value > maxValue) return;
      const tick = createSvg("line", { class: "geneva-tick", x1: left - 8, y1: y(value), x2: left, y2: y(value) });
      grid.appendChild(tick);
      const label = createSvg("text", { class: "geneva-small-label", x: 0, y: y(value) + 7 });
      label.textContent = `${value}%`;
      labels.appendChild(label);
    });
    const path = series.map((row, index) => `${index === 0 ? "M" : "L"}${x(Number(row.year)).toFixed(1)},${y(Number(row.relative_share_percent)).toFixed(1)}`).join(" ");
    document.getElementById("geneva-line").setAttribute("d", path);
    [series[0], series[series.length - 1]].forEach((row) => {
      const point = createSvg("circle", { class: "geneva-point", cx: x(Number(row.year)), cy: y(Number(row.relative_share_percent)), r: 7 });
      points.appendChild(point);
      const isEnd = Number(row.year) === maxYear;
      const label = createSvg("text", {
        class: "geneva-label",
        x: isEnd ? x(Number(row.year)) + 14 : x(Number(row.year)) + 10,
        y: y(Number(row.relative_share_percent)) - 12,
      });
      label.textContent = `${row.year}: ${formatPercent(row.relative_share_percent)}`;
      labels.appendChild(label);
    });
    [2011, 2015, 2019, 2023].forEach((year) => {
      const item = { text: String(year), x: x(year) - 22, y: top + plotH + 42 };
      const label = createSvg("text", { class: "geneva-small-label", x: item.x, y: item.y });
      label.textContent = item.text;
      labels.appendChild(label);
    });
  }

  function buildText() {
    const quarter = data.cantonTotals[0].quarter;
    document.getElementById("latest-quarter").textContent = `${quarter}: ${formatWorkers(
      data.cantonTotals.reduce((sum, row) => sum + Number(row.cross_border_workers), 0),
    )} cross-border workers`;
    document.getElementById("ranking-quarter").textContent = quarter;
    renderBars();
    buildGenevaChart();
  }

  buildMap();
  buildText();

  window.__timelines = window.__timelines || {};
  const tl = gsap.timeline({ paused: true });
  tl.set([".map-note", ".ranking", ".geneva-focus", ".insight", ".sources"], { opacity: 0 });
  tl.set([".flow", ".particle", ".source-dot", ".source-label", ".canton-label"], { opacity: 0 });
  tl.set(".canton", { opacity: 0, scale: 0.985, transformOrigin: "50% 50%" });
  tl.set(".map-stage", { x: 0, y: 0, scale: 1, transformOrigin: "50% 48%" });

  tl.from(".hook .kicker", { y: 28, opacity: 0, duration: 0.55, ease: "power3.out" }, 0.2);
  tl.from(".hook h1", { y: 46, opacity: 0, duration: 0.8, ease: "expo.out" }, 0.45);
  tl.to(".canton", { opacity: 1, scale: 1, duration: 1.2, stagger: 0.012, ease: "power2.out" }, 1.25);

  tl.to(".hook", { opacity: 0, duration: 0.7, ease: "power2.inOut" }, 2.05);
  tl.to(".map-note", { opacity: 1, duration: 0.7, ease: "power2.out" }, 2.25);
  tl.to([".source-dot", ".source-label"], { opacity: 1, duration: 0.6, stagger: 0.03, ease: "sine.out" }, 2.65);
  tl.to(".flow", { opacity: 0.5, duration: 1.1, stagger: 0.018, ease: "power3.out" }, 3.0);
  tl.to(".particle", { opacity: 0.95, duration: 0.65, stagger: 0.012, ease: "power2.out" }, 3.25);

  document.querySelectorAll(".particle").forEach((particle, index) => {
    const path = document.getElementById(`flow-${index}`);
    const length = path.getTotalLength();
    tl.to(
      particle,
      {
        duration: 2.45 + (index % 4) * 0.16,
        repeat: 11 + (index % 5),
        ease: "none",
        onUpdate: function () {
          const point = path.getPointAtLength(length * this.progress());
          particle.setAttribute("cx", point.x);
          particle.setAttribute("cy", point.y);
        },
      },
      3.1 + (index % 10) * 0.08,
    );
  });

  tl.to(".map-note", { opacity: 0, duration: 0.55, ease: "sine.inOut" }, 8.0);
  tl.to(".map-stage", { y: -205, scale: 0.82, duration: 1.05, ease: "power3.inOut" }, 8.0);
  tl.fromTo(".ranking", { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.72, ease: "power2.out" }, 8.25);
  tl.to(".canton:not(.top)", { opacity: 0.42, duration: 0.8, ease: "sine.inOut" }, 8.3);
  tl.to(".canton.top", { fill: "#31434b", duration: 0.9, stagger: 0.08, ease: "power3.out" }, 8.35);
  tl.from(".ranking-head", { y: 20, opacity: 0, duration: 0.5, ease: "power3.out" }, 8.45);
  tl.from(".bar-row", { x: -30, opacity: 0, duration: 0.55, stagger: 0.08, ease: "expo.out" }, 8.65);
  tl.from(".bar-fill", { width: "0%", duration: 0.9, stagger: 0.07, ease: "power3.out" }, 8.85);
  tl.to(".canton-label", { opacity: 1, duration: 0.55, stagger: 0.08, ease: "expo.out" }, 9.15);

  tl.to("#ranking-metric", {
    opacity: 0,
    y: -8,
    duration: 0.22,
    ease: "power2.in",
    onComplete: () => {
      document.getElementById("ranking-metric").textContent = "Cross-border workers as share of cantonal jobs";
    },
  }, 13.0);
  tl.to("#ranking-metric", { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, 13.25);
  tl.to(".bar-row .bar-value", { opacity: 0, duration: 0.18, ease: "sine.in" }, 13.25);
  tl.call(() => updateBarsToShare(topRaw), null, 13.44);
  tl.to(".bar-row .bar-value", { opacity: 1, duration: 0.34, ease: "sine.out" }, 13.44);
  tl.to(".bar-fill", {
    width: (i, el) => {
      const abbr = el.closest(".bar-row").dataset.abbr;
      return `${(Number(relativeByAbbr[abbr].relative_share_percent) / maxShare) * 100}%`;
    },
    duration: 1.05,
    ease: "power3.inOut",
  }, 13.25);
  tl.call(() => chartRows.forEach((row) => applyRowMode(document.querySelector(`.bar-row[data-abbr="${row.canton_abbr}"]`), "share")), null, 15.95);
  tl.to(".bar-row", {
    y: (i, el) => {
      const index = relativeOrder.indexOf(el.dataset.abbr);
      return index >= 0 ? rowY(index) : rowY(topRelative.length) + 14;
    },
    opacity: (i, el) => (relativeOrder.includes(el.dataset.abbr) ? 1 : 0),
    duration: 0.85,
    ease: "power3.inOut",
  }, 16.0);

  tl.to(".ranking", { y: 18, opacity: 0, duration: 0.55, ease: "sine.inOut" }, 18.0);
  tl.to(".map-stage", { x: 360, y: -330, scale: 1.72, transformOrigin: "28% 55%", duration: 1.25, ease: "power3.inOut" }, 18.0);
  tl.to(".canton:not([data-canton='GE'])", { opacity: 0.16, duration: 0.8, ease: "sine.inOut" }, 18.05);
  tl.to(".flow", { opacity: 0.18, duration: 0.8, ease: "sine.inOut" }, 18.05);
  tl.to(".canton[data-canton='GE']", { opacity: 1, fill: "#425c64", stroke: "#f5c15b", duration: 0.8, ease: "power2.out" }, 18.05);
  tl.fromTo(".geneva-focus", { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.65, ease: "power2.out" }, 18.25);
  tl.from(".geneva-focus h2", { y: 28, opacity: 0, duration: 0.58, ease: "expo.out" }, 18.35);
  tl.from("#geneva-chart", { y: 22, opacity: 0, duration: 0.55, ease: "power2.out" }, 18.55);
  tl.from("#geneva-line", { strokeDasharray: 900, strokeDashoffset: 900, duration: 1.25, ease: "power3.out" }, 18.75);
  tl.from(".geneva-point", { scale: 0, opacity: 0, transformOrigin: "50% 50%", duration: 0.45, stagger: 0.16, ease: "back.out(1.5)" }, 19.75);
  tl.from(".geneva-label, .geneva-small-label", { y: 12, opacity: 0, duration: 0.42, stagger: 0.06, ease: "power2.out" }, 20.0);

  tl.to(".geneva-focus", { y: 18, opacity: 0, duration: 0.55, ease: "sine.inOut" }, 23.0);
  tl.to(".map-stage", { x: 0, y: 92, scale: 0.82, transformOrigin: "50% 48%", duration: 1.05, ease: "power3.inOut" }, 23.0);
  tl.to(".insight", { opacity: 1, duration: 0.75, ease: "power2.out" }, 23.25);
  tl.from(".insight h2", { y: 38, opacity: 0, duration: 0.75, ease: "expo.out" }, 23.28);
  tl.from(".insight p", { y: 24, opacity: 0, duration: 0.55, ease: "power3.out" }, 23.62);
  tl.to(".flow", { opacity: 0.3, duration: 0.8, ease: "sine.inOut" }, 23.35);
  tl.to(".canton", { opacity: 0.82, duration: 0.8, ease: "sine.inOut" }, 23.45);
  tl.to(".sources", { opacity: 1, duration: 0.65, ease: "power2.out" }, 25.95);
  tl.from(".credit strong, .credit span, .sources p", { y: 18, opacity: 0, duration: 0.5, stagger: 0.12, ease: "power3.out" }, 26.08);
  tl.to([".insight", ".sources", "#flow-map"], { opacity: 0, duration: 0.75, ease: "power2.inOut" }, 29.1);

  window.__timelines["swiss-cross-border-flows"] = tl;
})();
