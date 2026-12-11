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
- Constraint unik per label (`CREATE CONSTRAINT <nama> IF NOT EXISTS FOR (n:<Label>) REQUIRE n.id IS UNIQUE`) didukung dan di-enforce (`IntegrityError` bila duplikat; `tests/test_build.py::test_property_types_era_and_unique_constraints`, Q-06).
- Akhiran `.rl` menentukan mode bundel file tunggal: path tanpa akhiran `.rl` (mis. `history.rl.tmp`) dibuat sebagai store direktori; file sementara untuk build atomik wajib berakhiran `.rl` (mis. `history.tmp.rl`; `tests/test_build.py::test_build_idempotent_reopen_readonly_and_cleanup`).
- `CREATE (n:<Label> $props) SET n.<f> = date($d)` dan `CREATE (a)-[r:<TYPE> $props]->(b) SET r.<f> = date($d)` didukung dalam transaksi eksplisit (`autocommit = False` → `commit()`); nilai tanggal kembali sebagai `datetime.date` (`tests/test_build.py::test_property_types_era_and_unique_constraints`, `test_ruled_boundary_dates_and_null_to_not_stored`).
- Ukuran & waktu buka `read_only=True` pada `data/history.rl` penuh (Eropa + Nusantara: 451 node, 943 edge): `.rl` = 676,0 KB (692.224 B); `open_db(read_only=True)` + query G1 + `close()` rata-rata 5× = 15,65 ms (< 300 ms; diuji di `tests/test_build.py::test_real_history_rl_europe_and_nusantara_boundaries`).
- `shortestPath((a)-[:CHILD_OF|MARRIED*1..6]-(b))` didukung beserta `length(p)`, `nodes(p)`, `relationships(p)`, dan list comprehension (`tests/test_gallery.py::test_g4_shortest_family_paths`, Q-06). Catatan: pisahkan `MATCH (a ...)` dan `MATCH (b ...)` dengan `WHERE a <> b` sebelum `MATCH p = shortestPath(...)` (menggabungkan keduanya + `shortestPath` dalam satu `MATCH` memicu `ShortestPathCommonEndNodes`).
- Akses properti dinamis (`keys(n)`, `n[k]`, `keys(r)`, `r[k]`, `substring(...)`), `UNION ALL`, dan `collect({...})` map projection didukung penuh (`tests/test_gallery.py::test_g7_disputed_and_low_both_eras`, `test_g2_active_europe_treaties_on_1914_06_28`).
- `relate.viz` di wheel sudah diperiksa (T-07): hanya wrapper opsional ke `neo4j-viz` (+ `IPython.display`) untuk render notebook/HTML statis; frontend memakai Cytoscape.js 3.35.1 vendored (D-07).
- CLI `relate v1.6.0` (dipasang via `https://relatedb.ai/install.ps1`, diverifikasi ed25519 + SHA-256) diuji pada T-08 terhadap `data/history.rl` (`--read-only --mode table -c "..."` dan `--load data/history.rl`) saat `python -m hag.serve` berjalan: perintah one-shot `--read-only` berhasil antar-request karena server membuka/menutup `.rl` per request; `--load` memuat ke `:memory:` lalu langsung melepas file `.rl`. Catatan `--param`: nilai tanggal `1755-02-13` harus di-quote JSON atau ditulis langsung `date('1755-02-13')` di Cypher.
- Belum diverifikasi: `MERGE` (Q-06, tidak dipakai di v1).


