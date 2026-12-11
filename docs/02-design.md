# Desain

> Direkonsiliasi dengan `docs/research/History as Graph.html` (versi Eropa + Nusantara, 11 Des 2026) pada T-01.
> Laporan selisih: `docs/research/T-01-laporan.md`.

## Struktur repo (target)
```
hag/            paket Python
  db.py         open_db(path, read_only) — satu-satunya tempat relate.connect dipanggil
  build.py      python -m hag.build : JSON → data/history.rl
  fetch_wikidata.py  python -m hag.fetch_wikidata : SPARQL → data/frozen/europe.json (dijalankan sekali, hasil di-commit)
  sparql/       *.rq — query SPARQL yang dipakai fetch (dicatat, R-04)
  queries.py    memuat queries/*.cypher + metadata
  serve.py      python -m hag.serve : http.server + API JSON + static/
queries/        7 file .cypher + gallery.json (judul, pertanyaan, params, hasil yang diharapkan)
static/         index.html, app.js, style.css (library graf vendored di static/vendor/)
data/frozen/    europe.json — JSON beku Wikidata (di-commit)
data/curated/   europe_curated.json — fakta Eropa yang TIDAK ada di Wikidata (HEIR_TO, ALLIED_WITH, `to` perjanjian)
                nusantara.json — ditulis tangan; tiap fakta bersumber (Wikidata QID/URL, Wikipedia, Ricklefs, dst.)
data/history.rl store hasil build (di-commit)
tests/
docs/
```

## Dua era
| `era` | Rentang slider | Inti | Ukuran target |
|---|---|---|---|
| `europe` | 1815–1918 | WWI 1914: silsilah "cousins' war", perjanjian, pewaris | ±150–250 Person, ±12–15 Country, ±10 Dynasty, ±12–18 Treaty |
| `nusantara` | 1740–1800 | Perpecahan Mataram: Giyanti 13 Feb 1755, Salatiga 17 Mar 1757 | Mataram → Surakarta + Yogyakarta + Mangkunegaran, VOC, 8–10 orang, 2 traktat |

Di luar scope v1: Pontianak, Palembang, Banten, polity Nusantara lain; node `War`/`Battle`.
Titik potong: Eropa → 6 negara besar + penguasanya. Nusantara tidak dipotong (sudah minimal).

## Skema
Properti umum **setiap** node dan edge: `era`, `source` (URL atau rujukan; untuk Wikidata `https://www.wikidata.org/wiki/<QID>`),
`certainty` ∈ {`high`,`medium`,`low`,`disputed`} (R-03).

**Konflik antarsumber per field** (mis. tanggal lahir HB I 5/6/16 Agu 1717): simpan satu nilai + `<field>_certainty: 'disputed'`
+ `<field>_note` (semua versi beserta sumbernya). Jangan memilih diam-diam; G7 menampilkannya.

### Node
| Label | Properti wajib | Opsional |
|---|---|---|
| `Person` | `id`, `name` | `aliases` (list string), `born`, `died`, `born_precision`, `died_precision` |
| `Country` | `id`, `name` | `from`, `to` (+presisi), `type` ∈ {`state`,`company-state`}, `sovereignty` (mis. `VOC protectorate (de facto)`) |
| `Dynasty` | `id`, `name` | – |
| `Treaty` | `id`, `name`, `signed`, `signed_precision`, `from`, `to`, `kind` | `to_note`, `date_javanese` |

- `id` = QID Wikidata, atau `cur:<slug>` bila belum ada/terverifikasi (mis. `cur:perjanjian-salatiga`).
- **Satu `Person` per orang.** Gelar/ejaan lain masuk `aliases` (Raden Mas Sujana → Pangeran Mangkubumi → Hamengkubuwono I).
  Pencocokan pakai QID, tidak pernah pakai nama.
- VOC = `Country {type: 'company-state'}`.
- `kind` ∈ {`alliance`,`entente`,`guarantee`,`league`,`partition`}.

### Relasi
Edge bertanggal punya `from`, `to`, `from_precision`, `to_precision` (R-02, R-06).

| Tipe | Arah | Bertanggal | Asal |
|---|---|---|---|
| `CHILD_OF` | Person→Person | tidak; opsional `parent_role` ∈ {`father`,`mother`} | P22/P25/P40; ibu hanya bila bersumber |
| `MARRIED` | Person→Person (query tanpa arah) | ya | P26 + pq:P580/P582; Nusantara: kurasi |
| `MEMBER_OF` | Person→Dynasty | tidak | P53 |
| `RULED` | Person→Country | ya; + `position` (QID jabatan, opsional) | P39 + pq:P580/P582; Nusantara: kurasi |
| `HEIR_TO` | Person→Country | ya; + `basis` | kurasi (Eropa 1914; Giyanti Pasal 1) |
| `SIGNED` | Person\|Country→Treaty | `date` | P1891 + P585; Giyanti/Salatiga: kurasi |
| `ALLIED_WITH` | Country→Country (query tanpa arah) | ya; + `treaty_id` | kurasi, **per pasangan** |

