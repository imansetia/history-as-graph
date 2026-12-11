# Progress

`T-xx | status | commit | bukti | penyimpangan`

T-00 | selesai (2026-12-11) | – (tidak ada perubahan kode) | `python -m venv .venv`; `pip install -r requirements.txt` → relate-db 1.6.0, pytest 9.2.0; `python -m pytest -q` → 1 passed in 1.07s | Python 3.13.15 (Windows), sesuai syarat ≥3.11
T-01 | selesai (2026-12-11) | – (hanya docs) | laporan `docs/research/T-01-laporan.md`; usulan disetujui pemilik (K-2..K-6) dan diterapkan ke 02-design, 00-context, 01-requirements (R-04, R-05, R-10), 03-tasks (T-03, T-05), AGENTS.md, decisions (D-05, D-06), open-questions (Q-02..Q-06), demo-script | riset dipakai dengan koreksi: interval `[from,to)`, N2 salah arah, `titles` list-of-map tidak diambil
T-02 | selesai (2026-12-11) | 68ec50a | `python -m pytest -q` → 20 passed in 0.40s (`hag/db.py`, `hag/validate.py`, `tests/test_validate.py`, `tests/test_relate_props.py`; Q-06 list string `aliases` lulus dan dicatat di `docs/relate-facts.md`; Format JSON ditambahkan di `docs/02-design.md`) | tidak ada
T-02b | selesai (2026-12-11) | 6f14d08 | `python -m pytest -q` → 27 passed in 0.80s (`validate(*docs)` multi-file + CLI multi-file + asal file di pesan error, konsistensi presisi `year`/`month` dengan tanggal, urutan tanggal pada `Treaty`/`Country`/`Person`, update Format JSON di `docs/02-design.md`) | tidak ada
