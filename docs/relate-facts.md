# Fakta Relate yang sudah diverifikasi (Dec 2026)

Sumber: blog peluncuran neo4j.com (11 Nov 2026), skrip install relatedb.ai, dokumen skill di dalam wheel `relate-db 1.6.0`,
dan tes `tests/test_smoke_rl.py` (lulus).

- Open source, Rust, embedded, tanpa server. Bahasa kueri: **Cypher** (juga GQL). Binding: Python, JS, Rust, Java, Go, Swift; WASM.
- Python: `pip install relate-db==1.6.0` → `import relate`.
- `relate.connect(path)`: `path` = direktori, `":memory:"`, atau **file `.rl`**. Tes membuktikan `x.rl` terbentuk sebagai FILE tunggal (±32 KB kosong).
- `relate.connect(path, read_only=True)`: store harus sudah ada; tidak ada tulis/checkpoint.
- **Kunci:** satu penulis per database. Bundel `.rl` hanya bisa dibuka **satu proses pada satu waktu**; pembaca di samping penulis gagal
  dengan `storage locked: <path>`. Store **direktori** boleh banyak pembaca + satu penulis.
- **Thread-affine** (`threadsafety=1`): koneksi hanya boleh dipakai di thread yang membukanya; thread lain → `ProgrammingError`.
- Parameter `$nama` lewat dict: `db.execute("... $d", {"d": "1755-02-13"})`. Parameter hilang → error; kirim `None` untuk null.
- Hasil: tiap baris `Record` (dict + akses atribut: `row["x"]`, `row.x`); `.to_dict()` JSON-ready; `.data()` bentuk driver Neo4j.
- Temporal: Cypher `date('1755-02-13')`; kembali sebagai `datetime.date`-like. Tahun di luar 1..9999 kembali sebagai string ISO (tidak relevan di sini).
- Transaksi: `db.autocommit = False` lalu `db.commit()` / `db.rollback()`. Menutup dengan transaksi terbuka = rollback.
- Statement timeout: `conn.statement_timeout = detik`.
- CLI `relate` (installer: `curl -sSfL https://relatedb.ai/install.sh | bash`, memverifikasi tanda tangan ed25519; butuh `ssh-keygen`).
  Contoh dari blog: `relate --database :memory: "<cypher>"`. Dipakai juri untuk memeriksa `.rl`: `relate --database data/history.rl "<cypher>"`
  (bentuk tepatnya HARUS dicek dengan `relate --help` / `relate agent-context` setelah terpasang; jangan ditulis di README sebelum dicoba).
- Pola query "dunia pada tanggal X" (sudah dites): `WHERE r.from <= date($d) AND (r.to IS NULL OR date($d) < r.to)` — interval setengah terbuka `[from, to)`.
- Properti list string (mis. `aliases`) tersimpan lewat parameter Cypher dan terbaca kembali identik setelah `close()` + reopen `read_only=True` (`tests/test_relate_props.py`, Q-06).
- Ada `relate.viz` di wheel (belum diperiksa) — cek sebelum menulis visualisasi sendiri; UI graf boleh memakai library JS biasa.
- Belum diverifikasi: ukuran `.rl` untuk ribuan node, waktu buka per request, perilaku `relate` CLI terhadap file yang sedang dibuka server.