Satu orang yang memerintah polity yang berganti nama = dua edge `RULED` dari satu `Person` (PB III: Mataram 1749–1755, Surakarta 1755–1788).
Triple Entente = 3 edge `ALLIED_WITH` (1894, 1904, 1907), bukan satu `Treaty`.
Ditunda: `War`, `Battle`, `Place`, `FOUGHT_IN`, `SIBLING_OF` (diturunkan dari orang tua), `AT_WAR_WITH`, `VASSAL_OF`.

Indeks/constraint: `id` unik per label (cek sintaks constraint Relate; jika tidak didukung, cek di build + tes).

### Format JSON
Format bersama untuk `data/curated/nusantara.json`, `data/curated/europe_curated.json`, dan `data/frozen/europe.json`:
```json
{
  "era": "europe | nusantara",
  "nodes": [
    {"label": "Person", "id": "Q1135417", "name": "...", "source": "...", "certainty": "high"}
  ],
  "edges": [
    {"type": "RULED", "src": "<id>", "dst": "<id>", "source": "...", "certainty": "high"}
  ]
}
```
- Tanggal disimpan sebagai string ISO `"YYYY-MM-DD"` (`hag.build` mengubahnya ke Cypher `date()`). Presisi `year` → `YYYY-01-01`; presisi `month` → `YYYY-MM-01`.
- Ujung edge memakai `"src"` / `"dst"` (bukan `"from"` / `"to"`, karena itu nama properti tanggal).
- `"era"` ditulis sekali di level file; `hag.build` mengisikannya ke setiap node dan edge.
- Satu era bisa terdiri dari beberapa file (`europe` = `data/frozen/europe.json` + `data/curated/europe_curated.json`); validator (`python -m hag.validate <file1> <file2> ...`) dan `hag.build` menggabungkan dan memperlakukannya sebagai satu graf (`era` sama, `id` node unik lintas file).

## Semantik tanggal
- Interval setengah terbuka `[from, to)`. `to = null` = tidak diketahui/berlanjut. **Semua query memakai `date($d) < r.to`**
  (query di file riset memakai `<=` dan harus diubah).
- Presisi: Wikidata 11→`day`, 10→`month`, 9→`year`. `year` → `from` = 1 Jan tahun itu; `to` tahun-saja = 1 Jan tahun berikutnya.
  UI menampilkan "c. 1757" untuk presisi `year`.
- Kalender: Gregorian untuk semua tanggal yang di-query. Tanggal Jawa (AJ) hanya sebagai teks `date_javanese`.
- Overlap itu nyata. Jangan "membersihkan" overlap; tampilkan apa adanya.

## 7 query galeri (`queries/gN-*.cypher`)
Semua memakai predikat setengah terbuka; traversal dibatasi (`*1..6`).

| ID | Era | Pertanyaan | Param | Hasil yang diharapkan (diuji) |
|---|---|---|---|---|
| G1 | keduanya | Dunia pada tanggal X: penguasa + sekutu yang berlaku | `$era`, `$d` | Eropa (Inggris): 1910-05-05 → Edward VII; 1910-05-06 → George V (Edward VII wafat 6 Mei 1910). Nusantara: 1755-02-12 → PB III memerintah Mataram; 1755-02-13 → PB III–Surakarta + HB I–Yogyakarta |
| G2 | europe | Perjanjian yang berlaku + penandatangannya | `$d`=1914-06-28 | London 1839, Dual Alliance 1879, Triple Alliance 1882, Franco-Russian 1894, Entente Cordiale 1904, Anglo-Russian 1907; **tanpa** Three Emperors' League |
| G3 | europe | Penguasa & pewaris per negara | `$d`=1914-06-27 | Austria-Hungaria: Franz Joseph I / Franz Ferdinand |
| G4 | europe | Jalur keluarga terpendek dua penguasa (`CHILD_OF\|MARRIED`) | `$a`,`$b` | George V–Wilhelm II lewat Victoria; George V–Nicholas II lewat Christian IX, tidak lewat Victoria |
| G5 | nusantara | Penandatangan Giyanti dan hubungan keluarga mereka | – | Mangkubumi = adik PB II (sama-sama anak Amangkurat IV) = paman PB III |
| G6 | nusantara | Raden Mas Said terhadap Mangkubumi | – | keponakan (cucu Amangkurat IV) **dan** menantu (MARRIED GKR Bendara, putri Mangkubumi) |
| G7 | keduanya | Fakta & field `low`/`disputed` beserta sumbernya | `$era` | memuat tanggal lahir HB I dan tanggal Salatiga; setiap baris punya `source` |

