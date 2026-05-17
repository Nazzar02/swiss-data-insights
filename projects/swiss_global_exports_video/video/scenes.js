(function () {
  const W = 1080;
  const CH = { lon: 8.2275, lat: 46.8182 };
  const DURATION = 35;
  const EUROPE_ISO = new Set(["DEU", "SVN", "ITA", "FRA", "GBR", "ESP", "AUT", "NLD", "BEL"]);
  const FINAL_LABEL_RANKS = new Set([1, 2, 3, 4, 5, 8, 14]);
  const RANK_CUE_PARTNERS = new Set([1, 2, 3, 5]);
  const GLOBAL_REVEAL_LABEL_RANKS = new Set([1, 5, 8, 14]);
  const EUROPE_REVEAL_LABEL_RANKS = new Set([2, 3, 4, 6, 7]);
  const IMPORTANT_PARTICLE_RANKS = new Set([1, 2, 3, 4, 5, 6, 8]);
  const EUROPE_LABELS = new Map([
    ["DEU", "Germany"],
    ["FRA", "France"],
    ["ITA", "Italy"],
    ["GBR", "UK"],
    ["SVN", "Slovenia"],
  ]);

  const sectorLabels = {
    chem_pharma: "Chemicals & pharma",
    machines_electronics: "Machines & electronics",
    watches: "Watches",
    precision_instruments: "Precision instruments",
  };
  const sectorDisplayColors = {
    chem_pharma: "#73E2FF",
    machines_electronics: "#9FA8FF",
    watches: "#F5C15B",
    precision_instruments: "#E7EDF1",
    other: "#56646D",
  };

  function project(lon, lat) {
    return {
      x: ((lon + 180) / 360) * W,
      y: ((90 - lat) / 180) * 700 + 80,
    };
  }

  function pathForRing(ring) {
    const commands = ring
      .filter(([lon, lat]) => lon >= -180 && lon <= 180 && lat >= -58 && lat <= 90)
      .map(([lon, lat], i) => {
        const p = project(lon, lat);
        return `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`;
      });
    return commands.length >= 3 ? `${commands.join(" ")} Z` : "";
  }

  function setViewBox(box) {
    document
      .getElementById("mapSvg")
      .setAttribute("viewBox", `${box.x.toFixed(1)} ${box.y.toFixed(1)} ${box.w.toFixed(1)} ${box.h.toFixed(1)}`);
  }

  function arcParts(from, to, options = {}) {
    const dx = to.x - from.x;
    const dy = to.y - from.y;
    if (options.isEurope) {
      const fanByRank = {
        2: -6,
        3: 8,
        4: 14,
        6: -14,
        7: -20,
        9: -24,
        10: 6,
        11: -10,
        12: -16,
      };
      const len = Math.max(1, Math.hypot(dx, dy));
      const nx = -dy / len;
      const ny = dx / len;
      const fan = fanByRank[options.rank] || 0;
      return {
        from,
        ctrl: {
          x: from.x + dx * 0.52 + nx * fan,
          y: from.y + dy * 0.52 + ny * fan - 4,
        },
        to,
      };
    }
    const lift = Math.min(180, 58 + Math.abs(dx) * 0.13);
    return {
      from,
      ctrl: { x: from.x + dx * 0.48, y: from.y + dy * 0.28 - lift },
      to,
    };
  }

  function arcPath(parts) {
    return `M${parts.from.x},${parts.from.y} Q${parts.ctrl.x},${parts.ctrl.y} ${parts.to.x},${parts.to.y}`;
  }

  function pointOnArc(parts, t) {
    const inv = 1 - t;
    return {
      x: inv * inv * parts.from.x + 2 * inv * t * parts.ctrl.x + t * t * parts.to.x,
      y: inv * inv * parts.from.y + 2 * inv * t * parts.ctrl.y + t * t * parts.to.y,
    };
  }

  function addSvg(tag, attrs, parent) {
    const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs).forEach(([key, value]) => el.setAttribute(key, value));
    parent.appendChild(el);
    return el;
  }

  function labelText(partner, isEurope) {
    if (RANK_CUE_PARTNERS.has(partner.rank)) return `#${partner.rank} ${partner.partner_country}`;
    if (isEurope) return EUROPE_LABELS.get(partner.partner_iso3) || partner.partner_country;
    return partner.partner_country;
  }

  function labelOffset(partner, isEurope) {
    const europeOffsets = {
      2: { x: 10, y: -18 },
      3: { x: 12, y: 24 },
      4: { x: 12, y: 36 },
      6: { x: -58, y: -18 },
      7: { x: -52, y: -26 },
      9: { x: -46, y: 28 },
      10: { x: 12, y: -10 },
      11: { x: -74, y: -16 },
      12: { x: -66, y: 14 },
    };
    const globalOffsets = {
      1: { x: 14, y: -8 },
      5: { x: 12, y: -10 },
      8: { x: -58, y: 16 },
      13: { x: 10, y: 18 },
      14: { x: -66, y: -10 },
      15: { x: 12, y: 20 },
    };
    return (isEurope ? europeOffsets : globalOffsets)[partner.rank] || { x: 10, y: -8 };
  }

  function shouldCreateLabel(partner, isEurope) {
    return (
      (isEurope && EUROPE_REVEAL_LABEL_RANKS.has(partner.rank)) ||
      GLOBAL_REVEAL_LABEL_RANKS.has(partner.rank) ||
      FINAL_LABEL_RANKS.has(partner.rank)
    );
  }

  function flowWidth(partner, isEurope) {
    const base = partner.line_width;
    const rankScale = partner.rank <= 3 ? 1 : partner.rank <= 8 ? 0.78 : 0.52;
    const europeScale = isEurope ? (EUROPE_REVEAL_LABEL_RANKS.has(partner.rank) ? 0.62 : 0.42) : 1;
    return Math.max(1.25, base * rankScale * europeScale).toFixed(2);
  }

  function flowOpacity(partner, isEurope) {
    if (isEurope) {
      if (partner.rank <= 3) return 0.78;
      if (EUROPE_REVEAL_LABEL_RANKS.has(partner.rank)) return 0.54;
      return 0.24;
    }
    if (partner.rank <= 3) return 0.92;
    if (partner.rank <= 8) return 0.68;
    return 0.36;
  }

  function particleSpec(partner, isEurope) {
    if (!IMPORTANT_PARTICLE_RANKS.has(partner.rank)) return { count: 0, radius: 0, opacity: 0 };
    if (isEurope) {
      if (partner.rank <= 3) return { count: 2, radius: 4.4, opacity: 0.86 };
      if (partner.rank === 4 || partner.rank === 6) return { count: 1, radius: 3.2, opacity: 0.58 };
      return { count: 0, radius: 0, opacity: 0 };
    }
    if (partner.rank <= 3) return { count: 4, radius: 4.7, opacity: 0.88 };
    if (partner.rank <= 8) return { count: 3, radius: 3.9, opacity: 0.78 };
    if (partner.rank <= 10 || partner.rank === 14) return { count: 1, radius: 3, opacity: 0.58 };
    return { count: 0, radius: 0, opacity: 0 };
  }

  function drawWorld(world) {
    const layer = document.getElementById("worldLayer");
    world.features.forEach((feature) => {
      const props = feature.properties || {};
      const name = props.ADMIN || props.NAME || props.name || "";
      const iso = props.ISO_A3 || props.ADM0_A3 || "";
      if (name === "Antarctica" || iso === "ATA") return;
      const geom = feature.geometry;
      const polys = geom.type === "MultiPolygon" ? geom.coordinates : [geom.coordinates];
      polys.forEach((poly) => {
        if (!poly[0]) return;
        const d = pathForRing(poly[0]);
        if (d) addSvg("path", { class: "country", d }, layer);
      });
    });
  }

  function drawFlows(partners) {
    const flowLayer = document.getElementById("flowLayer");
    const particleLayer = document.getElementById("particleLayer");
    const labelLayer = document.getElementById("labelLayer");
    const hubLayer = document.getElementById("hubLayer");
    const ch = project(CH.lon, CH.lat);
    const flowMeta = [];

    partners
      .slice()
      .sort((a, b) => a.rank - b.rank)
      .forEach((partner) => {
        const end = project(partner.partner_lon, partner.partner_lat);
        const isEurope = EUROPE_ISO.has(partner.partner_iso3);
        const color = isEurope ? "#D9F3FF" : "#73E2FF";
        const parts = arcParts(ch, end, { isEurope, rank: partner.rank });
        addSvg(
          "path",
          {
            class: `flow flow-${partner.rank} ${isEurope ? "flow-europe" : "flow-global"}`,
            d: arcPath(parts),
            stroke: color,
            "stroke-width": flowWidth(partner, isEurope),
            "data-rank": partner.rank,
          },
          flowLayer,
        );
        addSvg(
          "circle",
          {
            class: `partner-dot dot-${partner.rank}`,
            cx: end.x,
            cy: end.y,
            r: partner.rank <= 5 ? 5 : 3,
            fill: color,
            opacity: partner.rank <= 10 ? 0.95 : 0.45,
          },
          labelLayer,
        );
        if (shouldCreateLabel(partner, isEurope)) {
          const text = labelText(partner, isEurope);
          const offset = labelOffset(partner, isEurope);
          addSvg(
            "text",
            {
              class: `partner-label label-${partner.rank} ${RANK_CUE_PARTNERS.has(partner.rank) ? "partner-rank-label" : ""}`,
              x: end.x + offset.x,
              y: end.y + offset.y,
              "data-rank": partner.rank,
            },
            labelLayer,
          ).textContent = text;
        }
        const particle = particleSpec(partner, isEurope);
        const particles = [];
        for (let i = 0; i < particle.count; i += 1) {
          particles.push(
            addSvg(
              "circle",
              {
                class: `particle particle-${partner.rank}`,
                cx: ch.x,
                cy: ch.y,
                r: particle.radius,
                fill: color,
              },
              particleLayer,
            ),
          );
        }
        flowMeta.push({ partner, isEurope, parts, particles, particleOpacity: particle.opacity });
      });

    addSvg("circle", { class: "hub-ring", cx: ch.x, cy: ch.y, r: 34 }, hubLayer);
    addSvg("circle", { class: "hub-ring hub-ring-2", cx: ch.x, cy: ch.y, r: 58 }, hubLayer);
    addSvg("circle", { class: "hub-core", cx: ch.x, cy: ch.y, r: 7 }, hubLayer);
    addSvg("text", { class: "partner-label swiss-label", x: ch.x + 14, y: ch.y - 14, fill: "#F6F8F8" }, hubLayer).textContent =
      "Switzerland";
    return flowMeta;
  }

  function drawSectorBars(summary) {
    const container = document.getElementById("sectorBars");
    const knownShare = summary.sector_totals_2024.reduce((total, sector) => total + sector.share_pct, 0);
    const sectors = [
      ...summary.sector_totals_2024,
      {
        sector_code: "other",
        sector_name: "Other goods",
        share_pct: Math.max(0, 100 - knownShare),
      },
    ];
    sectors.forEach((sector) => {
      const color = sectorDisplayColors[sector.sector_code] || sector.color;
      const row = document.createElement("div");
      row.className = `sector-row sector-${sector.sector_code}`;
      row.innerHTML = `
        <div class="sector-name">${sectorLabels[sector.sector_code] || sector.sector_name}</div>
        <div class="sector-track"><div class="sector-fill" style="--target-width:${sector.share_pct}%; background:${color}"></div></div>
        <div class="sector-share">${sector.share_pct.toFixed(1)}%</div>
      `;
      container.appendChild(row);
    });
  }

  function animateParticle(tl, meta, particle, start, offset, duration) {
    const state = { t: offset };
    const repeat = Math.max(0, Math.ceil((DURATION - start) / duration) - 1);
    tl.to(
      state,
      {
        t: 1 + offset,
        duration,
        repeat,
        ease: "none",
        onUpdate() {
          const p = pointOnArc(meta.parts, state.t % 1);
          particle.setAttribute("cx", p.x.toFixed(1));
          particle.setAttribute("cy", p.y.toFixed(1));
        },
      },
      start,
    );
  }

  function revealLabel(tl, rank, opacity, position) {
    if (document.querySelector(`.label-${rank}`)) {
      tl.to(`.label-${rank}`, { opacity, duration: 0.35, ease: "sine.inOut" }, position);
    }
  }

  function buildTimeline(flowMeta) {
    const tl = gsap.timeline({ paused: true });
    const viewBox = { x: 390, y: 108, w: 350, h: 370 };
    const corridorView = { x: 105, y: 98, w: 905, h: 452 };
    const sectorView = { x: 118, y: 112, w: 872, h: 335 };
    setViewBox(viewBox);
    gsap.set([".hook-block"], { opacity: 1 });
    gsap.set([".country", ".flow", ".partner-dot", ".partner-label", ".hub-core", ".hub-ring"], { opacity: 0 });
    gsap.set(".particle", { opacity: 0 });
    gsap.set(".flow", { strokeDasharray: 900, strokeDashoffset: 900 });
    tl.from(".topline", { y: 18, opacity: 0, duration: 0.55, ease: "power3.out" }, 0.1)
      .from(".metric-value", { y: 46, opacity: 0, duration: 0.7, ease: "power3.out" }, 0.35)
      .from(".metric-note", { y: 24, opacity: 0, duration: 0.55, ease: "power3.out" }, 0.8)
      .from(".hook-subline span", { y: 24, opacity: 0, duration: 0.55, stagger: 0.12, ease: "power3.out" }, 1.25)
      .to(".country", { opacity: 1, duration: 1.0, stagger: 0.002, ease: "sine.inOut" }, 1.8)
      .to([".hub-core", ".hub-ring", ".swiss-label"], { opacity: 1, duration: 0.6, ease: "power3.out" }, 2.2)
      .to(".hub-ring", { scale: 1.18, opacity: 0.16, duration: 1.2, stagger: 0.14, transformOrigin: "center", ease: "sine.inOut" }, 2.8)
      .to(".hook-block", { y: -28, scale: 0.72, opacity: 0.2, duration: 0.75, transformOrigin: "left top", ease: "power3.inOut" }, 3.75)
      .to(".europe-line", { opacity: 1, y: -8, duration: 0.65, ease: "power3.out" }, 4.0)
      .to(".rank-cue", { opacity: 1, y: -8, duration: 0.55, ease: "power3.out" }, 4.3)
      .to(".hook-block", { opacity: 0, duration: 0.7, ease: "sine.inOut" }, 6.2);

    const europe = flowMeta.filter((meta) => meta.isEurope).sort((a, b) => a.partner.rank - b.partner.rank);
    const global = flowMeta.filter((meta) => !meta.isEurope).sort((a, b) => a.partner.rank - b.partner.rank);
    europe.forEach((meta, index) => {
      const start = 4.45 + index * 0.72;
      const rank = meta.partner.rank;
      tl.to(`.flow-${rank}`, { strokeDashoffset: 0, opacity: flowOpacity(meta.partner, meta.isEurope), duration: 0.72, ease: "power2.out" }, start)
        .to(`.dot-${rank}`, { opacity: EUROPE_REVEAL_LABEL_RANKS.has(rank) ? 0.9 : 0.38, duration: 0.28, ease: "sine.inOut" }, start + 0.32);
      if (EUROPE_REVEAL_LABEL_RANKS.has(rank)) revealLabel(tl, rank, 1, start + 0.35);
      if (RANK_CUE_PARTNERS.has(rank)) {
        tl.call(() => {
          document.querySelector(".rank-value").textContent = `#${rank} ${meta.partner.partner_country}`;
        }, null, start);
      }
      meta.particles.forEach((particle, i) => {
        tl.to(particle, { opacity: meta.particleOpacity, duration: 0.25 }, start + 0.25 + i * 0.1);
        animateParticle(tl, meta, particle, start + 0.25 + i * 0.16, i / meta.particles.length, 3.5 + rank * 0.05);
      });
    });

    tl.to(
      viewBox,
      {
        x: corridorView.x,
        y: corridorView.y,
        w: corridorView.w,
        h: corridorView.h,
        duration: 2.5,
        ease: "power3.inOut",
        onUpdate: () => setViewBox(viewBox),
      },
      12.0,
    )
      .to(".europe-line", { opacity: 0, y: -26, duration: 0.45, ease: "power2.in" }, 12.0)
      .to(".world-line", { opacity: 1, y: -8, duration: 0.65, ease: "power3.out" }, 12.45);

    global.forEach((meta, index) => {
      const start = 12.85 + index * 0.65;
      const rank = meta.partner.rank;
      tl.to(`.flow-${rank}`, { strokeDashoffset: 0, opacity: flowOpacity(meta.partner, meta.isEurope), duration: 0.74, ease: "power2.out" }, start)
        .to(`.dot-${rank}`, { opacity: 0.92, duration: 0.25, ease: "sine.inOut" }, start + 0.35);
      revealLabel(tl, rank, GLOBAL_REVEAL_LABEL_RANKS.has(rank) || FINAL_LABEL_RANKS.has(rank) ? 1 : 0, start + 0.38);
      if (RANK_CUE_PARTNERS.has(rank)) {
        tl.call(() => {
          document.querySelector(".rank-value").textContent = `#${rank} ${meta.partner.partner_country}`;
        }, null, start);
      }
      meta.particles.forEach((particle, i) => {
        tl.to(particle, { opacity: meta.particleOpacity, duration: 0.25 }, start + 0.25 + i * 0.1);
        animateParticle(tl, meta, particle, start + 0.25 + i * 0.16, i / meta.particles.length, 3.7 + rank * 0.04);
      });
    });

    tl.to(".rank-cue", { opacity: 0, y: -22, duration: 0.5, ease: "power2.in" }, 19.7)
      .to(".world-line", { opacity: 0, y: -26, duration: 0.5, ease: "power2.in" }, 19.8)
      .to(
        viewBox,
        {
          x: sectorView.x,
          y: sectorView.y,
          w: sectorView.w,
          h: sectorView.h,
          duration: 0.95,
          ease: "power3.inOut",
          onUpdate: () => setViewBox(viewBox),
        },
        19.85,
      )
      .to("#mapSvg", { y: -132, scale: 0.92, opacity: 0.82, duration: 0.95, transformOrigin: "center top", ease: "power3.inOut" }, 19.85)
      .to(".flow", { opacity: 0.26, duration: 0.75, ease: "sine.inOut" }, 20.0)
      .to(".flow-1, .flow-2, .flow-3, .flow-4, .flow-5, .flow-8, .flow-14", { opacity: 0.82, duration: 0.75, ease: "sine.inOut" }, 20.05)
      .to(".partner-label", { opacity: 0, duration: 0.45, ease: "sine.inOut" }, 20.0)
      .to(".label-1, .label-2, .label-3, .label-4, .label-5, .label-8, .label-14, .swiss-label", { opacity: 1, duration: 0.55, ease: "sine.inOut" }, 20.2)
      .to(".sector-panel", { opacity: 1, y: -10, duration: 0.8, ease: "power3.out" }, 20.4)
      .from(".sector-fill", { scaleX: 0, duration: 0.9, stagger: 0.08, ease: "power3.out" }, 20.9)
      .from(".sector-share", { opacity: 0, x: 16, duration: 0.45, stagger: 0.05, ease: "power3.out" }, 21.15)
      .to(".sector-panel", { opacity: 0, y: -24, duration: 0.65, ease: "power2.in" }, 28.0)
      .to(".flow", { opacity: 0.34, duration: 0.8, ease: "sine.inOut" }, 28.2)
      .to(".flow-1, .flow-2, .flow-3, .flow-4, .flow-5, .flow-8, .flow-14", { opacity: 0.78, duration: 0.8, ease: "sine.inOut" }, 28.2)
      .to(".partner-label", { opacity: 0, duration: 0.35, ease: "sine.inOut" }, 28.25)
      .to(".label-1, .label-2, .label-3, .label-4, .label-5, .label-8, .label-14, .swiss-label", { opacity: 1, duration: 0.5, ease: "sine.inOut" }, 28.35)
      .to(".particle", { opacity: 0.46, duration: 0.8, ease: "sine.inOut" }, 28.2)
      .to("#mapSvg", { y: -108, scale: 0.94, opacity: 0.88, duration: 0.8, transformOrigin: "center top", ease: "sine.inOut" }, 28.2)
      .to(".closing-line", { opacity: 1, y: -10, duration: 0.85, ease: "power3.out" }, 28.55)
      .to(".closing-line", { opacity: 0, y: -34, duration: 0.6, ease: "power2.in" }, 33.7);

    window.__timelines = window.__timelines || {};
    window.__timelines["swiss-global-exports"] = tl;
  }

  const data = window.videoData.load();
  drawWorld(data.world);
  const flowMeta = drawFlows(data.partners);
  drawSectorBars(data.summary);
  buildTimeline(flowMeta);
})();
