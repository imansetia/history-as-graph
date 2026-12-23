# Konteks

> Arsip hackathon (selesai 11 Des 2026). Tahap aktif ada di `docs/03-tasks.md`; tenggat di bawah tidak berlaku lagi.

**Proyek:** History as Graph — hackathon *Relate by Neo4j* (relate.devpost.com).
**Tenggat:** 12 Des 2026 09.00 WIB (= 11 Des 6PM Pasifik). **Target submit: 08.30 WIB.** Jangan melewati target itu.

**Ide:** sejarah sebagai property graph di database embedded Relate (satu file `.rl`). Relasi punya rentang tanggal
(`from`/`to`), sehingga fitur inti "dunia pada tanggal X" = query dengan predikat tanggal pada edge. Bukan replay WAL.

**Dua era:**
1. Eropa 1815–1918, dari Wikidata (diambil sekali, dibekukan ke JSON, lalu dimuat ke `.rl`).
2. Nusantara 1740–1800, perpecahan Mataram (Giyanti 13 Feb 1755, Salatiga 17 Mar 1757): Surakarta, Yogyakarta, Mangkunegaran, VOC;
   8–10 orang. Dikurasi manual; tiap fakta punya `certainty` dan `source`.

**Scope v1 (hanya ini):** loader Wikidata→JSON beku→.rl; 7 query galeri; satu halaman web (slider tanggal + graf +
klik node menampilkan sumber) yang membaca dari Relate.
**Ditunda:** share link, ekspor PNG, dark mode, mode presentasi, tombol Laporkan salah.

**Syarat Devpost:** repo GitHub publik bertopic `relate`; README (kenapa & bagaimana Relate dipakai, mode penyimpanan
dan alasannya); store persisten yang bisa diperiksa juri; kode yang benar-benar jalan; video demo 1–2 menit.

**Peran:** Eksekutor = agen di PyCharm Air (kode). Auditor/asisten = Claude (memeriksa terhadap spec, tidak mengeksekusi).
Pemilik = mengambil keputusan konten dan submit.

**Riset:** `docs/research/History as Graph.html` (Eropa + Nusantara). Sudah direkonsiliasi pada T-01
(`docs/research/T-01-laporan.md`); skema final dan 7 query galeri ada di `02-design.md`.
