# Konteks

**Proyek:** History as Graph — hackathon *Relate by Neo4j* (relate.devpost.com).
**Tenggat:** 12 Des 2026 09.00 WIB (= 11 Des 6PM Pasifik). **Target submit: 08.30 WIB.** Jangan melewati target itu.

**Ide:** sejarah sebagai property graph di database embedded Relate (satu file `.rl`). Relasi punya rentang tanggal
(`from`/`to`), sehingga fitur inti "dunia pada tanggal X" = query dengan predikat tanggal pada edge. Bukan replay WAL.

**Dua era:**
1. Eropa 1815–1918, dari Wikidata (diambil sekali, dibekukan ke JSON, lalu dimuat ke `.rl`).
2. Nusantara, ±20 node, perpecahan Mataram (Perjanjian Giyanti 1755). Dikurasi manual; tiap fakta punya `certainty` dan `source`.

**Scope v1 (hanya ini):** loader Wikidata→JSON beku→.rl; 7 query galeri; satu halaman web (slider tanggal + graf +
klik node menampilkan sumber) yang membaca dari Relate.
**Ditunda:** share link, ekspor PNG, dark mode, mode presentasi, tombol Laporkan salah.

**Syarat Devpost:** repo GitHub publik bertopic `relate`; README (kenapa & bagaimana Relate dipakai, mode penyimpanan
dan alasannya); store persisten yang bisa diperiksa juri; kode yang benar-benar jalan; video demo 1–2 menit.

**Peran:** Eksekutor = agen di PyCharm Air (kode). Auditor/asisten = Claude (memeriksa terhadap spec, tidak mengeksekusi).
Pemilik = mengambil keputusan konten dan submit.

**Sumber yang MASIH harus masuk:** file riset + hasil survei pemilik (berisi skema data final dan 7 query galeri).
Letakkan di `docs/research/`. Sampai file itu ada, skema di `02-design.md` berstatus DRAFT.
