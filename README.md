# History as Graph

**History as Graph** models historical relationships as a temporal property graph inside **Relate by Neo4j** (embedded graph database, single committed `.rl` file). Every dated relationship carries a `[from, to)` interval, a `source`, and a `certainty` level, so exploring "the world on date X" is a single Cypher query across two contrasting eras: **Europe (1815–1918)** and **Nusantara / Mataram partition (1740–1800)**.

![Nusantara on 13 February 1755 — Treaty of Giyanti partition and entity conflict panel](docs/img/nusantara-1755-02-13.png)

## Why a Graph, Why Relate

Historical politics are dense networks of overlapping kinship, succession, rule, alliances, and treaties that change over time. Modeling these relationships as a property graph lets us traverse multi-hop family ties (such as the "cousins' war" of 1914 or the uncle/nephew/son-in-law ties behind the 1755 Treaty of Giyanti) while filtering time directly on edge properties.

"The world on date X" is **not** WAL replay or database time-travel (see [D-03](docs/decisions.md)): dates are first-class data on edges using half-open intervals `[from, to)` (`to = null` means ongoing or unknown end). For example, [queries/g1-world-at.cypher](queries/g1-world-at.cypher):

```cypher
// G1: Dunia pada tanggal X — penguasa yang berlaku dan sekutu negaranya pada interval [from, to)
MATCH (p:Person)-[r:RULED]->(c:Country)
WHERE c.era = $era
  AND r.from <= date($d)
  AND (r.to IS NULL OR date($d) < r.to)
OPTIONAL MATCH (c)-[a:ALLIED_WITH]-(o:Country)
WHERE a.from <= date($d)
  AND (a.to IS NULL OR date($d) < a.to)
RETURN c.id AS country_id,
       c.name AS country,
       p.id AS ruler_id,
       p.name AS ruler,
       r.from AS ruled_from,
       r.to AS ruled_to,
       r.certainty AS certainty,
       r.from_certainty AS from_certainty,
       r.source AS source,
       collect(DISTINCT o.name) AS allies
ORDER BY country, ruler
```

## How Relate Is Used

- **Embedded, zero database server:** Runs in-process through the official Python package `relate-db==1.6.0`. All calls to `relate.connect` live in a single wrapper, [`hag/db.py`](hag/db.py).
- **Cypher queries & constraints:** Every graph snapshot ([`queries/graph-at.cypher`](queries/graph-at.cypher)) and all 7 gallery queries ([`queries/g1-world-at.cypher`](queries/g1-world-at.cypher)–[`g7-disputed.cypher`](queries/g7-disputed.cypher)) run directly in Relate using Cypher `date()` predicates, per-label `IS UNIQUE` constraints on `id`, `shortestPath` for family links (G4), and dynamic property inspection (`keys()`, `n[k]`, `r[k]`) to surface disputed fields (G7).
- **Thread-affine, single-process `.rl` handling:** Relate connections are thread-affine (`threadsafety=1`) and a `.rl` bundle can only be opened by one process at a time (verified facts in [`docs/relate-facts.md`](docs/relate-facts.md)). Therefore [`hag/serve.py`](hag/serve.py) uses Python's single-threaded `http.server.HTTPServer` (not `ThreadingHTTPServer`) and opens `data/history.rl` with `read_only=True` per HTTP request, closing it immediately after (~15.65 ms average open + G1 query + close on the full store).
- **Zero runtime network calls:** Both `hag.build` and `hag.serve` operate completely offline.

## Storage Mode

The database is committed as a single `.rl` bundle at **[`data/history.rl`](data/history.rl)** (**692,224 bytes / ~676 KB**). Choosing a single-file `.rl` store (see [D-02](docs/decisions.md)) makes the persistent graph portable, inspectable directly after `git clone`, and deterministically rebuildable from JSON in one command (`python -m hag.build`).

Store contents (matching `python -m hag.build`):

| Era | Nodes | Breakdown | Edges | Breakdown |
|---|---:|---|---:|---|
| `europe` (1815–1918) | **434** | `Person`: 346, `Dynasty`: 70, `Country`: 11, `Treaty`: 7 | **920** | `CHILD_OF`: 478, `MEMBER_OF`: 293, `MARRIED`: 81, `RULED`: 36, `SIGNED`: 21, `ALLIED_WITH`: 6, `HEIR_TO`: 5 |
| `nusantara` (1740–1800) | **17** | `Person`: 10, `Country`: 5, `Treaty`: 2 | **23** | `SIGNED`: 8, `CHILD_OF`: 7, `RULED`: 6, `MARRIED`: 1, `HEIR_TO`: 1 |
| **Total** | **451** | | **943** | |

