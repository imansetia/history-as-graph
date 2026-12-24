# AGENTS.md — aturan untuk agen eksekutor (PyCharm Air)

Kamu mengeksekusi proyek ini. Auditor (Claude) memeriksa hasilmu terhadap `docs/`. Kamu tidak bisa bertanya balik
dengan cepat, jadi: **baca `docs/` dulu, kerjakan `docs/03-tasks.md` berurutan, jangan melebar.**

## Wajib dibaca berurutan
0. **Tahap aktif: R2, triase registri Nusantara** (`docs/06-triage.md`). Hackathon sudah selesai (11 Des 2026); tenggat dan target submit di dokumen lama tidak berlaku.
1. `docs/00-context.md` — apa dan kenapa (konteks hackathon)
2. `docs/01-requirements.md` — apa yang harus benar (ada ID R-xx)
3. `docs/02-design.md` — keputusan arsitektur, skema final, 7 query galeri
4. `docs/03-tasks.md` — urutan kerja + definition of done
5. `docs/relate-facts.md` — fakta Relate yang sudah DIVERIFIKASI (jangan menebak API)
6. `docs/04-audit-checklist.md` — apa yang akan diperiksa auditor
7. `docs/05-registry.md` — spesifikasi registri polity Nusantara (wajib untuk tugas R1-xx dan R2-xx)
8. `docs/audit/` — hasil audit. Auditor hanya menulis di sana; temuan `wajib` diselesaikan sebelum tugas berikutnya, dan
   eksekutor hanya mengisi bagian "Tanggapan eksekutor"

## Aturan keras
- **Jangan mengarang data sejarah.** Setiap node/edge Nusantara wajib punya `source` dan `certainty`. Jika tidak
  punya sumber, jangan dimasukkan; tulis di `docs/open-questions.md`.
- Data Eropa hanya dari JSON beku hasil Wikidata di `data/frozen/`, ditambah `data/curated/europe_curated.json` untuk fakta
  yang tidak ada di Wikidata (`HEIR_TO`, `ALLIED_WITH`, `to` perjanjian; D-05). Tiap fakta kurasi wajib `source` + `certainty`,
  sama seperti Nusantara. Runtime tidak boleh memanggil jaringan.
- Satu-satunya store: `data/history.rl` (file tunggal). Jangan ganti ke direktori/in-memory tanpa catatan di `docs/decisions.md`.
- Relate: satu penulis; koneksi terikat ke thread pembukanya; `.rl` hanya bisa dibuka satu proses sekaligus (lihat `docs/relate-facts.md`).
- Semua versi dipin (`requirements.txt`). Jangan tambah dependensi tanpa alasan tertulis di `docs/decisions.md`.
- Scope fence: kerjakan hanya tugas di tahap aktif. Selama R1 dan R2, `data/history.rl`, `hag/build.py`, API, dan UI tidak berubah.
  Share link, ekspor PNG, dark mode, mode presentasi, dan tombol Laporkan salah boleh dikerjakan kelak, tetapi hanya setelah
  punya spesifikasi dan ID tugas sendiri.
- Sebelum setiap commit: `python -m pytest -q` harus hijau. Commit kecil, pesan jelas.
- Jika spec ambigu atau bertabrakan dengan file riset: berhenti di task itu, tulis pertanyaan di `docs/open-questions.md`,
  lanjut ke task lain yang tidak bergantung. Jangan memutuskan diam-diam.

## Format laporan tiap task selesai (tempel di `docs/progress.md`)
`ID tugas | status | commit | bukti (perintah + output singkat) | penyimpangan dari spec (jika ada)`
