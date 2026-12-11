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
- Q-07 Catatan keterbatasan untuk README (T-08): Prancis sebelum 1848 (Raja Prancis) dan Prusia sebelum 1871 tidak
  memiliki penguasa (`RULED`) di data Eropa akibat titik potong cakupan 6 negara besar.
- ~~Q-08~~ Ambiguitas pemotongan `to` pada negara terakhir (tanpa penerus di `OFFICE_TO_COUNTRIES`): pada data Wikidata P39,
  Wilhelm II (`to` 1918-11-28, abdikasi resmi) melampaui `to` Kekaisaran Jerman `Q43287` (1918-11-09, proklamasi republik),
  dan Charles I (`to` 1918-11-12) melampaui `to` Austria-Hungaria `Q28513` (1918-11-11, `to_certainty: "disputed"`).
  Untuk T-05b, pemotongan `to` hanya diterapkan pada negara yang punya negara penerus dalam rantai jabatan (mempertahankan
  tanggal abdikasi P39 & tes Wilhelm II 1918-11-28). Konfirmasi pemilik/auditor bila `to` negara terakhir juga perlu dipotong.
  **Jawaban (pemilik, 11 Des 2026): tidak dipotong.** `to` penguasa terakhir tetap mengikuti P39 (tanggal abdikasi bersumber);
  overlap dengan `to` negara itu nyata dan tidak dibersihkan (02-design, Semantik tanggal).
