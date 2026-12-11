# Requirements (ID dipakai di task & audit)

## Data
- **R-01** Store tunggal `data/history.rl`, di-commit ke repo, bisa dibuka ulang tanpa jaringan.
- **R-02** Setiap relasi bertanggal punya `from` (Cypher `date`) dan `to` (`date` atau null = masih berlaku/tidak diketahui berakhir). Interval `[from, to)`.
- **R-03** Setiap node dan relasi punya `source` (teks/URL) dan `certainty` ∈ {`high`,`medium`,`low`,`disputed`}.
- **R-04** Era Eropa 1815–1918 berasal dari JSON beku `data/frozen/*.json`, yang dibuat oleh skrip pengambil Wikidata (SPARQL) yang dicatat query-nya, ditambah `data/curated/europe_curated.json` untuk fakta yang tidak ada di Wikidata (D-05). Build `.rl` deterministik dari kedua JSON itu.
- **R-05** Era Nusantara 1740–1800, perpecahan Mataram (Giyanti 13 Feb 1755, Salatiga 17 Mar 1757), dari `data/curated/nusantara.json` yang ditulis tangan, dengan sumber per fakta.
- **R-06** Presisi tanggal disimpan (`from_precision`/`to_precision` ∈ {`day`,`month`,`year`}) karena Wikidata & sumber Nusantara sering hanya tahun.
- **R-07** Rebuild = satu perintah: `python -m hag.build` → menghapus & membuat ulang `data/history.rl` dari JSON. Idempoten.

## Query
- **R-10** 7 query galeri G1–G7 (daftar di `02-design.md`), masing-masing file `.cypher` di `queries/`, dengan judul, pertanyaan sejarahnya, parameter, dan hasil yang diharapkan.
- **R-11** Query "dunia pada tanggal X" memakai predikat tanggal pada edge (R-02), bukan replay.
- **R-12** Setiap query galeri punya tes pytest yang memeriksa minimal satu fakta hasil terhadap data beku.

## Halaman web
- **R-20** Satu halaman: slider tanggal (rentang per era), tampilan graf, klik node → panel berisi properti, `source`, `certainty`.
- **R-21** Data halaman dibaca dari Relate (`data/history.rl`) lewat server Python lokal; tidak ada data hardcode di frontend.
- **R-22** Pilih era (Eropa / Nusantara). Graf berubah saat slider digeser (debounce wajar).
- **R-23** Jalan dengan: `pip install -r requirements.txt && python -m hag.serve` → buka `http://127.0.0.1:8000`.
- **R-24** Galeri: daftar 7 query yang bisa diklik dan menampilkan hasilnya (tabel atau graf).

## Submission
- **R-30** README: apa ini, kenapa graf & Relate, bagaimana Relate dipakai (embedded, Cypher, predikat tanggal), mode penyimpanan (`.rl` tunggal) + alasannya, cara menjalankan, cara juri memeriksa `.rl`, sumber data & lisensi (Wikidata CC0), keterbatasan.
- **R-31** Repo publik dengan topic `relate`.
- **R-32** Video demo 1–2 menit (naskah di `docs/demo-script.md`).
- **R-33** Fresh clone → perintah di README berjalan tanpa langkah tersembunyi.

## Non-goal (dilarang di v1)
Share link, ekspor PNG, dark mode, mode presentasi, tombol Laporkan salah, login, deploy cloud.
