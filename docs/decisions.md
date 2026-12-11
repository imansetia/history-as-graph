# Keputusan (ADR ringkas)

- **D-01 Python + `relate-db==1.6.0`.** Wheel resmi; CLI butuh `ssh-keygen` untuk verifikasi installer.
- **D-02 Store = satu file `data/history.rl`, di-commit.** Alasan: syarat "store persisten yang bisa diperiksa juri"; satu file mudah dipindah/di-clone (fitur yang ditonjolkan Neo4j sendiri). Konsekuensi: satu proses pada satu waktu → server buka read_only per request.
- **D-03 Edge bertanggal `[from,to)` + predikat query**, bukan replay WAL: query "dunia pada X" jadi satu MATCH; tanggal adalah data, bukan riwayat penyimpanan.
- **D-04 Data Wikidata dibekukan ke JSON** sebelum build: reproducible, tanpa jaringan saat demo/penjurian.
