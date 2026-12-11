# Desain

## Struktur repo (target)
```
hag/            paket Python
  db.py         open_db(path, read_only) — satu-satunya tempat relate.connect dipanggil
  build.py      python -m hag.build : JSON → data/history.rl
  fetch_wikidata.py  python -m hag.fetch_wikidata : SPARQL → data/frozen/*.json (dijalankan sekali, hasil di-commit)
  queries.py    memuat queries/*.cypher + metadata
  serve.py      python -m hag.serve : http.server + API JSON + static/
queries/        7 file .cypher + gallery.json (judul, deskripsi, params)
static/         index.html, app.js, style.css (graf: library JS via CDN atau vendored)
data/frozen/    JSON beku Wikidata (di-commit)
data/curated/   nusantara.json (di-commit)
data/history.rl store hasil build (di-commit)
tests/
docs/
```

## Skema — DRAFT (wajib direkonsiliasi dengan `docs/research/` saat file itu masuk)
Node: label tipe + properti umum.
| Label | Properti wajib | Catatan |
|---|---|---|
| `Person` | `id`, `name`, `era`, `source`, `certainty` | `id` = QID Wikidata (`Q517`) atau `nus:<slug>` |
| `Polity` | sama | negara/kerajaan/kesultanan/VOC |
| `Event` | sama + `date`, `date_precision` | perang, perjanjian (Giyanti) |
| `Place` | sama | opsional; hanya jika query galeri butuh |

`era` ∈ {`europe`, `nusantara`}. Opsional: `description`, `source_url`, `wikidata`.

Relasi (semua punya `from`, `to`, `from_precision`, `to_precision`, `source`, `certainty`):
`RULER_OF` (Person→Polity), `PART_OF` (Polity→Polity), `ALLIED_WITH`, `AT_WAR_WITH` (Polity↔Polity, simpan satu arah, query tanpa arah),
`SUCCEEDED` (Polity→Polity), `PARTICIPANT_IN` (Person|Polity→Event), `PARENT_OF`/`SPOUSE_OF` (Person→Person, jika dibutuhkan).

Indeks/constraint: pastikan `id` unik per label (cek sintaks constraint yang didukung Relate; jika tidak, cek uniknya di build + tes).

## Semantik tanggal
- Interval setengah terbuka `[from, to)`. `to = null` = tidak diketahui/berlanjut.
- Presisi `year` → simpan `from` = 1 Jan tahun itu, `to` = 1 Jan tahun berikutnya (untuk `to` yang hanya tahun). Tampilkan presisi di UI.
- Overlap itu nyata (mis. Louis XVIII vs Napoleon 1815). Jangan "membersihkan" overlap; tampilkan apa adanya.

## Query "dunia pada tanggal X"
```cypher
MATCH (a)-[r]->(b)
WHERE a.era = $era AND r.from <= date($d) AND (r.to IS NULL OR date($d) < r.to)
RETURN a, r, b
```

## 7 query galeri — DRAFT (ganti dengan daftar dari file survei)
Q1 Dunia pada tanggal X (Eropa) · Q2 Dunia pada 13 Feb 1755 vs 1 tahun sebelumnya (Nusantara, efek Giyanti) ·
Q3 Rantai penguasa satu polity sepanjang waktu · Q4 Aliansi yang aktif saat suatu perang dimulai ·
Q5 Polity yang lahir/hilang antara dua tanggal · Q6 Jalur terpendek dua tokoh melalui relasi yang tumpang-tindih waktunya ·
Q7 Fakta dengan certainty `low`/`disputed` beserta sumbernya.

## Server
- `http.server.HTTPServer` (single-threaded, BUKAN `ThreadingHTTPServer`) → semua akses Relate di satu thread (thread-affine).
- Buka `.rl` **read_only per request lalu tutup**, agar juri bisa memeriksa file dengan CLI saat server hidup dan tidak bentrok dengan `hag.build`.
  Jika waktu buka per request > 300 ms pada data penuh, ganti: buka sekali saat start, catat di `docs/decisions.md`.
- API: `GET /api/eras`, `GET /api/graph?era=&date=`, `GET /api/node?id=`, `GET /api/gallery`, `GET /api/gallery/<qid>?params`.
- Frontend: satu `index.html` + JS polos. Library graf: pilih satu (mis. Cytoscape.js atau vis-network), vendored ke `static/vendor/` agar jalan offline.

## Wikidata
- Ambil via SPARQL `https://query.wikidata.org/sparql` dengan User-Agent proyek generik. Simpan query SPARQL di `hag/sparql/*.rq`.
- Batasi: negara/penguasa Eropa 1815–1918 (properti kandidat: P31, P17, P6/P35 kepala negara dengan qualifier P580/P582, P710 peserta, P361 bagian dari).
- Hasil dinormalisasi ke format JSON yang sama dengan `nusantara.json` lalu dibekukan. Build tidak pernah memanggil jaringan.
