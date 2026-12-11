(function () {
  "use strict";

  const MONTH_SHORT_ID = [
    "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
    "Jul", "Agu", "Sep", "Okt", "Nov", "Des"
  ];
  const MONTH_LONG_ID = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
  ];
  const MS_PER_DAY = 86400000;
  const SLIDER_DEBOUNCE_MS = 250;

  const state = {
    eras: [],
    currentEra: null,
    currentDate: null,
    gallery: [],
    activeGalleryId: null,
    cy: null,
    graphRequestSeq: 0,
    graphAbort: null,
    sliderTimer: null,
    highlightedIds: null,
    rawGraphData: null,
    showAncestors: false,
    nodePositions: new Map(),
    activeLayout: null
  };

  const els = {
    eraSwitcher: document.getElementById("era-switcher"),
    activeDateDisplay: document.getElementById("active-date-display"),
    activeDateIso: document.getElementById("active-date-iso"),
    dateInput: document.getElementById("date-input"),
    dateSlider: document.getElementById("date-slider"),
    sliderMinLabel: document.getElementById("slider-min-label"),
    sliderMaxLabel: document.getElementById("slider-max-label"),
    keyDates: document.getElementById("key-dates"),
    graphStats: document.getElementById("graph-stats"),
    graphStatus: document.getElementById("graph-status"),
    toggleAncestors: document.getElementById("toggle-ancestors"),
    btnClearHighlight: document.getElementById("btn-clear-highlight"),
    btnFit: document.getElementById("btn-fit"),
    btnRelayout: document.getElementById("btn-relayout"),
    cyContainer: document.getElementById("cy"),
    nodePanel: document.getElementById("node-panel"),
    galleryList: document.getElementById("gallery-list"),
    galleryDetail: document.getElementById("gallery-detail")
  };

  function parseIsoUtc(iso) {
    const parts = String(iso).split("-").map(Number);
    return Date.UTC(parts[0], parts[1] - 1, parts[2]);
  }

  function utcMsToIso(ms) {
    const dt = new Date(ms);
    const y = String(dt.getUTCFullYear()).padStart(4, "0");
    const m = String(dt.getUTCMonth() + 1).padStart(2, "0");
    const d = String(dt.getUTCDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }

  function daysBetween(minIso, targetIso) {
    return Math.round((parseIsoUtc(targetIso) - parseIsoUtc(minIso)) / MS_PER_DAY);
  }

  function addDays(minIso, offsetDays) {
    return utcMsToIso(parseIsoUtc(minIso) + offsetDays * MS_PER_DAY);
  }

  function formatDisplayDateLong(iso) {
    if (!iso || typeof iso !== "string") return "—";
    const parts = iso.split("-").map(Number);
    if (parts.length !== 3 || parts.some(Number.isNaN)) return iso;
    return `${parts[2]} ${MONTH_LONG_ID[parts[1] - 1]} ${parts[0]}`;
  }

  function formatDateWithPrecision(iso, precision) {
    if (!iso) return "—";
    const parts = String(iso).split("-").map(Number);
    if (parts.length !== 3 || parts.some(Number.isNaN)) return String(iso);
    const [year, month, day] = parts;
    if (precision === "year") {
      return `c. ${year}`;
    }
    if (precision === "month") {
      return `${MONTH_SHORT_ID[month - 1]} ${year}`;
    }
    return `${day} ${MONTH_SHORT_ID[month - 1]} ${year}`;
  }

  function isHttpUrl(val) {
    return typeof val === "string" && (val.startsWith("http://") || val.startsWith("https://"));
  }

  function createEl(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined && text !== null) el.textContent = String(text);
    return el;
  }

  function renderSourceValue(source) {
    if (isHttpUrl(source)) {
      const a = document.createElement("a");
      a.href = source;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = source;
      return a;
    }
    return document.createTextNode(source || "—");
  }

  function createCertBadge(cert) {
    const val = cert || "unknown";
    return createEl("span", `badge badge-cert-${val}`, val);
  }

  async function apiGet(url, signal) {
    const res = await fetch(url, { signal });
    const data = await res.json().catch(() => ({ error: `HTTP ${res.status}` }));
    if (!res.ok) {
      throw new Error(data.error || `Request gagal (${res.status})`);
    }
    return data;
  }

  function classifyNodeRoles(nodes, edges) {
    const coreIds = new Set();
    const signedIds = new Set();

    for (const e of edges) {
      if (e.type === "RULED" || e.type === "HEIR_TO") {
        coreIds.add(e.source);
      }
      if (e.type === "SIGNED") {
        signedIds.add(e.source);
      }
    }

    const roleById = new Map();
    for (const n of nodes) {
      if (n.label === "Country" || n.label === "Treaty" || coreIds.has(n.id)) {
        roleById.set(n.id, "inti");
      } else if (n.label === "Person" && signedIds.has(n.id)) {
        roleById.set(n.id, "penandatangan");
      } else if (n.label === "Person") {
        roleById.set(n.id, "leluhur");
      } else {
        roleById.set(n.id, "inti");
      }
    }
    return roleById;
  }

  function buildCytoscapeStyle() {
    return [
      {
        selector: "node",
        style: {
          "label": "data(name)",
          "font-family": "system-ui, -apple-system, Segoe UI, sans-serif",
          "font-size": 12,
          "color": "#1f2428",
          "text-valign": "bottom",
          "text-halign": "center",
          "text-margin-y": 5,
          "text-wrap": "wrap",
          "text-max-width": 125,
          "text-outline-color": "#fcfbf8",
          "text-outline-width": 2,
          "text-background-color": "#fcfbf8",
          "text-background-opacity": 0.9,
          "text-background-padding": 2,
          "text-background-shape": "roundrectangle",
          "border-width": 2,
          "width": 28,
          "height": 28
        }
      },
      {
        selector: 'node[label = "Person"]',
        style: {
          "shape": "ellipse",
          "background-color": "#eaf2fb",
          "border-color": "#2b5c8f"
        }
      },
      {
        selector: 'node[label = "Country"]',
        style: {
          "shape": "round-rectangle",
          "background-color": "#e6f4ee",
          "border-color": "#1e6b52"
        }
      },
      {
        selector: 'node[label = "Treaty"]',
        style: {
          "shape": "diamond",
          "background-color": "#f4eaf7",
          "border-color": "#6e3b7a"
        }
      },
      {
        selector: 'node[label = "Dynasty"]',
        style: {
          "shape": "hexagon",
          "background-color": "#fbf3e6",
          "border-color": "#9a6324"
        }
      },
      {
        selector: 'node[role = "inti"]',
        style: {
          "width": 36,
          "height": 36,
          "border-width": 2.5,
          "font-size": 17,
          "font-weight": "bold",
          "color": "#111827",
          "min-zoomed-font-size": 0,
          "text-max-width": 130,
          "text-outline-width": 3,
          "text-background-opacity": 0.95,
          "text-background-padding": 3,
          "z-index": 12
        }
      },
      {
        selector: 'node[role = "inti"][label = "Country"]',
        style: {
          "width": 46,
          "height": 34,
          "font-size": 17.5
        }
      },
      {
        selector: 'node[role = "inti"][label = "Treaty"]',
        style: {
          "width": 34,
          "height": 34,
          "font-size": 15
        }
      },
      {
        selector: 'node[role = "penandatangan"]',
        style: {
          "width": 28,
          "height": 28,
          "font-size": 14.5,
          "font-weight": 600,
          "min-zoomed-font-size": 0,
          "z-index": 7
        }
      },
      {
        selector: 'node[role = "leluhur"]',
        style: {
          "width": 19,
          "height": 19,
          "border-width": 1.5,
          "opacity": 0.65,
          "font-size": 12.5,
          "font-weight": "normal",
          "color": "#475569",
          "min-zoomed-font-size": 7.5,
          "text-outline-width": 1.5,
          "text-background-opacity": 0.85,
          "z-index": 2
        }
      },
      {
        selector: "node.uncertain",
        style: {
          "border-style": "dashed",
          "border-width": 3,
          "border-color": "#c2410c"
        }
      },
      {
        selector: "node.hovered",
        style: {
          "opacity": 1,
          "min-zoomed-font-size": 0,
          "font-weight": "bold",
          "color": "#111827",
          "z-index": 24
        }
      },
      {
        selector: "node:selected",
        style: {
          "opacity": 1,
          "min-zoomed-font-size": 0,
          "font-weight": "bold",
          "color": "#111827",
          "border-width": 4,
          "border-color": "#1d4e89",
          "overlay-opacity": 0.12,
          "overlay-color": "#1d4e89",
          "z-index": 25
        }
      },
      {
        selector: "edge",
        style: {
          "curve-style": "bezier",
          "width": 1.8,
          "line-color": "#64748b",
          "target-arrow-color": "#64748b",
          "target-arrow-shape": "triangle",
          "arrow-scale": 0.85,
          "font-size": 8.5,
          "color": "#596068"
        }
      },
      {
        selector: 'edge[type = "RULED"]',
        style: {
          "width": 3,
          "line-style": "solid",
          "line-color": "#1d4e89",
          "target-arrow-color": "#1d4e89",
          "target-arrow-shape": "triangle"
        }
      },
      {
        selector: 'edge[type = "HEIR_TO"]',
        style: {
          "width": 2.2,
          "line-style": "dashed",
          "line-dash-pattern": [6, 4],
          "line-color": "#0f766e",
          "target-arrow-color": "#0f766e",
          "target-arrow-shape": "vee"
        }
      },
      {
        selector: 'edge[type = "ALLIED_WITH"]',
        style: {
          "width": 2.8,
          "line-style": "solid",
          "line-color": "#2f7d32",
          "target-arrow-shape": "none"
        }
      },
      {
        selector: 'edge[type = "MARRIED"]',
        style: {
          "width": 2,
          "line-style": "dotted",
          "line-color": "#b8326a",
          "target-arrow-shape": "none"
        }
      },
      {
        selector: 'edge[type = "CHILD_OF"]',
        style: {
          "width": 1.4,
          "line-style": "solid",
          "line-color": "#64748b",
          "target-arrow-color": "#64748b",
          "target-arrow-shape": "triangle",
          "arrow-scale": 0.7
        }
      },
      {
        selector: 'edge[type = "SIGNED"]',
        style: {
          "width": 1.9,
          "line-style": "dashed",
          "line-dash-pattern": [3, 3],
          "line-color": "#7c3aed",
          "target-arrow-color": "#7c3aed",
          "target-arrow-shape": "triangle"
        }
      },
      {
        selector: "edge.ancestry-edge",
        style: {
          "opacity": 0.52
        }
      },
      {
        selector: "edge.uncertain",
        style: {
          "line-style": "dashed",
          "line-dash-pattern": [6, 4],
          "line-color": "#c2410c",
          "target-arrow-color": "#c2410c",
          "width": 2.6,
          "opacity": 1
        }
      },
      {
        selector: ".dimmed",
        style: {
          "opacity": 0.16
        }
      },
      {
        selector: "node.highlighted",
        style: {
          "opacity": 1,
          "min-zoomed-font-size": 0,
          "font-size": 13.5,
          "font-weight": "bold",
          "color": "#111827",
          "border-width": 4,
          "border-color": "#b91c1c",
          "background-color": "#fee2e2",
          "z-index": 30
        }
      },
      {
        selector: "edge.highlighted",
        style: {
          "opacity": 1,
          "width": 4,
          "line-color": "#b91c1c",
          "target-arrow-color": "#b91c1c",
          "z-index": 30
        }
      }
    ];
  }

  function initCytoscape() {
    state.cy = window.cytoscape({
      container: els.cyContainer,
      elements: [],
      style: buildCytoscapeStyle(),
      minZoom: 0.2,
      maxZoom: 3.0
    });

    state.cy.on("tap", "node", (evt) => {
      const nodeId = evt.target.id();
      loadNodeDetail(nodeId);
    });

    state.cy.on("mouseover", "node", (evt) => {
      evt.target.addClass("hovered");
    });

    state.cy.on("mouseout", "node", (evt) => {
      evt.target.removeClass("hovered");
    });
  }

  function saveCurrentPositions() {
    if (!state.cy) return;
    state.cy.nodes().forEach((n) => {
      const pos = n.position();
      if (Number.isFinite(pos.x) && Number.isFinite(pos.y)) {
        state.nodePositions.set(n.id(), { x: pos.x, y: pos.y });
      }
    });
  }

  function deterministicJitter(id) {
    let hash = 0;
    for (let i = 0; i < id.length; i += 1) {
      hash = (hash * 31 + id.charCodeAt(i)) | 0;
    }
    const angle = (Math.abs(hash) % 360) * (Math.PI / 180);
    const radius = 55 + (Math.abs(hash >> 8) % 40);
    return { x: Math.cos(angle) * radius, y: Math.sin(angle) * radius };
  }

  function initialPositionFor(nodeId, edges) {
    if (state.nodePositions.has(nodeId)) {
      const p = state.nodePositions.get(nodeId);
      return { x: p.x, y: p.y };
    }
    let sx = 0;
    let sy = 0;
    let count = 0;
    for (const e of edges) {
      let other = null;
      if (e.source === nodeId) other = e.target;
      else if (e.target === nodeId) other = e.source;
      if (other && state.nodePositions.has(other)) {
        const p = state.nodePositions.get(other);
        sx += p.x;
        sy += p.y;
        count += 1;
      }
    }
    const jitter = deterministicJitter(nodeId);
    if (count > 0) {
      return { x: sx / count + jitter.x, y: sy / count + jitter.y };
    }
    return { x: jitter.x * 2, y: jitter.y * 2 };
  }

  function fitGraphViewport(preferCore) {
    if (!state.cy || state.cy.elements().length === 0) return;

    const highlighted = state.cy.elements(".highlighted");
    if (highlighted.length > 0) {
      state.cy.fit(highlighted, 42);
      return;
    }

    const totalVisible = state.cy.nodes().length;
    const coreNodes = state.cy.nodes('[role = "inti"]');
    if (preferCore && state.showAncestors && coreNodes.length > 0 && totalVisible > 20) {
      state.cy.fit(coreNodes, 28);
    } else {
      state.cy.fit(state.cy.elements(), 24);
    }
  }

  function runLayout(opts) {
    if (!state.cy || state.cy.elements().length === 0) return;
    if (state.activeLayout) {
      state.activeLayout.stop();
      state.activeLayout = null;
    }
    const options = opts || {};
    const forceRandomize = Boolean(options.forceRandomize);
    const animate = Boolean(options.animate);
    const knownCount = options.knownCount || 0;
    const nodeCount = state.cy.nodes().length;
    const preserveExisting =
      !forceRandomize && knownCount >= Math.ceil(nodeCount * 0.4) && knownCount > 0;

    let nodeRepulsion = 11000;
    let idealEdgeLength = 85;
    let nodeOverlap = 30;
    let componentSpacing = 44;
    let gravity = 1.0;
    if (nodeCount <= 16) {
      nodeRepulsion = 16000;
      idealEdgeLength = 100;
      nodeOverlap = 68;
      componentSpacing = 52;
      gravity = 1.0;
    } else if (nodeCount <= 40) {
      nodeRepulsion = 9500;
      idealEdgeLength = 78;
      nodeOverlap = 68;
      componentSpacing = 36;
      gravity = 1.3;
    }

    const layout = state.cy.layout({
      name: "cose",
      randomize: !preserveExisting,
      animate: animate && preserveExisting ? "end" : false,
      animationDuration: animate && preserveExisting ? 220 : 0,
      fit: false,
      padding: 20,
      nodeOverlap,
      nodeRepulsion,
      idealEdgeLength,
      edgeElasticity: 100,
      componentSpacing,
      gravity,
      numIter: preserveExisting ? 300 : 600,
      stop: () => {
        if (state.activeLayout === layout) {
          state.activeLayout = null;
        }
        saveCurrentPositions();
        fitGraphViewport(true);
      }
    });
    state.activeLayout = layout;
    layout.run();
  }

  function decorateHighlightClasses() {
    if (!state.cy) return 0;
    state.cy.elements().removeClass("dimmed highlighted");
    const nodeIds = state.highlightedIds;
    if (!Array.isArray(nodeIds) || nodeIds.length === 0) {
      els.btnClearHighlight.hidden = true;
      return 0;
    }

    const idSet = new Set(nodeIds);
    const matchedNodes = state.cy.nodes().filter((n) => idSet.has(n.id()));
    if (matchedNodes.length === 0) {
      els.btnClearHighlight.hidden = true;
      return 0;
    }

    state.cy.elements().addClass("dimmed");
    matchedNodes.removeClass("dimmed").addClass("highlighted");

    const pairSet = new Set();
    for (let i = 0; i < nodeIds.length - 1; i += 1) {
      pairSet.add(`${nodeIds[i]}|${nodeIds[i + 1]}`);
      pairSet.add(`${nodeIds[i + 1]}|${nodeIds[i]}`);
    }
    const pathEdges = state.cy.edges().filter((e) => {
      const key = `${e.data("source")}|${e.data("target")}`;
      return pairSet.has(key);
    });
    pathEdges.removeClass("dimmed").addClass("highlighted");
    els.btnClearHighlight.hidden = false;
    state.cy.fit(matchedNodes.union(pathEdges), 42);
    return matchedNodes.length;
  }

  function applyHighlight(nodeIds) {
    if (!state.cy) return 0;
    if (!Array.isArray(nodeIds) || nodeIds.length === 0) {
      clearHighlight(false);
      return 0;
    }
    state.highlightedIds = nodeIds;
    if (state.rawGraphData) {
      applyGraphView({ forceRandomize: false, animate: false });
    }
    return decorateHighlightClasses();
  }

  function clearHighlight(refit) {
    const hadHighlight = Boolean(state.highlightedIds);
    state.highlightedIds = null;
    els.btnClearHighlight.hidden = true;
    if (!state.cy) return;
    if (hadHighlight && !state.showAncestors && state.rawGraphData) {
      applyGraphView({ forceRandomize: false, animate: false });
      return;
    }
    state.cy.elements().removeClass("dimmed highlighted");
    if (refit) {
      fitGraphViewport(true);
    }
  }

  function applyGraphView(opts) {
    const data = state.rawGraphData;
    if (!data || !state.cy) return;
    const options = opts || {};

    if (state.activeLayout) {
      state.activeLayout.stop();
      state.activeLayout = null;
    }
    saveCurrentPositions();

    const roleById = classifyNodeRoles(data.nodes, data.edges);
    const highlightSet = new Set(state.highlightedIds || []);

    const visibleNodeIds = new Set();
    const visibleNodes = [];
    for (const n of data.nodes) {
      const role = roleById.get(n.id) || "inti";
      const keep = state.showAncestors || role !== "leluhur" || highlightSet.has(n.id);
      if (keep) {
        visibleNodeIds.add(n.id);
        visibleNodes.push({ node: n, role });
      }
    }

    const visibleEdges = [];
    for (const e of data.edges) {
      if (visibleNodeIds.has(e.source) && visibleNodeIds.has(e.target)) {
        visibleEdges.push(e);
      }
    }

    let knownCount = 0;
    const elements = [];
    for (const item of visibleNodes) {
      const n = item.node;
      const role = item.role;
      const uncertain =
        n.certainty === "disputed" ||
        n.certainty === "low" ||
        Boolean(n.field_disputed);
      if (state.nodePositions.has(n.id)) {
        knownCount += 1;
      }
      elements.push({
        group: "nodes",
        data: {
          id: n.id,
          label: n.label,
          name: n.name,
          certainty: n.certainty,
          role
        },
        position: initialPositionFor(n.id, visibleEdges),
        classes: uncertain ? "uncertain" : ""
      });
    }

    for (const e of visibleEdges) {
      const uncertain =
        e.certainty === "disputed" ||
        e.certainty === "low" ||
        Boolean(e.field_disputed);
      const touchesAncestor =
        roleById.get(e.source) === "leluhur" || roleById.get(e.target) === "leluhur";
      const classes = [];
      if (touchesAncestor) classes.push("ancestry-edge");
      if (uncertain) classes.push("uncertain");
      elements.push({
        group: "edges",
        data: {
          id: e.id,
          type: e.type,
          source: e.source,
          target: e.target,
          from: e.from,
          to: e.to,
          certainty: e.certainty
        },
        classes: classes.join(" ")
      });
    }

    state.cy.batch(() => {
      state.cy.elements().remove();
      state.cy.add(elements);
    });

    const totalNodes = data.nodes.length;
    const shownNodes = visibleNodes.length;
    const totalEdges = data.edges.length;
    const shownEdges = visibleEdges.length;
    const edgeSummary =
      shownEdges === totalEdges ? `${shownEdges} relasi` : `${shownEdges}/${totalEdges} relasi`;
    els.graphStats.textContent = `${shownNodes} ditampilkan · ${totalNodes} total (${edgeSummary})`;

    runLayout({
      forceRandomize: Boolean(options.forceRandomize),
      animate: Boolean(options.animate),
      knownCount
    });

    if (state.highlightedIds) {
      decorateHighlightClasses();
    }
  }

  function renderGraphData(data) {
    const isInitialForEra = state.rawGraphData === null;
    state.rawGraphData = data;
    applyGraphView({
      forceRandomize: isInitialForEra,
      animate: !isInitialForEra
    });
  }

  async function fetchGraph(eraId, dateIso) {
    const seq = ++state.graphRequestSeq;
    if (state.graphAbort) {
      state.graphAbort.abort();
    }
    const controller = new AbortController();
    state.graphAbort = controller;
    els.graphStatus.textContent = "Memuat graf…";

    try {
      const qs = new URLSearchParams({ era: eraId, date: dateIso });
      const data = await apiGet(`/api/graph?${qs.toString()}`, controller.signal);
      if (seq !== state.graphRequestSeq) return;
      renderGraphData(data);
      els.graphStatus.textContent = "";
    } catch (err) {
      if (err.name === "AbortError") return;
      els.graphStatus.textContent = `Gagal memuat: ${err.message}`;
    }
  }

  function syncDateUi(dateIso) {
    const era = state.currentEra;
    state.currentDate = dateIso;
    els.activeDateDisplay.textContent = formatDisplayDateLong(dateIso);
    els.activeDateIso.textContent = dateIso;
    els.dateInput.value = dateIso;
    els.dateSlider.value = String(daysBetween(era.min, dateIso));

    for (const btn of els.keyDates.querySelectorAll(".key-date-btn")) {
      btn.classList.toggle("active", btn.dataset.date === dateIso);
    }
  }

  function scheduleGraphFetch(eraId, dateIso, immediate) {
    if (state.sliderTimer) {
      clearTimeout(state.sliderTimer);
      state.sliderTimer = null;
    }
    if (immediate) {
      fetchGraph(eraId, dateIso);
      return;
    }
    state.sliderTimer = setTimeout(() => {
      state.sliderTimer = null;
      fetchGraph(eraId, dateIso);
    }, SLIDER_DEBOUNCE_MS);
  }

  function selectEra(eraId) {
    const era = state.eras.find((e) => e.id === eraId);
    if (!era) return;
    state.currentEra = era;
    state.rawGraphData = null;
    state.nodePositions.clear();
    state.showAncestors = era.id === "nusantara";
    els.toggleAncestors.checked = state.showAncestors;
    clearHighlight(false);

    for (const btn of els.eraSwitcher.querySelectorAll(".era-btn")) {
      btn.classList.toggle("active", btn.dataset.era === era.id);
    }

    const totalDays = daysBetween(era.min, era.max);
    els.dateSlider.min = "0";
    els.dateSlider.max = String(totalDays);
    els.sliderMinLabel.textContent = era.min;
    els.sliderMaxLabel.textContent = era.max;
    els.dateInput.min = era.min;
    els.dateInput.max = era.max;

    els.keyDates.innerHTML = "";
    for (const kd of era.key_dates) {
      const btn = createEl("button", "key-date-btn", `${kd.date} · ${kd.label}`);
      btn.type = "button";
      btn.dataset.date = kd.date;
      btn.addEventListener("click", () => {
        syncDateUi(kd.date);
        scheduleGraphFetch(era.id, kd.date, true);
      });
      els.keyDates.appendChild(btn);
    }

    syncDateUi(era.default_date);
    scheduleGraphFetch(era.id, era.default_date, true);
  }

  function collectConflictNotes(obj) {
    const notes = [];
    if (obj.note) {
      notes.push({
        field: "catatan",
        certainty: obj.certainty || null,
        text: obj.note
      });
    }
    for (const key of Object.keys(obj).sort()) {
      if (key.endsWith("_note") && obj[key]) {
        const base = key.slice(0, -5);
        notes.push({
          field: base,
          certainty: obj[`${base}_certainty`] || null,
          text: obj[key]
        });
      }
    }
    return notes;
  }

  function renderNodeDetail(node) {
    els.nodePanel.innerHTML = "";

    const header = createEl("div", "node-header");
    const titleRow = createEl("div", "node-title-row");
    titleRow.appendChild(createEl("h3", "node-name", node.name || node.id));
    header.appendChild(titleRow);

    const metaRow = createEl("div", "node-meta-row");
    metaRow.appendChild(createEl("span", `badge badge-label-${node.label}`, node.label));
    metaRow.appendChild(createCertBadge(node.certainty));
    metaRow.appendChild(createEl("span", "mono-id", node.id));
    header.appendChild(metaRow);
    els.nodePanel.appendChild(header);

    if (Array.isArray(node.aliases) && node.aliases.length > 0) {
      const aliasBlock = createEl("div", "panel-block");
      aliasBlock.appendChild(createEl("h3", "", "Nama / gelar lain"));
      const ul = createEl("ul", "alias-list");
      for (const alias of node.aliases) {
        ul.appendChild(createEl("li", "alias-chip", alias));
      }
      aliasBlock.appendChild(ul);
      els.nodePanel.appendChild(aliasBlock);
    }

    const notes = collectConflictNotes(node);
    if (notes.length > 0) {
      const noteBlock = createEl("div", "panel-block");
      noteBlock.appendChild(createEl("h3", "", "Catatan konflik / ketidakpastian"));
      for (const item of notes) {
        const box = createEl("div", "note-box");
        const title = item.certainty ? `${item.field} (${item.certainty})` : item.field;
        box.appendChild(createEl("div", "note-box-title", title));
        box.appendChild(createEl("div", "", item.text));
        noteBlock.appendChild(box);
      }
      els.nodePanel.appendChild(noteBlock);
    }

    const propBlock = createEl("div", "panel-block");
    propBlock.appendChild(createEl("h3", "", "Properti"));
    const table = createEl("table", "prop-table");
    const tbody = document.createElement("tbody");

    const skipKeys = new Set([
      "id", "name", "label", "aliases", "edges", "note", "certainty"
    ]);
    const dateFields = new Set(["born", "died", "from", "to", "signed", "date"]);

    const rowsToRender = [];
    for (const key of Object.keys(node).sort()) {
      if (skipKeys.has(key)) continue;
      if (key.endsWith("_precision") || key.endsWith("_note") || key.endsWith("_certainty")) {
        continue;
      }
      rowsToRender.push(key);
    }

    for (const key of rowsToRender) {
      const tr = document.createElement("tr");
      tr.appendChild(createEl("th", "", key));
      const td = document.createElement("td");
      const val = node[key];

      if (key === "source") {
        td.appendChild(renderSourceValue(val));
      } else if (dateFields.has(key)) {
        const prec = node[`${key}_precision`];
        const formatted = formatDateWithPrecision(val, prec);
        td.appendChild(document.createTextNode(formatted));
        const fieldCert = node[`${key}_certainty`];
        if (fieldCert) {
          td.appendChild(document.createTextNode(" "));
          td.appendChild(createCertBadge(fieldCert));
        }
      } else if (Array.isArray(val)) {
        td.textContent = val.join(", ");
      } else {
        td.textContent = val === null || val === undefined ? "—" : String(val);
      }

      tr.appendChild(td);
      tbody.appendChild(tr);
    }
    table.appendChild(tbody);
    propBlock.appendChild(table);
    els.nodePanel.appendChild(propBlock);

    const edges = Array.isArray(node.edges) ? node.edges : [];
    const edgeBlock = createEl("div", "panel-block");
    edgeBlock.appendChild(createEl("h3", "", `Relasi (${edges.length})`));

    if (edges.length === 0) {
      edgeBlock.appendChild(createEl("p", "empty-hint", "Tidak ada relasi tercatat."));
    } else {
      const ul = createEl("ul", "edge-list");
      for (const edge of edges) {
        const edgeNotes = collectConflictNotes(edge);
        const isDisputed =
          edge.certainty === "disputed" ||
          edge.certainty === "low" ||
          Object.keys(edge).some(
            (k) => k.endsWith("_certainty") && (edge[k] === "disputed" || edge[k] === "low")
          );
        const li = createEl("li", isDisputed ? "edge-card is-disputed" : "edge-card");

        const head = createEl("div", "edge-card-head");
        const arrow = edge.direction === "out" ? "→" : "←";
        head.appendChild(createEl("span", "edge-type-tag", `${arrow} ${edge.type}`));

        const targetBtn = createEl("button", "edge-target-btn", edge.other.name || edge.other.id);
        targetBtn.type = "button";
        targetBtn.addEventListener("click", () => {
          loadNodeDetail(edge.other.id);
          if (state.cy) {
            const cyNode = state.cy.getElementById(edge.other.id);
            if (cyNode && cyNode.length > 0) {
              state.cy.nodes().unselect();
              cyNode.select();
              state.cy.center(cyNode);
            }
          }
        });
        head.appendChild(targetBtn);
        head.appendChild(createCertBadge(edge.certainty));
        li.appendChild(head);

        const meta = createEl("div", "edge-meta");
        if (edge.from || edge.to) {
          const fromText = edge.from
            ? formatDateWithPrecision(edge.from, edge.from_precision)
            : "—";
          const toText = edge.to
            ? formatDateWithPrecision(edge.to, edge.to_precision)
            : "berlanjut / tidak diketahui";
          meta.appendChild(createEl("div", "", `Rentang: ${fromText} – ${toText}`));
        } else if (edge.date) {
          meta.appendChild(
            createEl("div", "", `Tanggal: ${formatDateWithPrecision(edge.date, edge.date_precision)}`)
          );
        }

        if (edge.basis) {
          meta.appendChild(createEl("div", "", `Dasar: ${edge.basis}`));
        }
        if (edge.parent_role) {
          meta.appendChild(createEl("div", "", `Peran orang tua: ${edge.parent_role}`));
        }
        if (edge.position) {
          meta.appendChild(createEl("div", "", `Jabatan: ${edge.position}`));
        }
        if (edge.treaty_id) {
          meta.appendChild(createEl("div", "", `Perjanjian: ${edge.treaty_id}`));
        }

        if (edge.source) {
          const srcDiv = createEl("div", "");
          srcDiv.appendChild(document.createTextNode("Sumber: "));
          srcDiv.appendChild(renderSourceValue(edge.source));
          meta.appendChild(srcDiv);
        }

        for (const en of edgeNotes) {
          const noteDiv = createEl("div", "note-box");
          const nTitle = en.certainty ? `${en.field} (${en.certainty})` : en.field;
          noteDiv.appendChild(createEl("div", "note-box-title", nTitle));
          noteDiv.appendChild(createEl("div", "", en.text));
          meta.appendChild(noteDiv);
        }

        li.appendChild(meta);
        ul.appendChild(li);
      }
      edgeBlock.appendChild(ul);
    }

    els.nodePanel.appendChild(edgeBlock);
  }

  async function loadNodeDetail(nodeId) {
    els.nodePanel.innerHTML = "";
    els.nodePanel.appendChild(createEl("p", "empty-hint", "Memuat detail entitas…"));
    try {
      const qs = new URLSearchParams({ id: nodeId });
      const node = await apiGet(`/api/node?${qs.toString()}`);
      renderNodeDetail(node);
    } catch (err) {
      els.nodePanel.innerHTML = "";
      els.nodePanel.appendChild(createEl("div", "error-banner", err.message));
    }
  }

  function renderGalleryList() {
    els.galleryList.innerHTML = "";
    for (const item of state.gallery) {
      const btn = createEl("button", "gallery-item");
      btn.type = "button";
      btn.dataset.gid = item.id;
      btn.setAttribute("role", "tab");

      const top = createEl("div", "gallery-item-top");
      top.appendChild(createEl("span", "gallery-item-id", item.id.toUpperCase()));
      top.appendChild(createEl("span", "gallery-item-era", item.era));
      btn.appendChild(top);

      btn.appendChild(createEl("span", "gallery-item-title", item.title));
      btn.appendChild(createEl("span", "gallery-item-question", item.question));

      btn.addEventListener("click", () => selectGalleryQuery(item.id));
      els.galleryList.appendChild(btn);
    }
  }

  function formatCellContent(colName, val) {
    const frag = document.createDocumentFragment();
    if (val === null || val === undefined) {
      frag.appendChild(document.createTextNode("—"));
      return frag;
    }
    if (colName === "source" && isHttpUrl(val)) {
      frag.appendChild(renderSourceValue(val));
      return frag;
    }
    if (Array.isArray(val)) {
      if (val.length === 0) {
        frag.appendChild(document.createTextNode("—"));
        return frag;
      }
      const ul = createEl("ul", "cell-list");
      for (const item of val) {
        const li = document.createElement("li");
        if (item && typeof item === "object") {
          li.textContent = Object.entries(item)
            .filter(([, v]) => v !== null && v !== undefined)
            .map(([k, v]) => `${k}: ${v}`)
            .join(", ");
        } else {
          li.textContent = String(item);
        }
        ul.appendChild(li);
      }
      frag.appendChild(ul);
      return frag;
    }
    if (typeof val === "object") {
      frag.appendChild(document.createTextNode(JSON.stringify(val)));
      return frag;
    }
    if (typeof val === "boolean") {
      frag.appendChild(document.createTextNode(val ? "Ya" : "Tidak"));
      return frag;
    }
    frag.appendChild(document.createTextNode(String(val)));
    return frag;
  }

  function groupG7RowsByEntity(rows) {
    const groups = new Map();
    for (const row of rows) {
      const key = `${row.entity_id}`;
      if (!groups.has(key)) {
        groups.set(key, {
          entity_id: row.entity_id,
          entity_name: row.entity_name,
          item_type: row.item_type,
          fields: [],
          notes: [],
          sources: []
        });
      }
      const g = groups.get(key);
      const fieldLabel = `${row.field} (${row.certainty})`;
      if (!g.fields.includes(fieldLabel)) {
        g.fields.push(fieldLabel);
      }
      if (row.note && !g.notes.includes(row.note)) {
        g.notes.push(row.note);
      }
      if (row.source && !g.sources.includes(row.source)) {
        g.sources.push(row.source);
      }
    }
    return Array.from(groups.values());
  }

  function renderG7GroupedTable(rows, container) {
    const grouped = groupG7RowsByEntity(rows);
    container.appendChild(
      createEl(
        "p",
        "result-summary",
        `${grouped.length} entitas (${rows.length} baris field/fakta yang diperdebatkan)`
      )
    );

    const wrap = createEl("div", "result-table-wrap");
    const table = createEl("table", "result-table");
    const thead = document.createElement("thead");
    const htr = document.createElement("tr");
    for (const heading of ["Entitas", "Tipe", "Field diperdebatkan", "Catatan konflik", "Sumber"]) {
      htr.appendChild(createEl("th", "", heading));
    }
    thead.appendChild(htr);
    table.appendChild(thead);

    const tbody = document.createElement("tbody");
    for (const g of grouped) {
      const tr = document.createElement("tr");

      const tdEnt = document.createElement("td");
      tdEnt.appendChild(createEl("strong", "", g.entity_name || g.entity_id));
      tdEnt.appendChild(document.createElement("br"));
      tdEnt.appendChild(createEl("span", "mono-id", g.entity_id));
      tr.appendChild(tdEnt);

      tr.appendChild(createEl("td", "", g.item_type || "—"));

      const tdFields = document.createElement("td");
      tdFields.appendChild(formatCellContent("fields", g.fields));
      tr.appendChild(tdFields);

      const tdNotes = document.createElement("td");
      tdNotes.appendChild(formatCellContent("notes", g.notes));
      tr.appendChild(tdNotes);

      const tdSrc = document.createElement("td");
      if (g.sources.length === 0) {
        tdSrc.textContent = "—";
      } else {
        const ul = createEl("ul", "cell-list");
        for (const src of g.sources) {
          const li = document.createElement("li");
          li.appendChild(renderSourceValue(src));
          ul.appendChild(li);
        }
        tdSrc.appendChild(ul);
      }
      tr.appendChild(tdSrc);

      tbody.appendChild(tr);
    }

    table.appendChild(tbody);
    wrap.appendChild(table);
    container.appendChild(wrap);
  }

  function renderGenericTable(rows, container) {
    container.appendChild(createEl("p", "result-summary", `${rows.length} baris hasil`));
    if (rows.length === 0) {
      container.appendChild(createEl("p", "empty-hint", "Tidak ada baris yang cocok."));
      return;
    }

    const columns = Object.keys(rows[0]);
    const wrap = createEl("div", "result-table-wrap");
    const table = createEl("table", "result-table");
    const thead = document.createElement("thead");
    const htr = document.createElement("tr");
    for (const col of columns) {
      htr.appendChild(createEl("th", "", col));
    }
    thead.appendChild(htr);
    table.appendChild(thead);

    const tbody = document.createElement("tbody");
    for (const row of rows) {
      const tr = document.createElement("tr");
      for (const col of columns) {
        const td = document.createElement("td");
        td.appendChild(formatCellContent(col, row[col]));
        tr.appendChild(td);
      }
      tbody.appendChild(tr);
    }

    table.appendChild(tbody);
    wrap.appendChild(table);
    container.appendChild(wrap);
  }

  function selectGalleryQuery(gid) {
    const entry = state.gallery.find((g) => g.id === gid);
    if (!entry) return;
    state.activeGalleryId = entry.id;

    for (const btn of els.galleryList.querySelectorAll(".gallery-item")) {
      const active = btn.dataset.gid === entry.id;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
    }

    els.galleryDetail.innerHTML = "";
    els.galleryDetail.appendChild(
      createEl("h3", "", `${entry.id.toUpperCase()} — ${entry.title}`)
    );
    els.galleryDetail.appendChild(createEl("p", "gallery-question", entry.question));
    els.galleryDetail.appendChild(
      createEl("p", "gallery-expected", `Hasil yang diharapkan: ${entry.expected}`)
    );

    const form = createEl("form", "param-form");
    const inputs = {};
    const paramEntries = Object.entries(entry.params || {});

    for (const [pname, spec] of paramEntries) {
      const field = createEl("div", "param-field");
      const inputId = `param-${entry.id}-${pname}`;
      const label = createEl("label", "", `$${pname} (${spec.type})`);
      label.setAttribute("for", inputId);
      field.appendChild(label);

      let control;
      if (spec.type === "era") {
        control = document.createElement("select");
        for (const era of state.eras) {
          const opt = document.createElement("option");
          opt.value = era.id;
          opt.textContent = era.label;
          control.appendChild(opt);
        }
        control.value = spec.default;
      } else if (spec.type === "date") {
        control = document.createElement("input");
        control.type = "date";
        control.value = spec.default;
      } else {
        control = document.createElement("input");
        control.type = "text";
        control.value = spec.default;
      }
      control.id = inputId;
      control.name = pname;
      inputs[pname] = control;
      field.appendChild(control);
      form.appendChild(field);
    }

    const submitBtn = createEl("button", "btn btn-primary", "Jalankan query");
    submitBtn.type = "submit";
    form.appendChild(submitBtn);
    els.galleryDetail.appendChild(form);

    const cypherDetails = createEl("details", "cypher-details");
    cypherDetails.appendChild(createEl("summary", "", "Lihat teks Cypher"));
    const pre = createEl("pre", "cypher-code");
    pre.appendChild(createEl("code", "", entry.cypher));
    cypherDetails.appendChild(pre);
    els.galleryDetail.appendChild(cypherDetails);

    const resultBox = createEl("div", "gallery-result");
    els.galleryDetail.appendChild(resultBox);

    async function executeCurrent() {
      resultBox.innerHTML = "";
      resultBox.appendChild(createEl("p", "empty-hint", "Menjalankan query…"));

      const qs = new URLSearchParams();
      for (const [pname, control] of Object.entries(inputs)) {
        qs.set(pname, control.value.trim());
      }
      const queryPart = qs.toString() ? `?${qs.toString()}` : "";

      try {
        const rows = await apiGet(`/api/gallery/${encodeURIComponent(entry.id)}${queryPart}`);
        resultBox.innerHTML = "";

        if (entry.id === "g4" && rows.length > 0 && Array.isArray(rows[0].node_ids)) {
          const matchedCount = applyHighlight(rows[0].node_ids);
          const totalInPath = rows[0].node_ids.length;
          const noteText =
            matchedCount > 0
              ? `Jalur disorot pada graf (${matchedCount}/${totalInPath} tokoh tampil pada tanggal aktif).`
              : "Tokoh pada jalur ini belum muncul di snapshot tanggal/era aktif saat ini.";
          resultBox.appendChild(createEl("p", "path-note", noteText));
        }

        if (entry.id === "g7") {
          renderG7GroupedTable(rows, resultBox);
        } else {
          renderGenericTable(rows, resultBox);
        }
      } catch (err) {
        resultBox.innerHTML = "";
        resultBox.appendChild(createEl("div", "error-banner", err.message));
      }
    }

    form.addEventListener("submit", (evt) => {
      evt.preventDefault();
      executeCurrent();
    });

    executeCurrent();
  }

  function bindGlobalEvents() {
    els.dateSlider.addEventListener("input", () => {
      if (!state.currentEra) return;
      const offset = Number(els.dateSlider.value);
      const nextDate = addDays(state.currentEra.min, offset);
      syncDateUi(nextDate);
      scheduleGraphFetch(state.currentEra.id, nextDate, false);
    });

    els.dateInput.addEventListener("change", () => {
      if (!state.currentEra) return;
      const val = els.dateInput.value;
      if (!val) return;
      let clamped = val;
      if (clamped < state.currentEra.min) clamped = state.currentEra.min;
      if (clamped > state.currentEra.max) clamped = state.currentEra.max;
      syncDateUi(clamped);
      scheduleGraphFetch(state.currentEra.id, clamped, true);
    });

    els.toggleAncestors.addEventListener("change", () => {
      state.showAncestors = els.toggleAncestors.checked;
      applyGraphView({ forceRandomize: false, animate: true });
    });

    els.btnFit.addEventListener("click", () => {
      fitGraphViewport(true);
    });

    els.btnRelayout.addEventListener("click", () => {
      state.nodePositions.clear();
      applyGraphView({ forceRandomize: true, animate: false });
    });

    els.btnClearHighlight.addEventListener("click", () => {
      clearHighlight(true);
    });
  }

  async function bootstrap() {
    initCytoscape();
    bindGlobalEvents();

    try {
      const [eras, gallery] = await Promise.all([
        apiGet("/api/eras"),
        apiGet("/api/gallery")
      ]);

      state.eras = eras;
      state.gallery = gallery;

      els.eraSwitcher.innerHTML = "";
      for (const era of eras) {
        const btn = createEl("button", "era-btn", era.label);
        btn.type = "button";
        btn.dataset.era = era.id;
        btn.addEventListener("click", () => selectEra(era.id));
        els.eraSwitcher.appendChild(btn);
      }

      if (eras.length > 0) {
        selectEra(eras[0].id);
      }

      renderGalleryList();
      if (gallery.length > 0) {
        selectGalleryQuery(gallery[0].id);
      }
    } catch (err) {
      els.graphStatus.textContent = `Gagal inisialisasi: ${err.message}`;
    }
  }

  bootstrap();
})();
