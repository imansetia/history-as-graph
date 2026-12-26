# Pertanyaan terbuka (eksekutor menulis, pemilik/auditor menjawab)

- ~~Q-01 Skema final & 7 query galeri~~ — terjawab pada T-01: lihat `02-design.md` dan `docs/research/T-01-laporan.md`.
- ~~Q-02 Tanggal akhir Three Emperors' League.~~ **Terjawab pada T-05:** berakhir 1887 (EN Wikipedia), disimpan sebagai
  `to = 1888-01-01` presisi `year` di `europe_curated.json`; tidak berlaku pada 1914-06-28.
- ~~Q-03 QID Kasunanan Surakarta bentrok: Q65286028 vs Q2122499.~~ **Terjawab (EntityData, 11 Des 2026):** `Q65286028`
  me-redirect ke `Q2122499` (`en="Surakarta Sunanate"`, `id="Kesunanan Surakarta"`, `enwiki="Surakarta Sunanate"`,
  `P31=['Q12759805','Q3024240','Q164950']`, `P571=1745-02-17`, `P576=1946-06-16`). Dipakai QID kanonik `Q2122499`.
- ~~Q-04 Q402145 dipakai riset untuk Kesultanan Mataram dan untuk dinasti Mataram.~~ **Terjawab (EntityData, 11 Des 2026):**
  `Q402145` adalah negara/kesultanan (`en="Mataram Sultanate"`, `desc="former sovereign state in Java"`,
  `P31=['Q3624078','Q12759805','Q3024240','Q6256']`). Dipakai untuk node `Country` Kesultanan Mataram; tidak ada node `Dynasty` di Nusantara v1.
- Q-05 QID belum terverifikasi atau tidak ada: **Jacob Mossel (`Q2292120`) terverifikasi (EntityData, 11 Des 2026)** —
  `en="Jacob Mossel"`, `desc="Dutch colonial governor (1704-1761)"`, `P31=['Q5']`, `P569=1704-11-28`, `P570=1761-05-15` → dimasukkan
  ke `nusantara.json`. Perang Suksesi Jawa III (node `War` ditunda di v1) & Hohendorff masih belum terverifikasi dan di luar v1.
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
- Q-09 Definisi akhir batas Nusantara (Semenanjung Melayu, Timor bagian timur, jaringan Papua–Pasifik). Belum menghambat:
  sementara ditandai `scope: border` (D-08). Pemilik memutuskan setelah audit wilayah pertama.
- ~~Q-10 Konfirmasi D-09 (benang bercabang + arsip klaim) dan rentang Mataram 1740–1830 di D-10.~~ **Terjawab (pemilik, 23 Des 2026): keduanya disetujui.**
- ~~Q-11 Sumbawa hanya ada sebagai benih `group`, sehingga `Q20427322` "Kesultanan Sumbawa" tidak terjaring.~~ **Terjawab (pemilik,
  23 Des 2026):** benih polity `seed:sumbawa` ditambahkan; `group:sumbawa` tetap ada untuk polity lain di pulau itu.
- ~~Q-12 (audit S-12) Negara modern dan kekuasaan luar di antrean kandidat.~~ **Terjawab (pemilik, 24 Des 2026): D-13.** Diterapkan pada
  16 kandidat: 10 `rejected`, 5 `reference`, Federasi Malaya tetap `unreviewed` dengan catatan.
- ~~Q-13 Benih baru dan dua entri dari percontohan Bali–Nusa Tenggara.~~ **Terjawab (pemilik, 24 Des 2026): D-14.** Belum diterapkan;
  dikerjakan bersama perbaikan audit R2-00..02 supaya data yang sedang diaudit tidak berubah dan impor cukup diulang sekali.
- ~~Q-14 Benih putaran kedua dan swapraja gabungan bentukan Belanda.~~ **Terjawab (pemilik, 24 Des 2026): D-15.**
- Q-15 Apakah perlakuan Belu Tasifeto (D-15) juga berlaku untuk Kakuluk Mesak (1914-1916), Malaka (sejak 1915), dan Belu (sejak 1924)? Usul
  eksekutor: ya, karena ketiganya juga dipimpin penguasa setempat (Therik, hlm. 24-28). Belum ditambahkan; tidak menghambat.
- ~~Q-16 Benih baru Sulawesi, Sangir, dan Talaud.~~ **Terjawab (pemilik, 24 Des 2026): D-16.**
- ~~Q-17 Nama model auditor di header audit lama.~~ **Terjawab (pemilik, 24 Des 2026): D-16, butir 4.**
- ~~Q-18 Benih baru Kalimantan.~~ **Terjawab (pemilik, 25 Des 2026): D-18.**
- ~~Q-19 Benih baru Sulawesi putaran ketiga.~~ **Terjawab (pemilik, 26 Des 2026): D-19.**
- ~~Q-20 Benih baru Kalimantan putaran ketiga.~~ **Terjawab (pemilik, 26 Des 2026): D-20.**
- ~~Q-21 Benih baru Sulawesi putaran keempat.~~ **Terjawab (pemilik, 26 Des 2026): D-21.**
- ~~Q-22 Benih baru Bali–Nusa Tenggara putaran ketiga.~~ **Terjawab (pemilik, 26 Des 2026): D-22.**
- ~~Q-23 Tahun akhir delapan kerajaan Bali.~~ **Terjawab (pemilik, 26 Des 2026): D-23.**
- ~~Q-24 Benih baru Maluku–Papua dan pemisahan `seed:aru`.~~ **Terjawab (pemilik, 26 Des 2026): D-24.**
- ~~Q-25 Lima benih baru Aceh.~~ **Terjawab (pemilik, 26 Des 2026): D-25.**
- ~~Q-26 14 benih baru Sumatra.~~ **Terjawab (pemilik, 26 Des 2026): D-26.**
- ~~Q-27 Tiga benih baru Jawa.~~ **Terjawab (pemilik, 26 Des 2026): D-27.**
- ~~Q-28 11 benih baru Jawa dan Madura.~~ **Terjawab (pemilik, 26 Des 2026): D-28.**
- Q-29 (audit R2-13, S-05) Apakah kerajaan yang hanya dikenal dari mitos (Medang Kamulan) atau naskah yang diragukan (Salakanagara) tetap di Tingkat 1? Usul
  eksekutor: ya, dengan status bukti `tradition`/`conjecture` dan tanggal kosong, supaya pembaca tahu kerajaan itu diperiksa dan mengapa diragukan. Tidak menghambat.
- Q-30 Satu benih baru dari `docs/triage/jawa-3.md`: Lamajang (Lumajang pada masa Wiraraja, akhir abad ke-13). Usul eksekutor: tambahkan. Tidak menghambat.
