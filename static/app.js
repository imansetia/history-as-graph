(function () {
  "use strict";

  const MS_PER_DAY = 86400000;
  const SLIDER_DEBOUNCE_MS = 250;
  const DENSE_GRAPH_NODE_THRESHOLD = 40;
  const LANG_STORAGE_KEY = "hag_lang";

  const I18N = {
    en: {
      subtitle: "Explore dated historical graphs from a local Relate store",
      aria_select_era: "Select era",
      aria_language: "Language",
      aria_date_controls: "Date controls",
      aria_date_slider: "Scrub date",
      aria_graph_view: "Graph view",
      aria_graph_canvas: "Historical graph canvas",
      aria_legend: "Graph legend",
      aria_node_detail: "Entity details",
      aria_gallery: "Cypher query gallery",
      aria_gallery_list: "Gallery query list",
      active_date: "Active date",
      pick_date: "Pick date",
      loading: "Loading…",
      key_dates: "Key dates:",
      graph_title: "Relationship Graph",
      show_ancestors: "Show ancestors (2 generations)",
      clear_highlight: "Clear highlight",
      fit_view: "Fit view",
      relayout: "Re-layout",
      legend_nodes: "Nodes:",
      legend_roles: "Roles:",
      legend_edges: "Edges:",
      legend_disputed: "Disputed / low",
      role_core: "Core (rulers, heirs, polities, treaties)",
      role_signer: "Signatory",
      role_ancestor: "Ancestor (dense graphs: zoom / hover for label)",
      inspector_title: "Entity Details",
      inspector_empty:
        "Click a node on the graph to inspect its properties, aliases, source, certainty level, and conflict notes.",
      gallery_title: "Cypher Query Gallery",
      gallery_meta: "7 verified queries run directly against the Relate store",
      gallery_empty:
        "Select a query on the left to inspect its parameters, Cypher text, and results.",
      loading_graph: "Loading graph…",
      load_failed: "Failed to load: {msg}",
      init_failed: "Initialization failed: {msg}",
      request_failed: "Request failed ({status})",
      loading_node: "Loading entity details…",
      aliases_heading: "Other names / titles",
      conflict_heading: "Conflict / uncertainty notes",
      note_field: "note",
      properties_heading: "Properties",
      relations_heading: "Relationships ({count})",
      no_relations: "No recorded relationships.",
      range_label: "Range: {from} – {to}",
      ongoing_unknown: "ongoing / unknown",
      date_label: "Date: {date}",
      basis_label: "Basis: {val}",
      parent_role_label: "Parent role: {val}",
      position_label: "Position: {val}",
      treaty_label: "Treaty: {val}",
      source_prefix: "Source: ",
      expected_prefix: "Expected result: {text}",
      run_query: "Run query",
      view_cypher: "View Cypher query",
      running_query: "Running query…",
      path_highlighted: "Path highlighted on graph ({matched}/{total} figures visible on active date).",
      path_not_visible: "Figures on this path do not appear in the active date/era snapshot.",
      rows_summary: "{count} result rows",
      no_matching_rows: "No matching rows.",
      g7_summary: "{entities} entities ({rows} disputed field/fact rows)",
      g7_col_entity: "Entity",
      g7_col_type: "Type",
      g7_col_fields: "Disputed field(s)",
      g7_col_notes: "Conflict note(s)",
      g7_col_source: "Source",
      bool_yes: "Yes",
      bool_no: "No",
      stats_edges_all: "{shown} edges",
      stats_edges_part: "{shown}/{total} edges",
      stats_line: "{shown} shown · {total} total ({edges})",
      era_both: "both",
      months_short: [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
      ],
      months_long: [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
      ],
      prop_labels: {
        born: "Born",
        died: "Died",
        from: "From",
        to: "To",
        signed: "Signed",
        date: "Date",
        era: "Era",
        source: "Source",
        title: "Title",
        type: "Type"
      }
    },
    id: {
      subtitle: "Eksplorasi graf sejarah bertanggal dari store Relate lokal",
      aria_select_era: "Pilih era",
      aria_language: "Bahasa",
      aria_date_controls: "Kontrol tanggal",
      aria_date_slider: "Geser tanggal",
      aria_graph_view: "Tampilan graf",
      aria_graph_canvas: "Kanvas graf sejarah",
      aria_legend: "Legenda graf",
      aria_node_detail: "Detail entitas",
      aria_gallery: "Galeri query Cypher",
      aria_gallery_list: "Daftar query galeri",
      active_date: "Tanggal aktif",
      pick_date: "Pilih tanggal",
      loading: "Memuat…",
      key_dates: "Tanggal kunci:",
      graph_title: "Graf Relasi",
      show_ancestors: "Tampilkan leluhur (2 generasi)",
      clear_highlight: "Hapus sorotan",
      fit_view: "Sesuaikan",
      relayout: "Tata ulang",
      legend_nodes: "Node:",
      legend_roles: "Peran:",
      legend_edges: "Relasi:",
      legend_disputed: "Disputed / low",
      role_core: "Inti (penguasa, pewaris, negara, traktat)",
      role_signer: "Penandatangan",
      role_ancestor: "Leluhur (graf padat: zoom / hover untuk label)",
      inspector_title: "Detail Entitas",
      inspector_empty:
        "Klik salah satu node pada graf untuk melihat properti, nama lain, sumber, tingkat kepastian, dan catatan konflik tanggal.",
      gallery_title: "Galeri Query Cypher",
      gallery_meta: "7 query teruji langsung terhadap store Relate",
      gallery_empty:
        "Pilih salah satu query di sebelah kiri untuk melihat parameter, teks Cypher, dan hasilnya.",
      loading_graph: "Memuat graf…",
      load_failed: "Gagal memuat: {msg}",
      init_failed: "Gagal inisialisasi: {msg}",
      request_failed: "Request gagal ({status})",
      loading_node: "Memuat detail entitas…",
      aliases_heading: "Nama / gelar lain",
      conflict_heading: "Catatan konflik / ketidakpastian",
      note_field: "catatan",
      properties_heading: "Properti",
      relations_heading: "Relasi ({count})",
      no_relations: "Tidak ada relasi tercatat.",
      range_label: "Rentang: {from} – {to}",
      ongoing_unknown: "berlanjut / tidak diketahui",
      date_label: "Tanggal: {date}",
      basis_label: "Dasar: {val}",
      parent_role_label: "Peran orang tua: {val}",
      position_label: "Jabatan: {val}",
      treaty_label: "Perjanjian: {val}",
      source_prefix: "Sumber: ",
      expected_prefix: "Hasil yang diharapkan: {text}",
      run_query: "Jalankan query",
      view_cypher: "Lihat teks Cypher",
      running_query: "Menjalankan query…",
      path_highlighted: "Jalur disorot pada graf ({matched}/{total} tokoh tampil pada tanggal aktif).",
      path_not_visible: "Tokoh pada jalur ini belum muncul di snapshot tanggal/era aktif saat ini.",
      rows_summary: "{count} baris hasil",
      no_matching_rows: "Tidak ada baris yang cocok.",
      g7_summary: "{entities} entitas ({rows} baris field/fakta yang diperdebatkan)",
      g7_col_entity: "Entitas",
      g7_col_type: "Tipe",
      g7_col_fields: "Field diperdebatkan",
      g7_col_notes: "Catatan konflik",
      g7_col_source: "Sumber",
      bool_yes: "Ya",
      bool_no: "Tidak",
      stats_edges_all: "{shown} relasi",
      stats_edges_part: "{shown}/{total} relasi",
      stats_line: "{shown} ditampilkan · {total} total ({edges})",
      era_both: "keduanya",
      months_short: [
        "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
        "Jul", "Agu", "Sep", "Okt", "Nov", "Des"
      ],
      months_long: [
        "Januari", "Februari", "Maret", "April", "Mei", "Juni",
        "Juli", "Agustus", "September", "Oktober", "November", "Desember"
      ],
      prop_labels: {
        born: "Lahir",
        died: "Wafat",
        from: "Mulai",
        to: "Hingga",
        signed: "Ditandatangani",
        date: "Tanggal",
        era: "Era",
        source: "Sumber",
        title: "Judul",
        type: "Tipe"
      }
    }
  };

  function normalizeLang(raw) {
    if (typeof raw !== "string") return null;
    const lowered = raw.trim().toLowerCase();
    return lowered === "en" || lowered === "id" ? lowered : null;
  }

  function readStoredLang() {
    try {
      return normalizeLang(window.localStorage.getItem(LANG_STORAGE_KEY));
    } catch (_) {
      return null;
    }
  }

  function writeStoredLang(lang) {
    try {
      window.localStorage.setItem(LANG_STORAGE_KEY, lang);
    } catch (_) {
      // ignore storage restrictions
    }
  }

  function resolveInitialLang() {
    const fromUrl = normalizeLang(new URLSearchParams(window.location.search).get("lang"));
    if (fromUrl) {
      writeStoredLang(fromUrl);
      return fromUrl;
    }
    return readStoredLang() || "en";
  }

  const state = {
    lang: resolveInitialLang(),
    eras: [],
    currentEra: null,
    currentDate: null,
    currentNode: null,
    gallery: [],
    activeGalleryId: null,
    activeGalleryInputs: {},
    activeGalleryRows: null,
    activeGalleryError: null,
    activeGalleryMatchInfo: null,
    cy: null,
    graphRequestSeq: 0,
    graphAbort: null,
    sliderTimer: null,
    highlightedIds: null,
    rawGraphData: null,
    lastGraphCounts: null,
    showAncestors: false,
    nodePositions: new Map(),
    activeLayout: null
  };

  const els = {
    eraSwitcher: document.getElementById("era-switcher"),
    langSwitcher: document.getElementById("lang-switcher"),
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

  function dict() {
    return I18N[state.lang] || I18N.en;
  }

  function t(key, vars) {
    const table = dict();
    const raw = table[key] !== undefined ? table[key] : I18N.en[key] || key;
    if (!vars) return raw;
    return String(raw).replace(/\{(\w+)\}/g, (_, k) =>
      vars[k] !== undefined && vars[k] !== null ? String(vars[k]) : ""
    );
  }

  function eraLabel(era) {
    if (!era) return "";
    if (state.lang === "en") return era.label_en || era.label || era.id;
    return era.label_id || era.label || era.id;
  }

  function keyDateLabel(kd) {
    if (!kd) return "";
    if (state.lang === "en") return kd.label_en || kd.label || kd.date;
    return kd.label_id || kd.label || kd.date;
  }

  function galleryField(entry, base) {
    if (!entry) return "";
    if (state.lang === "en") return entry[`${base}_en`] || entry[base] || "";
    return entry[base] || entry[`${base}_en`] || "";
  }

  function galleryEraBadgeText(eraCode) {
    if (eraCode === "both") return t("era_both");
    const found = state.eras.find((e) => e.id === eraCode);
    if (found) return eraLabel(found).split(" (")[0];
    return eraCode;
  }

  function propDisplayLabel(key) {
    const map = dict().prop_labels || {};
    return map[key] || key;
  }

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
    const months = dict().months_long;
    return `${parts[2]} ${months[parts[1] - 1]} ${parts[0]}`;
  }

  function formatDateWithPrecision(iso, precision) {
    if (!iso) return "—";
    const parts = String(iso).split("-").map(Number);
    if (parts.length !== 3 || parts.some(Number.isNaN)) return String(iso);
    const [year, month, day] = parts;
    if (precision === "year") {
      return `c. ${year}`;
    }
    const months = dict().months_short;
    if (precision === "month") {
      return `${months[month - 1]} ${year}`;
    }
    return `${day} ${months[month - 1]} ${year}`;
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
      throw new Error(data.error || t("request_failed", { status: res.status }));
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
        selector: 'node[styleRole = "inti"]',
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
        selector: 'node[styleRole = "inti"][label = "Country"]',
        style: {
          "width": 46,
          "height": 34,
          "font-size": 17.5
        }
      },
      {
        selector: 'node[styleRole = "inti"][label = "Treaty"]',
        style: {
          "width": 34,
          "height": 34,
          "font-size": 15
        }
      },
      {
        selector: 'node[styleRole = "penandatangan"]',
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
        selector: 'node[styleRole = "normal"]',
        style: {
          "width": 28,
          "height": 28,
          "opacity": 1,
          "font-size": 14.5,
          "font-weight": 600,
          "color": "#1f2428",
          "min-zoomed-font-size": 0,
          "text-outline-width": 2.5,
          "text-background-opacity": 0.93,
          "z-index": 6
        }
      },
      {
        selector: 'node[styleRole = "leluhur"]',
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

  function updateGraphStats() {
    const c = state.lastGraphCounts;
    if (!c) {
      els.graphStats.textContent = t("loading");
      return;
    }
    const edgeSummary =
      c.shownEdges === c.totalEdges
        ? t("stats_edges_all", { shown: c.shownEdges })
        : t("stats_edges_part", { shown: c.shownEdges, total: c.totalEdges });
    els.graphStats.textContent = t("stats_line", {
      shown: c.shownNodes,
      total: c.totalNodes,
      edges: edgeSummary
    });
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

    const isDenseGraph = data.nodes.length > DENSE_GRAPH_NODE_THRESHOLD;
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
      const styleRole = isDenseGraph ? role : role === "leluhur" ? "normal" : role;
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
          role,
          styleRole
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
      if (isDenseGraph && touchesAncestor) classes.push("ancestry-edge");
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

    state.lastGraphCounts = {
      shownNodes: visibleNodes.length,
      totalNodes: data.nodes.length,
      shownEdges: visibleEdges.length,
      totalEdges: data.edges.length
    };
    updateGraphStats();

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
    els.graphStatus.textContent = t("loading_graph");

    try {
      const qs = new URLSearchParams({ era: eraId, date: dateIso });
      const data = await apiGet(`/api/graph?${qs.toString()}`, controller.signal);
      if (seq !== state.graphRequestSeq) return;
      renderGraphData(data);
      els.graphStatus.textContent = "";
    } catch (err) {
      if (err.name === "AbortError") return;
      els.graphStatus.textContent = t("load_failed", { msg: err.message });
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

  function updateEraSwitcherLabels() {
    for (const btn of els.eraSwitcher.querySelectorAll(".era-btn")) {
      const era = state.eras.find((e) => e.id === btn.dataset.era);
      if (era) {
        btn.textContent = eraLabel(era);
      }
    }
  }

  function updateKeyDateLabels() {
    const era = state.currentEra;
    if (!era) return;
    for (const btn of els.keyDates.querySelectorAll(".key-date-btn")) {
      const kd = era.key_dates.find((item) => item.date === btn.dataset.date);
      if (kd) {
        btn.textContent = `${kd.date} · ${keyDateLabel(kd)}`;
      }
    }
  }

  function selectEra(eraId) {
    const era = state.eras.find((e) => e.id === eraId);
    if (!era) return;
    state.currentEra = era;
    state.rawGraphData = null;
    state.lastGraphCounts = null;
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
      const btn = createEl("button", "key-date-btn", `${kd.date} · ${keyDateLabel(kd)}`);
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
        field: t("note_field"),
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

  function renderEmptyNodePanel() {
    els.nodePanel.innerHTML = "";
    els.nodePanel.appendChild(createEl("p", "empty-hint", t("inspector_empty")));
  }

  function renderNodeDetail(node) {
    state.currentNode = node;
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
      aliasBlock.appendChild(createEl("h3", "", t("aliases_heading")));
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
      noteBlock.appendChild(createEl("h3", "", t("conflict_heading")));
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
    propBlock.appendChild(createEl("h3", "", t("properties_heading")));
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
      tr.appendChild(createEl("th", "", propDisplayLabel(key)));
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
    edgeBlock.appendChild(createEl("h3", "", t("relations_heading", { count: edges.length })));

    if (edges.length === 0) {
      edgeBlock.appendChild(createEl("p", "empty-hint", t("no_relations")));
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
            : t("ongoing_unknown");
          meta.appendChild(createEl("div", "", t("range_label", { from: fromText, to: toText })));
        } else if (edge.date) {
          meta.appendChild(
            createEl(
              "div",
              "",
              t("date_label", { date: formatDateWithPrecision(edge.date, edge.date_precision) })
            )
          );
        }

        if (edge.basis) {
          meta.appendChild(createEl("div", "", t("basis_label", { val: edge.basis })));
        }
        if (edge.parent_role) {
          meta.appendChild(createEl("div", "", t("parent_role_label", { val: edge.parent_role })));
        }
        if (edge.position) {
          meta.appendChild(createEl("div", "", t("position_label", { val: edge.position })));
        }
        if (edge.treaty_id) {
          meta.appendChild(createEl("div", "", t("treaty_label", { val: edge.treaty_id })));
        }

        if (edge.source) {
          const srcDiv = createEl("div", "");
          srcDiv.appendChild(document.createTextNode(t("source_prefix")));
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
    els.nodePanel.appendChild(createEl("p", "empty-hint", t("loading_node")));
    try {
      const qs = new URLSearchParams({ id: nodeId });
      const node = await apiGet(`/api/node?${qs.toString()}`);
      renderNodeDetail(node);
    } catch (err) {
      state.currentNode = null;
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
      const active = item.id === state.activeGalleryId;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");

      const top = createEl("div", "gallery-item-top");
      top.appendChild(createEl("span", "gallery-item-id", item.id.toUpperCase()));
      top.appendChild(createEl("span", "gallery-item-era", galleryEraBadgeText(item.era)));
      btn.appendChild(top);

      btn.appendChild(createEl("span", "gallery-item-title", galleryField(item, "title")));
      btn.appendChild(createEl("span", "gallery-item-question", galleryField(item, "question")));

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
      frag.appendChild(document.createTextNode(val ? t("bool_yes") : t("bool_no")));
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
        t("g7_summary", { entities: grouped.length, rows: rows.length })
      )
    );

    const wrap = createEl("div", "result-table-wrap");
    const table = createEl("table", "result-table");
    const thead = document.createElement("thead");
    const htr = document.createElement("tr");
    const headings = [
      t("g7_col_entity"),
      t("g7_col_type"),
      t("g7_col_fields"),
      t("g7_col_notes"),
      t("g7_col_source")
    ];
    for (const heading of headings) {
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
    container.appendChild(createEl("p", "result-summary", t("rows_summary", { count: rows.length })));
    if (rows.length === 0) {
      container.appendChild(createEl("p", "empty-hint", t("no_matching_rows")));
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

  function renderGalleryResults(entry, resultBox) {
    resultBox.innerHTML = "";
    if (state.activeGalleryError) {
      resultBox.appendChild(createEl("div", "error-banner", state.activeGalleryError));
      return;
    }
    const rows = state.activeGalleryRows;
    if (!rows) return;

    if (entry.id === "g4" && state.activeGalleryMatchInfo) {
      const info = state.activeGalleryMatchInfo;
      const noteText =
        info.matchedCount > 0
          ? t("path_highlighted", { matched: info.matchedCount, total: info.totalInPath })
          : t("path_not_visible");
      resultBox.appendChild(createEl("p", "path-note", noteText));
    }

    if (entry.id === "g7") {
      renderG7GroupedTable(rows, resultBox);
    } else {
      renderGenericTable(rows, resultBox);
    }
  }

  function renderGalleryDetail(entry, opts) {
    const options = opts || {};
    const preserveInputs = Boolean(options.preserveInputs);
    const reExecute = options.reExecute !== false;

    const existingDetails = els.galleryDetail.querySelector(".cypher-details");
    const wasCypherOpen = preserveInputs && existingDetails ? existingDetails.open : false;
    const savedValues = {};
    if (preserveInputs) {
      for (const [pname, control] of Object.entries(state.activeGalleryInputs || {})) {
        savedValues[pname] = control.value;
      }
    }

    for (const btn of els.galleryList.querySelectorAll(".gallery-item")) {
      const active = btn.dataset.gid === entry.id;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
    }

    els.galleryDetail.innerHTML = "";
    els.galleryDetail.appendChild(
      createEl("h3", "", `${entry.id.toUpperCase()} — ${galleryField(entry, "title")}`)
    );
    els.galleryDetail.appendChild(createEl("p", "gallery-question", galleryField(entry, "question")));
    els.galleryDetail.appendChild(
      createEl(
        "p",
        "gallery-expected",
        t("expected_prefix", { text: galleryField(entry, "expected") })
      )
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
          opt.textContent = eraLabel(era);
          control.appendChild(opt);
        }
        control.value = savedValues[pname] !== undefined ? savedValues[pname] : spec.default;
      } else if (spec.type === "date") {
        control = document.createElement("input");
        control.type = "date";
        control.value = savedValues[pname] !== undefined ? savedValues[pname] : spec.default;
      } else {
        control = document.createElement("input");
        control.type = "text";
        control.value = savedValues[pname] !== undefined ? savedValues[pname] : spec.default;
      }
      control.id = inputId;
      control.name = pname;
      inputs[pname] = control;
      field.appendChild(control);
      form.appendChild(field);
    }
    state.activeGalleryInputs = inputs;

    const submitBtn = createEl("button", "btn btn-primary", t("run_query"));
    submitBtn.type = "submit";
    form.appendChild(submitBtn);
    els.galleryDetail.appendChild(form);

    const cypherDetails = createEl("details", "cypher-details");
    cypherDetails.open = wasCypherOpen;
    cypherDetails.appendChild(createEl("summary", "", t("view_cypher")));
    const pre = createEl("pre", "cypher-code");
    pre.appendChild(createEl("code", "", entry.cypher));
    cypherDetails.appendChild(pre);
    els.galleryDetail.appendChild(cypherDetails);

    const resultBox = createEl("div", "gallery-result");
    els.galleryDetail.appendChild(resultBox);

    async function executeCurrent() {
      resultBox.innerHTML = "";
      resultBox.appendChild(createEl("p", "empty-hint", t("running_query")));
      state.activeGalleryRows = null;
      state.activeGalleryError = null;
      state.activeGalleryMatchInfo = null;

      const qs = new URLSearchParams();
      for (const [pname, control] of Object.entries(inputs)) {
        qs.set(pname, control.value.trim());
      }
      const queryPart = qs.toString() ? `?${qs.toString()}` : "";

      try {
        const rows = await apiGet(`/api/gallery/${encodeURIComponent(entry.id)}${queryPart}`);
        if (state.activeGalleryId !== entry.id) return;
        state.activeGalleryRows = rows;

        if (entry.id === "g4" && rows.length > 0 && Array.isArray(rows[0].node_ids)) {
          const matchedCount = applyHighlight(rows[0].node_ids);
          state.activeGalleryMatchInfo = {
            matchedCount,
            totalInPath: rows[0].node_ids.length
          };
        }

        renderGalleryResults(entry, resultBox);
      } catch (err) {
        if (state.activeGalleryId !== entry.id) return;
        state.activeGalleryError = err.message;
        renderGalleryResults(entry, resultBox);
      }
    }

    form.addEventListener("submit", (evt) => {
      evt.preventDefault();
      executeCurrent();
    });

    if (reExecute) {
      executeCurrent();
    } else {
      renderGalleryResults(entry, resultBox);
    }
  }

  function selectGalleryQuery(gid) {
    const entry = state.gallery.find((g) => g.id === gid);
    if (!entry) return;
    state.activeGalleryId = entry.id;
    state.activeGalleryRows = null;
    state.activeGalleryError = null;
    state.activeGalleryMatchInfo = null;
    renderGalleryDetail(entry, { preserveInputs: false, reExecute: true });
  }

  function applyStaticLanguageUi() {
    document.documentElement.lang = state.lang;

    if (els.langSwitcher) {
      for (const btn of els.langSwitcher.querySelectorAll(".lang-btn")) {
        const active = btn.dataset.lang === state.lang;
        btn.classList.toggle("active", active);
        btn.setAttribute("aria-pressed", active ? "true" : "false");
      }
    }

    for (const el of document.querySelectorAll("[data-i18n]")) {
      const key = el.getAttribute("data-i18n");
      if (key) el.textContent = t(key);
    }

    for (const el of document.querySelectorAll("[data-i18n-aria]")) {
      const key = el.getAttribute("data-i18n-aria");
      if (key) el.setAttribute("aria-label", t(key));
    }
  }

  function setLanguage(nextLang) {
    const normalized = normalizeLang(nextLang);
    if (!normalized) return;
    state.lang = normalized;
    writeStoredLang(normalized);

    applyStaticLanguageUi();
    updateEraSwitcherLabels();
    if (state.currentDate) {
      els.activeDateDisplay.textContent = formatDisplayDateLong(state.currentDate);
    }
    updateKeyDateLabels();
    updateGraphStats();

    if (state.currentNode) {
      renderNodeDetail(state.currentNode);
    } else {
      renderEmptyNodePanel();
    }

    if (state.gallery.length > 0) {
      renderGalleryList();
      const activeEntry = state.gallery.find((g) => g.id === state.activeGalleryId);
      if (activeEntry) {
        renderGalleryDetail(activeEntry, { preserveInputs: true, reExecute: false });
      }
    }
  }

  function bindGlobalEvents() {
    if (els.langSwitcher) {
      for (const btn of els.langSwitcher.querySelectorAll(".lang-btn")) {
        btn.addEventListener("click", () => {
          setLanguage(btn.dataset.lang);
        });
      }
    }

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
    applyStaticLanguageUi();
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
        const btn = createEl("button", "era-btn", eraLabel(era));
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
      els.graphStatus.textContent = t("init_failed", { msg: err.message });
    }
  }

  bootstrap();
})();