## Quick Start

Requires **Python 3.11+**.

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m hag.serve
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m hag.serve
```

Then open **http://127.0.0.1:8000** (use `--port <N>` to change the port).

### Optional Commands

```bash
# Run the full test suite (68 tests)
python -m pytest -q

# Deterministically rebuild data/history.rl from JSON sources (offline, idempotent)
python -m hag.build

# Re-fetch frozen Europe data from Wikidata SPARQL (NOT needed to run; requires network; output already committed)
python -m hag.fetch_wikidata
```

## How Judges Can Inspect `data/history.rl`

### Option A — Python (works immediately inside the venv)

```python
import relate

db = relate.connect("data/history.rl", read_only=True)
try:
    rows = db.execute(
        "MATCH (p:Person)-[r:RULED]->(c:Country) "
        "WHERE c.era = 'nusantara' AND r.from <= date('1755-02-13') "
        "  AND (r.to IS NULL OR date('1755-02-13') < r.to) "
        "RETURN c.name AS country, p.name AS ruler, r.from AS since ORDER BY country"
    )
    for row in rows:
        print(row.to_dict())
finally:
    db.close()
```

### Option B — Relate CLI (verified with `Relate v1.6.0`)

After installing the official CLI (inspect the installer script at `https://relatedb.ai/install.sh` or `https://relatedb.ai/install.ps1` before running):

```bash
# Count nodes per era (read-only)
relate --database data/history.rl --read-only --mode table -c \
  "MATCH (n) RETURN n.era AS era, count(n) AS nodes ORDER BY era"

# Inspect rulers on the day of the Treaty of Giyanti (13 Feb 1755)
relate --database data/history.rl --read-only --mode table -c \
  "MATCH (p:Person)-[r:RULED]->(c:Country) WHERE c.era = 'nusantara' AND r.from <= date('1755-02-13') AND (r.to IS NULL OR date('1755-02-13') < r.to) RETURN c.name AS country, p.name AS ruler, r.from AS since ORDER BY country"
```

**Inspecting while `python -m hag.serve` is running:** Because the server opens `data/history.rl` in `read_only=True` mode per request and immediately closes it, one-shot `relate --database data/history.rl --read-only ...` commands succeed between HTTP requests. For an interactive CLI session alongside the running server without risking a single-process `.rl` lock collision, load the bundle into memory so the file is released right after open:

```bash
relate --load data/history.rl --mode table -c \
  "MATCH (n) RETURN n.era AS era, count(n) AS nodes ORDER BY era"
```

## The 7 Gallery Queries

All 7 queries are registered in [`queries/gallery.json`](queries/gallery.json), exposed in the web UI, and tested against `data/history.rl` in [`tests/test_gallery.py`](tests/test_gallery.py).

| ID | Era | Historical Question | Cypher |
|---|---|---|---|
| **G1** | `both` | Who rules each country and who are their active allies on a given date (`$era`, `$d`)? | [`queries/g1-world-at.cypher`](queries/g1-world-at.cypher) |
| **G2** | `europe` | Which European treaties are active on `$d`, who signed them, and what is their certainty? | [`queries/g2-treaties-active.cypher`](queries/g2-treaties-active.cypher) |
| **G3** | `europe` | Who are the active rulers and heirs apparent (`HEIR_TO`) per European country on `$d`? | [`queries/g3-rulers-heirs.cypher`](queries/g3-rulers-heirs.cypher) |
| **G4** | `europe` | What is the shortest family path (`CHILD_OF\|MARRIED`, max 6 hops) between two figures (`$a`, `$b`)? | [`queries/g4-family-path.cypher`](queries/g4-family-path.cypher) |
| **G5** | `nusantara` | Who are Pakubuwono III's uncles via Amangkurat IV, and which uncle signed the Treaty of Giyanti? | [`queries/g5-giyanti-family.cypher`](queries/g5-giyanti-family.cypher) |
| **G6** | `nusantara` | What is the dual family relationship between Raden Mas Said (Mangkunegara I) and Mangkubumi (Hamengkubuwono I)? | [`queries/g6-said-mangkubumi.cypher`](queries/g6-said-mangkubumi.cypher) |
| **G7** | `both` | Which facts or date fields are marked `low` or `disputed` in `$era`, with their conflict notes and sources? | [`queries/g7-disputed.cypher`](queries/g7-disputed.cypher) |

