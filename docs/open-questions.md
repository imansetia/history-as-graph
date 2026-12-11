# Pertanyaan terbuka (eksekutor menulis, pemilik/auditor menjawab)

- ~~Q-01 Skema final & 7 query galeri~~ — terjawab pada T-01: lihat `02-design.md` dan `docs/research/T-01-laporan.md`.
- Q-02 Tanggal akhir Three Emperors' League: riset menulis 1914 tanpa sumber; dugaan umum tidak diperpanjang setelah 1887.
  Butuh sumber sebelum masuk `europe_curated.json`. Sampai ada, G2 mengharapkan liga ini **tidak** berlaku pada 1914-06-28.
- Q-03 QID Kasunanan Surakarta bentrok: Q65286028 vs Q2122499. Cek di Wikidata sebelum dipakai; jika ragu, `cur:kasunanan-surakarta`.
- Q-04 Q402145 dipakai riset untuk Kesultanan Mataram dan untuk dinasti Mataram. Satu QID hanya untuk satu node; tentukan
  yang mana, yang lain pakai `cur:<slug>`.
- Q-05 QID belum terverifikasi atau tidak ada: Jacob Mossel (Q2292120?), Perang Suksesi Jawa III, Hohendorff.
- Q-06 Klaim Relate di riset yang belum ada di `relate-facts.md`: properti list (`aliases`), `shortestPath`, `MERGE`,
  constraint unik, batas traversal 500 hop, `relate info`, `relate serve --mcp`. Cek di T-02/T-04 sebelum dipakai.
