# T-01 — Rekonsiliasi riset vs `02-design.md` (DRAFT)

Sumber riset: `docs/research/History as Graph.html` (versi kedua: Eropa + Nusantara, 11 Des 2026).
Status: K-2..K-6 disetujui pemilik dan diterapkan ke `docs/02-design.md` serta dokumen di bagian G (D-05, D-06).

## A. Keputusan pemilik yang dibutuhkan

- **K-1 Era — TERJAWAB oleh riset:** dua era. Eropa 1815–1918, Nusantara **1740–1800** (DRAFT: hanya "±20 node Giyanti").
- **K-2 Data kurasi Eropa.** AGENTS.md: "Data Eropa hanya dari JSON beku Wikidata." Riset: `HEIR_TO`, `ALLIED_WITH`, `to` perjanjian
  tidak ada di Wikidata → perlu `data/curated/europe_curated.json` (tiap fakta `source`+`certainty`). Butuh amandemen AGENTS.md + D-05.
- **K-3 Tanggal Sarajevo.** Dengan `[from, to)`, `HEIR_TO` Franz Ferdinand berakhir 28 Jun 1914 → tidak muncul pada tanggal itu.
  Usulan: G3 memakai `$d = 1914-06-27`.
- **K-4 Awal pemerintahan HB I.** Tiga tanggal: Wikidata 3 Feb 1755, traktat 13 Feb 1755, penobatan 13 Mar 1755.
  Usulan: `RULED.from = 1755-02-13` (traktat), `from_certainty: 'disputed'`, `from_note` memuat dua tanggal lain. Hasil G1 Nusantara bergantung pada ini.
- **K-5 Awal Mangkunegara I.** Wikidata hanya tahun 1757 → `from = 1757-01-01` membuatnya "memerintah" sebelum Salatiga.
  Usulan: `from = 1757-03-17` (Salatiga), `disputed` (16 vs 17 Mar).
- **K-6 7 query.** Riset kini punya 8 Cypher (5 Eropa + 3 Nusantara). Usulan mempertahankan 7 (R-10): G1–G7 di usulan;
  rantai German Emperor, "sekutu jadi musuh", dan N3 ditunda ke roadmap. Bonus: `AT_WAR_WITH` tidak perlu dikurasi.

## B. Selisih skema

| Aspek | DRAFT | Riset | Usulan |
|---|---|---|---|
| Label negara | `Polity` | `Country` (VOC juga, `type: 'company-state'`) | `Country` + `type`, `sovereignty` |
| Event | `Event` (+`Place`) | `Treaty`, `War`, `Battle` | `Treaty` saja; `War`/`Battle`/`Place` ditunda (tidak dipakai galeri) |
| Dinasti | – | `Dynasty` + `MEMBER_OF` | ambil |
| Pemerintahan | `RULER_OF` | `RULED` (N3 memakai `start`/`end`) | `RULED` dengan `from`/`to` |
| Keluarga | `PARENT_OF`/`SPOUSE_OF` | `CHILD_OF`, `MARRIED`, `SIBLING_OF` | `CHILD_OF` (+`parent_role`), `MARRIED` |
| Penandatangan | `PARTICIPANT_IN` | `SIGNED` Country→Treaty (Eropa), Person→Treaty (Nusantara) | `SIGNED` Person\|Country→Treaty |
| Perang | `AT_WAR_WITH` | `FOUGHT_IN`; Q5 memakai `PARTICIPANT_IN` | ditunda semua |
| Provenance | `source`, `certainty` | `source_url`, `confidence`, `born_confidence`, `date_confidence` | `source`/`certainty` (R-03) + `<field>_certainty`/`<field>_note` |
| ID | `id` (QID atau `nus:`) | `qid` | `id` (QID atau `cur:<slug>`) |
| Nama | `name` | `name` + `aliases` | ambil `aliases`; satu Person per orang |
| Presisi | `day/month/year` | int 9/10/11 dan `'day'/'year'` | string (R-06) |
| Kalender | – | Gregorian; Nusantara + `date_javanese` | Gregorian untuk query; `date_javanese` hanya teks |
| `era` | ada | tidak eksplisit | tetap ada (R-22) |

Riset juga mengusulkan `titles: [{title, from, to}]`. **Tidak diambil**: Neo4j tidak mengizinkan list berisi map sebagai properti,
dan dukungan Relate belum dicek. Cukup `aliases` (list string; tetap dites di T-04).

