# Tasks (berurutan; jangan lompat kecuali tertulis "paralel")

Zona waktu: WIB. Target submit 08.30, 12 Des. Batas tiap fase = kapan auditor memeriksa.

| ID | Task | Bergantung | Definition of done |
|---|---|---|---|
| T-00 | Setup lokal: venv Python ≥3.11, `pip install -r requirements.txt`, `pytest -q` hijau | – | smoke test lulus di mesin lokal |
| T-01 | Masukkan file riset/survei ke `docs/research/`; rekonsiliasi skema & 7 query di `02-design.md` (hapus label DRAFT) | T-00 | auditor menyetujui diff `02-design.md` |
| T-02 | `hag/db.py` + format JSON bersama (node/edge list) + validator (R-02, R-03, R-06) | T-01 | tes validator: tolak edge tanpa source/certainty/from |
| T-03 | `data/curated/nusantara.json` (Mataram 1740–1800, Giyanti + Salatiga; lihat `02-design.md`), tiap fakta bersumber | T-02 | validator lulus; daftar sumber di README draft |
| T-04 | `hag/build.py` JSON→`data/history.rl`, idempoten (R-07) | T-02 | build 2× → hitungan node/edge sama; tes reopen read_only |
| T-05 | `hag/fetch_wikidata.py` + SPARQL → `data/frozen/europe.json`, plus `data/curated/europe_curated.json` (D-05) (paralel dengan T-03) | T-02 | JSON beku di-commit; jumlah node/edge dicatat di progress |
| T-06 | 7 query `queries/*.cypher` + `gallery.json` + tes per query (R-10..R-12) | T-04, T-05 | 7 tes lulus |
| T-07 | `hag/serve.py` API + static page (R-20..R-24) | T-06 | buka browser: slider mengubah graf, klik node → sumber |
| T-08 | README lengkap (R-30), cek perintah CLI `relate` nyata | T-07 | fresh clone di folder lain → semua perintah README jalan |
| T-09 | Push GitHub publik + topic `relate` (R-31) | T-08 | URL repo publik dapat dibuka tanpa login |
| T-10 | Rekam video 1–2 menit (R-32) dari `docs/demo-script.md` | T-07 | file video ≤ 2:00 |
| T-11 | Isi form Devpost, submit ≤ 08.30 WIB | T-09, T-10 | konfirmasi submit |

## Titik potong (jika waktu habis)
1. Kurangi Eropa ke subset kecil (mis. 6 negara besar + penguasanya) — lebih baik kecil dan benar.
2. Galeri boleh menampilkan tabel saja (tanpa graf).
3. Jangan pernah memotong: `.rl` yang di-commit, README, video, submit tepat waktu.
