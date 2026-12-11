# Keputusan (ADR ringkas)

- **D-01 Python + `relate-db==1.6.0`.** Wheel resmi; CLI butuh `ssh-keygen` untuk verifikasi installer.
- **D-02 Store = satu file `data/history.rl`, di-commit.** Alasan: syarat "store persisten yang bisa diperiksa juri"; satu file mudah dipindah/di-clone (fitur yang ditonjolkan Neo4j sendiri). Konsekuensi: satu proses pada satu waktu → server buka read_only per request.
- **D-03 Edge bertanggal `[from,to)` + predikat query**, bukan replay WAL: query "dunia pada X" jadi satu MATCH; tanggal adalah data, bukan riwayat penyimpanan.
- **D-04 Data Wikidata dibekukan ke JSON** sebelum build: reproducible, tanpa jaringan saat demo/penjurian.
- **D-05 Fakta Eropa yang tidak ada di Wikidata dikurasi di `data/curated/europe_curated.json`** (pewaris 1914, aliansi per pasangan negara, tanggal akhir perjanjian). Alasan: query G1–G3 butuh data itu, Wikidata tidak memuatnya. Konsekuensi: aturan sumber Nusantara berlaku juga di file ini (`source` + `certainty` per fakta). Disetujui pemilik pada T-01 (K-2).
- **D-06 Tanggal sengketa di T-01** (disetujui pemilik): G3 memakai 27 Jun 1914 karena `HEIR_TO` Franz Ferdinand berakhir 28 Jun (`[from,to)`); `RULED.from` HB I = 1755-02-13 (traktat), `disputed`, 3 Feb dan 13 Mar 1755 di `from_note`; `RULED.from` Mangkunegara I = 1757-03-17 (Salatiga), `disputed` (16 vs 17 Mar). Galeri tetap 7 query.