G1 (pola inti):
```cypher
MATCH (p:Person)-[r:RULED]->(c:Country)
WHERE c.era = $era AND r.from <= date($d) AND (r.to IS NULL OR date($d) < r.to)
OPTIONAL MATCH (c)-[a:ALLIED_WITH]-(o:Country)
WHERE a.from <= date($d) AND (a.to IS NULL OR date($d) < a.to)
RETURN c.name AS country, p.name AS ruler, collect(DISTINCT o.name) AS allies
ORDER BY country
```
G5 (paman = saudara ayah; perbaikan Cypher N2 riset):
```cypher
MATCH (pb3:Person {id: 'Q2099707'})-[:CHILD_OF]->(f:Person)-[:CHILD_OF]->(gp:Person)<-[:CHILD_OF]-(uncle:Person)
WHERE uncle <> f
RETURN uncle.name AS paman, uncle.aliases AS gelar_lain, f.name AS ayah, gp.name AS kakek
```
G4: cek dulu apakah Relate mendukung `shortestPath`; jika tidak, `MATCH p=(a)-[:CHILD_OF|MARRIED*1..6]-(b) RETURN p ORDER BY length(p) LIMIT 1`.

Ditunda ke roadmap (ada di riset, tidak masuk 7): rantai German Emperor, "sekutu jadi musuh" (butuh `AT_WAR_WITH`), "siapa memerintah pada 1757" (= G1 dengan `$era=nusantara`).

## Server
- `http.server.HTTPServer` (single-threaded, BUKAN `ThreadingHTTPServer`) → semua akses Relate di satu thread (thread-affine).
- Buka `.rl` **read_only per request lalu tutup**, agar juri bisa memeriksa file dengan CLI saat server hidup dan tidak bentrok dengan `hag.build`.
  Jika waktu buka per request > 300 ms pada data penuh, ganti: buka sekali saat start, catat di `docs/decisions.md`.
- API: `GET /api/eras`, `GET /api/graph?era=&date=`, `GET /api/node?id=`, `GET /api/gallery`, `GET /api/gallery/<gid>?params`.
- Frontend: satu `index.html` + JS polos; slider per era; panel node menampilkan `source` (tautan), `certainty`, presisi,
  `aliases`, dan catatan konflik (`*_note`). Library graf: pilih satu (mis. Cytoscape.js atau vis-network), vendored ke `static/vendor/`.

## Wikidata (Eropa)
- Endpoint utama `https://query.wikidata.org/sparql`; fallback QLever `https://qlever.cs.uni-freiburg.de/api/wikidata`
  (dump mingguan). Riset mencatat WDQS mengembalikan 429/403 — fetch secepatnya, lalu bekukan.
- User-Agent **deskriptif**: nama proyek + URL repo sebagai kontak (UA generik diblokir). Tangani 429 + `Retry-After`; ≤5 query konkuren.
- Tanggal jabatan & pernikahan adalah **qualifier** (`p:P39`/`p:P26` + `pq:P580`/`pq:P582`). Ambil presisi lewat `psv:` + `wikibase:timePrecision`.
- Properti: P31, P22, P25, P40, P26, P53, P39, P569, P570, P571, P576, P580, P582, P585, P1891. `P27` ≠ `RULED`.
- QID perjanjian selain Q1160895 dan `treaty` Q131569 **wajib dicek** dulu; yang belum terverifikasi → `europe_curated.json` dengan `id = cur:<slug>`.
- Build tidak pernah memanggil jaringan.

## Nusantara (kurasi)
- `nusantara.json` ditulis tangan dari tabel riset; QID hanya yang dibaca langsung di riset. Jangan impor item tanpa artikel
  (Q108731733, Q126926740, Q108104034, Q108104025, Q108104535, Q108104425) sebelum diidentifikasi.
- Yang wajib kurasi (tidak ada di Wikidata): `SIGNED` Giyanti/Salatiga, node Salatiga, `RULED` PB II/PB III, `MARRIED` Said–GKR Bendara,
  `HEIR_TO` dari Pasal 1 Giyanti, ibu yang tidak tercatat.
- Penandatangan VOC Giyanti = Hartingh (Q126894661), **bukan** Van Imhoff (wafat 1750). GubJen saat Giyanti/Salatiga: Jacob Mossel.