## C. Masalah di query riset (riset sendiri: belum pernah dieksekusi)

1. **Interval tertutup** (`<=`) di semua Cypher → diubah ke `[from, to)` (R-02, smoke test). Contoh: 15 Jun 1888 akan menampilkan dua kaisar.
2. **Cypher Q2 (Eropa):** hasil yang diharapkan melewatkan Dual Alliance 1879, padahal tabel riset menandainya berlaku pada 1914.
3. **Three Emperors' League `end: 1914`** di tabel riset tanpa sumber. Pengetahuan umum: tidak diperpanjang setelah 1887. Butuh sumber.
4. **Cypher Q1 bagian 2:** memfilter `born`/`died`, bukan tanggal `RULED` (melanggar R-11). Bagian 1: `shortestPath(*)` tanpa batas.
5. **Cypher Q5:** relasi `PARTICIPANT_IN` tidak ada di skema riset; "ikut perang yang sama" ≠ "berperang melawan".
6. **Cypher N2 salah arah:** `(pb2)<-[:CHILD_OF]-(uncle)` mengembalikan **anak** PB II (saudara PB III), bukan paman.
   Harus naik ke kakek dulu (diperbaiki di G5). Baris `-- Hasil ...` juga bukan komentar Cypher yang sah (pakai `//`).
7. **Cypher N1:** menyebut "saudara kandung", padahal ibu tidak tercatat → yang terbukti hanya saudara **seayah**. Juga memakai `t.date`, bukan `signed`.
8. **Cypher N3:** memakai `r.start`/`r.end`/`date_precision`, bukan `from`/`to`. Hasil yang diharapkan "PB III–Surakarta (1749–1788)"
   bertentangan dengan tabel riset sendiri (Mataram 1749–1755, Surakarta 1755–1788).
9. **Q402145** dipakai riset sebagai Kesultanan Mataram **dan** sebagai dinasti Mataram → satu `id` tidak bisa jadi dua node. Belum diverifikasi juga.

## D. Lubang data Nusantara yang harus ditangani (bukan ditutupi)
- QID Surakarta bentrok: Q65286028 vs Q2122499 — cek sebelum dipakai.
- Salatiga tidak ada di Wikidata → `cur:perjanjian-salatiga`; tanggal `disputed` (16 vs 17 Mar 1757).
- QID Perang Suksesi Jawa III, Hohendorff tidak ada; Mossel Q2292120 belum diverifikasi langsung.
- 6 item tanpa artikel jangan diimpor (daftar di usulan).
- Konflik tanggal lahir (HB I, PB II, MN I) → `born_certainty: 'disputed'` + `born_note`; ditampilkan di G7.
- Lisensi: Wikipedia CC BY-SA (cukup dirujuk sebagai sumber), RoyalArk © (hanya cross-check), Ricklefs berbayar (rujukan saja).

## E. Wikidata / fetch
- DRAFT menyebut UA "generik"; riset: UA generik **diblokir**. Usulan: nama proyek + URL repo (tanpa email pribadi).
- WDQS 429/403 dari IP riset → fallback QLever; T-05 dikerjakan secepatnya.
- Fetch hanya untuk Eropa; Nusantara cukup kecil untuk ditulis tangan (R-05 tetap).

## F. Klaim Relate di riset yang belum ada di `relate-facts.md` (cek sebelum dipakai)
Graf harus muat di RAM; batas traversal default 500 hop; `relate info --database history.rl`;
`relate serve --mcp stdio --read-only`; dukungan `MERGE`, `shortestPath`, constraint unik, properti list.

## G. Dampak ke dokumen lain (diterapkan setelah usulan disetujui)
- `00-context.md`: Nusantara 1740–1800 (bukan "±20 node").
- `01-requirements.md`: R-05 (rentang + Salatiga), R-10 (daftar G1–G7).
- `AGENTS.md` + `decisions.md`: D-05 data kurasi Eropa (K-2).
- `open-questions.md`: Three Emperors' League, QID Surakarta, K-3..K-5 bila belum diputuskan.
- `demo-script.md`: tetap cocok (slider Eropa + Giyanti); tambahkan G5/G6.

## H. Yang sudah sejalan
`.rl` (bukan `.cl`), time-travel = predikat tanggal (bukan replay WAL), data dibekukan sebelum build,
presisi tahun → 1 Jan + label "c.", overlap/konflik tidak dibersihkan.