## Data & Provenance

- **Europe (Wikidata frozen snapshot):** Fetched via SPARQL from `https://query.wikidata.org/sparql` on **`2026-12-11T09:50:01Z`** and frozen in [`data/frozen/europe.json`](data/frozen/europe.json). All 6 SPARQL queries are preserved in [`hag/sparql/`](hag/sparql/). Wikidata structured data is licensed under **CC0 1.0**.
- **Curated datasets ([`data/curated/europe_curated.json`](data/curated/europe_curated.json), [`data/curated/nusantara.json`](data/curated/nusantara.json)):** Cover facts absent from Wikidata (`HEIR_TO`, pairwise `ALLIED_WITH`, treaty end dates for Europe; Mataram partition rulers, treaties, and kinship for Nusantara). Every node and edge carries explicit `source` and `certainty` (`high` | `medium` | `low` | `disputed`) plus date precision (`day` | `month` | `year`). English Wikipedia articles are cited as source URLs only (CC BY-SA); no article prose is copied.
- **Disputed dates & conflicting sources:** Conflicts are never silently resolved. One value is stored alongside `<field>_certainty: "disputed"` and `<field>_note` listing competing versions and sources (for example, Hamengkubuwono I's birth date and the Treaty of Salatiga date), displayed in the entity panel and aggregated in query **G7**.
- **Frontend graph library:** **Cytoscape.js `3.35.1`** (MIT License), vendored locally under [`static/vendor/`](static/vendor/) with its [`LICENSE`](static/vendor/LICENSE) (see [D-07](docs/decisions.md)). No external CDNs or web fonts are loaded at runtime.

## Limitations

- **Europe 6-great-powers cutoff ([Q-07](docs/open-questions.md)):** Only the six major WWI-era offices/polities were seeded, so France before 1848 (French monarchs) and Prussia before 1871 have no `RULED` edges in the dataset.
- **Nusantara scope:** Covers only the core Mataram partition (Mataram → Surakarta, Yogyakarta, Mangkunegaran, plus VOC) for 1740–1800. Other Nusantara polities and `War`/`Battle` nodes are out of scope for v1.
- **Missing maternal lines:** Mothers are recorded only when explicitly sourced. In the Nusantara era none are, so every `CHILD_OF` link there is paternal (`parent_role: "father"`).
- **Dropped undatable Wikidata marriages:** 32 `MARRIED` statements returned by Wikidata lacked a start date (`P580`) and were dropped during fetch (along with 1 person lacking an English label).
- **Anachronistic Wikidata signatories preserved as `disputed`:** 3 `SIGNED` edges from Wikidata name a signatory that did not exist or was not in office on the treaty date (two polities, one president); they are flagged `certainty: "disputed"` with explanatory notes rather than silently deleted.
- **Frozen data & dense 1914 layout:** Data is frozen at build time (not live-synced with Wikidata). On `1914-06-28`, the Europe snapshot reaches 132 nodes / 176 edges (including 2-generation ancestors), making the canvas denser than the Nusantara view—use zoom/pan or query **G4** to highlight family paths.

## Project Structure

```text
hag/            Python package: db.py (only relate.connect), validate.py,
                fetch_wikidata.py (+ sparql/*.rq), build.py, queries.py, serve.py
queries/        7 gallery .cypher queries, gallery.json, and graph-at.cypher
static/         Single-page UI (index.html, app.js, style.css) + vendor/ Cytoscape.js
data/frozen/    Frozen Wikidata snapshot (europe.json)
data/curated/   Hand-curated sourced JSON (europe_curated.json, nusantara.json)
data/history.rl Committed single-file Relate store (~676 KB)
tests/          Pytest suite covering schema validation, data, build, gallery, and server
docs/           Requirements, design, verified Relate facts, ADRs, progress, screenshot
```

Run the test suite with:

```bash
python -m pytest -q
```
