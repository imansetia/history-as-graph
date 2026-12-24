# Triase registri per wilayah — spesifikasi tahap 2 (R2)

Tujuan: setiap kandidat punya keputusan yang beralasan, wilayah demi wilayah. Format data, aturan sumber, dan status mengikuti
`docs/05-registry.md`; dokumen ini hanya menambah cara kerjanya. Graf, API, dan UI tetap tidak berubah.

## Urutan
| ID | Isi | Berhenti untuk |
|---|---|---|
| R2-00 | Penyiapan kode (di bawah) | – |
| R2-01 | Tolak kandidat yang jelas bukan polity | persetujuan pemilik atas daftar |
| R2-02 | Percontohan: Bali–Nusa Tenggara | audit |
| R2-03 dst. | Wilayah lain, satu per satu, setelah percontohan lolos | audit tiap wilayah |

Percontohan memakai Bali–Nusa Tenggara karena ukurannya sedang dan memuat semua kasus sulit: duplikat (Gelgel, Mengwi),
polity tanpa tanggal, benih yang belum ditemukan (Warmadewa), dan banyak polity kecil di Timor.

## R2-00 Penyiapan
1. **Wilayah hasil triase.** 177 kandidat belum punya wilayah karena `region_guess` hanya berasal dari benih. Setelah kandidat
   punya `reviewed`, manusia boleh mengisi `region_guess` sendiri; `merge.py` tidak menimpanya, dan validator hanya memeriksa
   kecocokan dengan benih selama `reviewed` masih `null`.
2. **Benih tanpa kandidat sah.** Kandidat `rejected` tidak lagi dianggap menemukan benih. Bila semua kandidat sebuah benih ditolak,
   `merge.py` membuat `seed:<slug>`, supaya benih itu tampil lagi sebagai belum ditemukan (contoh: benih "Obi" hanya cocok
   dengan *obi*, sabuk Jepang).
3. Tes untuk keduanya, termasuk merge dua kali identik.

## Alur satu wilayah
1. **Kumpulkan.** Kandidat ber-`region_guess` wilayah itu, ditambah kandidat tanpa wilayah yang menurut sumber terletak di sana.
2. **Duplikat dulu.** Satu polity = satu kandidat yang maju. Yang lain `duplicate` dengan alasan. Nama sama saja bukan alasan;
   sebutkan bukti (tokoh, pusat, masa, atau sumber yang menyamakan).
3. **Cari dan baca sumber**, menurut urutan: sumber akademik atau primer yang terbuka, `reference`, lalu `wiki`.
4. **Putuskan:**
   | Hasil | Status |
   |---|---|
   | Sumber terbaca memenuhi aturan Tingkat 1 | `promoted` + entri di `polities.json` |
   | Polity yang sama dengan kandidat lain | `duplicate` |
   | Bukan polity, atau kena D-13 butir 1 | `rejected` |
   | Negara modern penerus | `reference` |
   | Belum ada sumber yang cukup | tetap `unreviewed`, dengan `reviewed` + `status_reason` yang menyebut sumber yang sudah dicari |
5. **Audit kelompok** (`group:`) di wilayah itu: cari daftar polity dari sumber, lalu usulkan benih baru. Benih baru disetujui pemilik.
6. **Buat ulang** laporan cakupan.

Jangan memaksa entri naik tingkat. "Belum cukup sumber" adalah hasil yang sah.

## Laporan per wilayah
`docs/triage/<wilayah>.md`: jumlah per keputusan, tabel kandidat (id, nama, keputusan, alasan, sumber), kandidat yang belum bisa
diputuskan dan sumber yang dibutuhkan, serta usulan benih baru.

## Kriteria selesai satu wilayah
1. Setiap kandidat dan benih wilayah itu punya `reviewed`.
2. Tidak ada usulan duplikat yang belum dijawab di antara kandidat wilayah itu.
3. Setiap entri Tingkat 1 lolos validator, dan setiap sumbernya dibuka.
4. Laporan wilayah dan laporan cakupan sesuai dengan data.
5. `data/history.rl` tidak berubah dan semua tes lulus.
