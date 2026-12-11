# Demo video script (target 1:50, hard limit 2:00)

Language: English UI (default). Window ≈ 1280×800 or larger, browser zoom 100%.
Narration ≈ 230 words (≈ 125 words/min). Every claim below matches the committed data and tests.

## Before recording
1. `python -m hag.serve` → open http://127.0.0.1:8000 (UI starts in English; `?lang=en` if needed).
2. Open a terminal in the repo root with the `relate` CLI available (verified in T-08).
3. Close other tabs/notifications. Do a full dry run once; the graph layout animates for ~0.3 s after each date change.

## Shot list

| Time | On screen (action) | Narration |
|---|---|---|
| 0:00–0:12 | Title area of the page, Europe era, 28 June 1914. | "History is relationships that change over time: who rules, who is allied, who is related. Tables and timelines lose that. History as Graph stores it as a dated property graph in Relate by Neo4j." |
| 0:12–0:27 | Terminal: `relate --database data/history.rl --read-only --mode table -c "MATCH (n) RETURN n.era AS era, count(n) AS nodes ORDER BY era"` → europe 434, nusantara 17. | "The whole database is one committed file, `data/history.rl`, embedded — no database server. Anyone can open it with the Relate CLI or Python and query it with Cypher." |
| 0:27–0:50 | Browser, Europe. Click key date **1815-06-18 · Waterloo (1815)**, then **1871-01-18 · German Empire (1871)**, then **1914-06-28 · Sarajevo (28 Jun 1914)**. Let the graph settle each time. | "Every edge carries a from–to interval, a source, and a certainty. Moving the slider runs one Cypher query: give me every relationship valid on this date. In 1815 there is an Austrian Empire; in 1871 the German Empire appears; on the day of Sarajevo we see six rulers, their heirs, and the alliances in force." |
| 0:50–1:05 | Scroll to **Cypher Query Gallery** → **G4 · Shortest family path** → **Run query** (defaults George V → Wilhelm II). Path highlights on the graph. Open **View Cypher query** briefly. | "Graph queries answer what timelines can't. `shortestPath` shows George V and Wilhelm II are first cousins through Queen Victoria — four hops." |
| 1:05–1:25 | Switch era to **Nusantara (1740–1800)**. Click **1755-02-12 · Day before Giyanti**, then **1755-02-13 · Treaty of Giyanti**. | "Same model, a second era: Java in 1755. One day before the Treaty of Giyanti, Pakubuwono III rules Mataram. On the 13th of February the kingdom splits: Surakarta and Yogyakarta, with the VOC as signatory." |
| 1:25–1:40 | Click node **Hamengkubuwono I** → entity panel (aliases, disputed birth date with three versions, Wikidata source link). | "The founder of Yogyakarta is Pakubuwono III's uncle. Three sources give three birth dates, so we store one, mark it disputed, and keep every version with its source. Nothing is silently resolved." |
| 1:40–1:50 | Gallery **G6 · Raden Mas Said's ties to Mangkubumi** → **Run query** → two rows, `relation` = `keponakan` (nephew) and `menantu` (son-in-law); these values come from the Cypher text and are not translated. | "And Raden Mas Said is both his nephew and his son-in-law — two paths, one query." |
| 1:50–2:00 | Back to the full page or README on GitHub (repo URL visible). | "Embedded Relate, one `.rl` file, Cypher with dated edges. History as Graph." |

## Do not say / show
- Do not claim "time travel via WAL replay" (D-03) — the date view is a query predicate.
- Do not say Nicholas II is Victoria's grandson (he is not; G4 for George V–Nicholas II goes through the Danish line).
- Avoid zooming into the 1914 signatories of the 1839 Treaty of London (French Second Republic etc.): correct data, confusing on screen.
- The conflict notes in the Nusantara panel are in Indonesian (data is not translated); keep the panel on screen briefly.
