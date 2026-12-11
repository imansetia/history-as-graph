# Handoff: lanjut di sesi Claude Code lokal

## Pasang ke folder bahan
- Folder bahan BELUM repo git → salin seluruh isi folder ini (termasuk `.git`) ke sana.
- Folder bahan SUDAH repo git → salin semua kecuali `.git`.
- Taruh file riset & survei di `docs/research/`.

## Setup (Windows)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q        # harus: 1 passed
```
CLI `relate` (opsional, untuk memeriksa .rl): `irm https://relatedb.ai/install.ps1 | iex` — BACA skripnya dulu sebelum dijalankan.

## Prompt pembuka untuk tab Claude Code baru
```
Kamu auditor dan asisten untuk proyek hackathon "History as Graph" (Relate by Neo4j).
Eksekutor kodenya adalah agen lain di PyCharm; kamu TIDAK menulis kode fitur.
Baca dulu AGENTS.md lalu semua file di docs/ (00 sampai 04, relate-facts, decisions).
Tugas pertamamu adalah T-01: bandingkan file riset dan survei di docs/research/ dengan
skema DRAFT dan 7 query galeri di docs/02-design.md. Laporkan selisihnya dan usulkan
diff untuk 02-design.md. Jangan menerapkan diff sebelum saya setujui.
Tenggat submit 08.30 WIB, 12 Des 2026.
```

## Prompt pembuka untuk eksekutor (PyCharm Air)
```
Baca AGENTS.md dan ikuti aturannya. Kerjakan docs/03-tasks.md berurutan mulai T-00.
Catat setiap task selesai di docs/progress.md. Pertanyaan yang ambigu tulis di
docs/open-questions.md, jangan diputuskan sendiri.
```
