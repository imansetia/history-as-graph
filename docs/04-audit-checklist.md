# Checklist audit (diperiksa auditor per fase)

## Integritas data
- [ ] Tiap node/edge Nusantara punya `source` yang bisa dicek dan `certainty` yang masuk akal (tanggal Giyanti: 13 Feb 1755).
- [ ] Tidak ada fakta Nusantara tanpa sumber; tidak ada data hasil "tebakan model".
- [ ] JSON beku Wikidata menyimpan QID; sampel 5 fakta dicek manual ke Wikidata.
- [ ] Presisi tanggal tidak dipalsukan (tahun-saja tidak ditampilkan sebagai tanggal pasti).

## Relate & kode
- [ ] Hanya `hag/db.py` yang memanggil `relate.connect`.
- [ ] Server single-thread; tidak ada akses Relate dari thread lain.
- [ ] `python -m hag.build` dari JSON → `.rl` deterministik; `.rl` di-commit dan sinkron dengan JSON.
- [ ] Query "dunia pada tanggal X" memakai predikat edge, bukan replay/filter Python.
- [ ] `pytest -q` hijau; 7 query punya tes.
- [ ] Tidak ada panggilan jaringan saat build/serve.
- [ ] Tidak ada fitur di luar scope v1.

## Submission (syarat Devpost)
- [ ] Repo publik, topic `relate`.
- [ ] README menjawab: kenapa Relate, bagaimana dipakai, mode penyimpanan + alasan, cara juri memeriksa `.rl`.
- [ ] Fresh clone → install → build/serve berjalan.
- [ ] Video 1–2 menit menunjukkan: slider tanggal, Giyanti, satu query galeri, file `.rl`.
- [ ] Submit ≤ 08.30 WIB.
