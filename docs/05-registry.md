# Registri polity Nusantara — spesifikasi tahap 1 (R1)

Tujuan: semua polity yang diketahui tercatat dengan status kedalaman yang jujur. "Lengkap" berarti lengkap menurut
sumber yang sudah diaudit pada tanggal tertentu, bukan klaim mutlak.

Kemajuan selalu dilaporkan dengan dua angka terpisah: **cakupan** (berapa yang tercatat) dan **kedalaman** (tingkat berapa).

## Batas tahap 1
- Hanya data, validator, importir, dan laporan. **`data/history.rl`, `hag/build.py`, API, dan UI tidak berubah.**
  Memuat polity Tingkat ≥ 1 ke graf adalah tahap berikutnya.
- Data Mataram (`data/curated/nusantara.json`) tidak disentuh.
- Relasi antar-polity (`SUCCEEDED_BY`, `VASSAL_OF`) dan daftar penguasa ditunda ke Tingkat 2.

## Berkas
```
data/registry/seeds.json          benih audit per wilayah (sudah ada; jangan diubah importir)
data/registry/raw/wikidata.json   hasil fetch beku + meta
data/registry/raw/cliopatria.json hasil ekstraksi beku + meta (tanpa geometri)
data/registry/candidates.json     Tingkat 0: antrean + keputusan triase
data/registry/polities.json       Tingkat ≥ 1: entri terverifikasi
docs/registry-coverage.md         matriks wilayah × abad (dihasilkan, jangan diedit tangan)
hag/registry/                     common.py, validate.py, fetch_wikidata.py, extract_cliopatria.py, merge.py, coverage.py
tests/test_registry_*.py          tes tiap modul, tanpa jaringan
docs/audit/                       hasil audit
```

Perintah (semua dari root repo; exit 0 = berhasil, 1 = gagal; `--dir` bawaan `data/registry`, dipakai tes):
```
python -m hag.registry.validate            [--dir D]   periksa seeds, raw (bila ada), candidates, polities
python -m hag.registry.fetch_wikidata      [--dir D]   jaringan → raw/wikidata.json
python -m hag.registry.extract_cliopatria ZIP [--dir D]   ZIP yang sudah diunduh → raw/cliopatria.json
python -m hag.registry.merge               [--dir D]   raw + seeds → candidates.json
python -m hag.registry.coverage            [--dir D] [--out F]   → docs/registry-coverage.md
```
**Urutan impor: `fetch_wikidata` → `extract_cliopatria` → `merge`, lalu ulangi `fetch_wikidata` → `merge` bila `merge` mencetak
`INCOMPLETE`.** Cliopatria dapat menambah QID yang belum pernah diambil; tanpa ulangan, tanggalnya tetap tahun peta.

Hanya `fetch_wikidata` yang memakai jaringan. Berkas raw ditulis utuh atau tidak sama sekali: bila fetch gagal di tengah,
berkas lama tetap ada.

## Format `seeds.json`
```json
{"meta": {"origin": "…", "note": "…"},
 "seeds": [{"id": "seed:aru-haru", "kind": "polity", "name": "Aru", "variants": ["Haru"], "region": "sumatra"}]}
```
Semua kolom wajib. `id` unik, berawalan `seed:` untuk `kind: polity` dan `group:` untuk `kind: group`; `region` dari daftar wilayah di bawah; `variants` boleh `[]`.
Sumber penemuan semua benih adalah dokumen di `meta.origin`.

## Format berkas mentah
```json
{"meta": {"fetched_at": "2026-12-23", "endpoints": ["https://…"], "query_version": 2,
          "queries": {"class": "SELECT …", "subclass": "SELECT …", "name": "…", "excluded_p31": "Q5 Q4167410"},
          "license": "CC0", "counts": {"class": 0, "name": 0, "excluded": 0}},
 "items": [{"qid": "Q3284315", "redirected_from": [], "labels": {"id": "Samudra Pasai", "en": "Samudra Pasai"},
            "aliases": {"id": [], "en": []}, "p31": ["Q3024240"], "is_polity_class": true,
            "start": {"time": "+1267-00-00T00:00:00Z", "precision": 9}, "end": null,
            "coord": null, "found_by": ["class", "name:seed:samudra-pasai"]}]}
```
```json
{"meta": {"fetched_at": "2026-12-23", "tag": "v0.2.2", "file": "cliopatria.geojson.zip", "bytes": 0, "sha256": "…",
          "license": "CC BY 4.0", "attribution": "…"},
 "items": [{"name": "…", "qid": null, "wikipedia": null, "match": ["centroid"],
            "phases": [{"from": 1300, "to": 1350, "bbox": [95.0, 1.0, 104.0, 6.0]}]}]}
```
Nilai di atas contoh bentuk, bukan data. Item unik dan diurutkan (`qid`; `name` lalu `qid`) supaya diff terbaca.
- `found_by`: `class`, `name:<id benih>`, atau `candidate` (QID kandidat yang sudah ada, ditanya ulang supaya pengalihan QID dan
  item yang hanya ditemukan Cliopatria ikut terisi). Jadi raw bergantung pada `seeds.json` dan `candidates.json`.
- `labels`: `id` dan `en`. Bila keduanya tidak ada, simpan semua label bahasa lain (kode bahasa Wikidata, termasuk `mul`).

 Bila Wikidata punya beberapa
nilai tanggal, ambil peringkat `preferred`, lalu yang paling awal untuk `start` / paling akhir untuk `end`.

## Tingkat kedalaman
| Tingkat | Nama | Wajib |
|---|---|---|
| 0 | Kandidat | ada di `candidates.json` |
| 1 | Stub terverifikasi | `id`, `name`, `region`, `scope`, `type`, `evidence_status`, `start`, `end`, `sources` ≥ 1 yang **dibaca** |
| 2–4 | Dasar, terkurasi, benang | didefinisikan pada tahap berikutnya; validator menolak `level` > 1 untuk sekarang |

Kolom yang tidak diketahui diisi `null` dan disebut di `gaps`. Kolom yang terisi tetapi tidak ditopang sumber juga masuk
`gaps` (lihat aturan sumber). Jangan mengarang supaya entri naik tingkat.

## Format `candidates.json`
```json
{"candidates": [{
  "id": "wd:Q3284315",
  "names": [{"text": "Samudra Pasai", "lang": "id"}],
  "qid": "Q3284315", "qid_aliases": [],
  "discovered_via": ["wikidata:name", "cliopatria", "seed"],
  "seed_refs": ["seed:samudra-pasai"],
  "region_guess": "sumatra",
  "start_raw": {"earliest": 1267, "latest": 1267, "via": "wikidata"},
  "end_raw": {"earliest": 1521, "latest": 1521, "via": "wikidata"},
  "coord": [97.2, 5.1],
  "status": "unreviewed",
  "status_ref": null,
  "status_reason": null,
  "reviewed": null
}]}
```
- `id`: `wd:<QID>` bila punya QID saat pertama dibuat; jika tidak, `clio:<slug>` atau `seed:<slug>`. **`id` tidak pernah
  berubah setelah dibuat.** Aturan pencocokan ada di "Identitas kandidat".
- `coord` = `[bujur, lintang]` atau `null`.
- `start_raw`/`end_raw`: bilangan bulat hasil konversi importir, bukan teks bebas. Tanggal Wikidata didahulukan; bila tidak
  ada, pakai tahun peta Cliopatria (`via: "cliopatria"`); bila tidak ada juga, `null`.
- `status`:
  | Nilai | Syarat |
  |---|---|
  | `unreviewed` | bawaan hasil impor |
  | `promoted` | `status_ref` = `pol:…` yang ada di `polities.json` |
  | `duplicate` | `status_ref` = id kandidat lain yang statusnya bukan `duplicate` (jadi rantai dan lingkaran otomatis ditolak); `status_reason` wajib |
  | `rejected` | `status_reason` wajib; bukan entri inti (pihak luar, pemerintahan kolonial, bukan polity). Pihak luar tetap dapat menjadi aktor terkait di Tingkat 2 (D-13) |
  | `reference` | `status_reason` wajib; negara modern penerus, hanya rujukan dan tidak dihitung di matriks (D-13) |
- Status selain `unreviewed` wajib punya `reviewed` (tanggal ISO). `unreviewed` boleh punya `reviewed` + `status_reason`
  (sudah dilihat, belum bisa diputuskan), tetapi tidak boleh punya `status_ref`.
- `names` memuat label dan alias Wikidata, nama Cliopatria, dan nama benih; teks yang sama ditulis sekali. Alias di bawah tiga huruf
  dibuang karena biasanya kode negara.
- **Kandidat tidak pernah dihapus.** Impor ulang hanya menambah kandidat dan melengkapi data mentah. `status`,
  `status_ref`, `status_reason`, `reviewed`, dan nama yang ditambahkan manusia tidak boleh tertimpa.
- `region_guess` hanya dari kecocokan benih; selain itu `null`. Jangan menebak wilayah dari koordinat.
  Setelah `reviewed` terisi, wilayah boleh ditetapkan manusia dan tidak ditimpa `merge.py`; sebelum itu validator menolak nilai
  yang tidak sama dengan wilayah tunggal dari `seed_refs`.

## Identitas kandidat (aturan `merge.py`)
Diproses berurutan: Wikidata, Cliopatria, lalu benih.

| Data masuk | Cocok dengan | Tindakan |
|---|---|---|
| Item Wikidata | kandidat dengan `qid` atau `qid_aliases` sama | lengkapi kandidat itu |
| Item Wikidata | tidak ada, dan `is_polity_class` benar atau `p31` kosong | kandidat baru `wd:<QID>` |
| Item Wikidata | tidak ada, `p31` terisi tetapi bukan kelas polity, dan QID-nya tidak ada di Cliopatria | tetap di raw; hanya dihitung di laporan |
| Cliopatria dengan QID | kandidat dengan `qid`/`qid_aliases` sama | lengkapi kandidat itu |
| Cliopatria dengan QID | tidak ada | kandidat baru `wd:<QID>`, juga bila `p31`-nya di raw bukan kelas polity (D-12) |
| Cliopatria tanpa QID | `id` `clio:<slug>` yang sama | lengkapi; jika belum ada, buat baru |
| Benih polity | nama ternormalisasi sama dengan kandidat selain `seed:` dan `rejected` | tambah `seed_refs` + `region_guess` ke **semua** yang cocok; lebih dari satu = ambigu, cetak di laporan |
| Benih polity | tidak ada | kandidat baru `seed:<slug>` |

- **"Lengkapi"** = menambah `names`, `discovered_via`, `seed_refs`, dan mengisi kolom mentah. Status triase tidak disentuh.
- Kesamaan **nama** tidak pernah menggabungkan dua kandidat; itu hanya usulan duplikat. Hanya kesamaan QID yang menggabungkan.
- **QID dialihkan** (A → B): `id` tetap; `qid` menjadi B; A masuk `qid_aliases`. Bila B sudah menjadi kandidat lain, keduanya
  tetap ada, triasenya tidak berubah, dan pasangan itu diusulkan sebagai duplikat. Data baru untuk B masuk ke kandidat
  yang `id`-nya `wd:B`.
- **Dua QID untuk satu polity**: tetap dua kandidat sampai manusia menandai salah satunya `duplicate`.
- Kandidat `seed:` yang belakangan cocok dengan item impor baru tetap ada dan diusulkan sebagai duplikat.
- Kandidat yang hilang dari impor berikutnya tetap dipertahankan.
- Nama benih boleh sama: `seed:aru-haru` (Sumatra) dan `seed:aru` (Maluku) adalah polity berbeda. Pakai kasus ini di tes.
  Di `seeds.json` yang kedua kini bernama "Aru (Maluku)" supaya tidak menempel ke Haru (D-24).
- Dua benih berwilayah berbeda cocok ke satu kandidat → `region_guess: null` dan masuk laporan ambigu.
- Slug bentrok untuk nama Cliopatria yang berbeda → akhiran `-2`, `-3` menurut urutan nama.

Tes wajib: impor ulang identik (berkas sama persis); QID dialihkan, termasuk ke QID yang sudah menjadi kandidat; Cliopatria dan
Wikidata ber-QID sama; benih cocok dengan kandidat lama; dua polity bernama sama tetap terpisah; rantai `duplicate` ditolak.

## Format `polities.json`
```json
{"polities": [{
  "id": "pol:samudra-pasai",
  "level": 1,
  "name": "Samudra Pasai",
  "names": [{"text": "Samudera Pasai", "lang": "id", "source": "src:contoh"}],
  "region": "sumatra",
  "other_regions": [],
  "scope": "core",
  "type": "sultanate",
  "type_notes": null,
  "evidence_status": "limited",
  "start": {"earliest": 1201, "latest": 1300, "precision": "century", "source": "src:contoh", "note": null},
  "end": null,
  "external_ids": {"wikidata": "Q3284315"},
  "sources": [{"id": "src:contoh", "citation": "…", "url": "https://…", "locator": "hlm. 12", "accessed": "2026-12-22",
               "kind": "academic", "supports": ["name", "region", "start"]}],
  "gaps": ["type", "end"],
  "notes": null,
  "audited": "2026-12-22"
}]}
```
- **`id` stabil**: `pol:<slug>`, tidak ikut berubah saat nama utama atau QID berubah. QID hanya atribut, karena QID
  bisa dialihkan (contoh nyata: Q65286028 → Q2122499).
- `region`: `sumatra`, `jawa`, `bali-nusa-tenggara`, `kalimantan`, `sulawesi`, `maluku-papua`, `perbatasan`.
- `scope`: `core` (Nusantara), `border` (perbatasan/terkait, mis. Malaka, Johor, Timor bagian timur).
- `region` = wilayah pusat kekuasaan utama, satu saja, dan hanya ini yang dipakai matriks. Wilayah lain yang pernah dikuasai
  atau ditempati pusatnya masuk `other_regions` (tanpa mengulang `region`).
- `name` = nama pilihan kurator. `names[]` = nama yang benar-benar tertulis di sumber, masing-masing dengan `source`.
- **Perubahan bentuk, agama negara, ibu kota, atau status (mandiri → bawahan/protektorat) tidak otomatis membuat polity baru.**
  Polity baru hanya bila sumber memperlakukannya sebagai entitas terpisah, mis. pecahan Mataram.
  `type` = bentuk yang paling lama berlaku; bentuk lain dijelaskan di `type_notes`. Riwayat bentuk dan status yang bertanggal
  dikerjakan di Tingkat 2.
- Aturan perbatasan: region `perbatasan` ⇔ `scope: border`. Pihak luar (VOC, Belanda, dst.) dan pemerintahan
  kolonial bukan entri registri, tetapi dapat menjadi aktor terkait. Polity historis abad ke-20 dan negara bentukan 1945–1950 tetap masuk (D-13).
- `type`: `kingdom`, `sultanate`, `kedatuan`, `principality`, `port-polity`, `federation`, `customary`, `other`
  (`other` wajib menjelaskan di `notes`).
- `evidence_status`: `confirmed`, `limited`, `tradition`, `conjecture`.
- `sources[].id`: `src:<slug>`, unik di dalam entri, tidak berubah. Kolom `source` di `names`/`start`/`end` merujuk id ini.
- `sources[].kind`:
  | Nilai | Isi |
  |---|---|
  | `primary` | prasasti, naskah, arsip, perjanjian, atau edisi/terjemahannya |
  | `academic` | buku, artikel, tesis, atau disertasi ilmiah dengan penulis dan penerbit/kampus yang jelas |
  | `reference` | ensiklopedia atau katalog dengan redaksi yang jelas (mis. Britannica), lembaga arsip, museum, perpustakaan nasional |
  | `wiki` | Wikipedia dan wiki lain |
  | `dataset` | Wikidata, Cliopatria |
  | `other` | blog, situs wisata, berita, situs keluarga kerajaan |
- **Aturan penopang.** `supports` hanya berisi `name`, `region`, `type`, `start`, `end`, dan hanya bila sumber itu menyatakannya.
  - Untuk Tingkat 1, minimal **satu sumber yang sama** (selain `dataset` dan `other`) harus menopang `name` **dan** minimal satu dari
    `region`, `type`, `start`, `end`. Sumber lain di entri itu boleh hanya menopang satu kolom.
  - Setiap kolom dari `region`, `type`, `start`, `end` yang tidak ditopang satu pun sumber selain `dataset` wajib ada di `gaps`.
  - Kolom yang terisi dan sudah ditopang tidak boleh ada di `gaps`. Sumber yang dikutip `names[]` wajib menopang `name`.
  - `start`/`end` yang terisi wajib menunjuk `source` yang `supports`-nya memuat kolom itu.
  - Wikidata dan Cliopatria (`dataset`) adalah sumber **penemuan**; keduanya saja tidak cukup untuk Tingkat 1.
  - `confirmed` wajib ditopang `primary`, `academic`, atau `reference` untuk `name` dan minimal satu kolom lain. Jika
    penopangnya hanya `wiki`, maksimal `limited`. `other` hanya pelengkap; sendirian tidak cukup untuk Tingkat 1.
  - Awal daftar raja atau masa pemerintahan bukan tahun berdiri, kecuali sumber menyebut raja itu pendirinya dan memberi tahunnya secara
    wajar. Tahun bulat yang berurutan, atau tahun yang bertentangan di sumber yang sama, masuk `notes`.
    Begitu juga usia prasasti, pergantian dinasti atau gelar, dan pemindahan ibu kota.
  - Sebaliknya, akhir pemerintahan seorang raja, tahun perlawanan, atau perubahan status di bawah penjajah bukan tahun akhir, kecuali
    sumber menyatakan polity-nya bubar, digabung, atau diturunkan menjadi distrik.
  - `evidence_status` menilai keberadaan polity, namanya, dan satu kolom lain, **bukan** ketepatan tahunnya. Keraguan atas tahun ditulis di
    `note`. Pakai `limited` bila satu-satunya sumber adalah satu ensiklopedia, atau bila keberadaannya sebagai polity tersendiri masih lemah:
    misalnya hampir selalu diperintah bersama tetangganya (Manunggul), atau sumber lain hanya menyebutnya swapraja atau kewedanaan tanpa
    keterangan tentang bentuk dan asal-usulnya (Lore, Sekadau). Alasannya ditulis di `notes`.
  - Periksa catatan kaki ensiklopedia. Klaim yang di sana bersumber dari wiki, blog, atau media sosial diperlakukan setara `wiki`/`other`:
    tidak dipakai sendirian untuk `start`/`end`, dan asalnya disebut di `notes`.
  - Tulis hanya sumber yang benar-benar dibuka. `accessed` = tanggal dibaca.
  - `url` sebaiknya bisa dibuka tanpa akun (repositori kampus, DOI, salinan terbuka). Bila tidak ada, `locator` menyebut bagian yang
    terbuka. Tanggal tidak boleh bergantung hanya pada sumber yang isinya tertutup bagi pembaca umum, kecuali tertulis di `note`.
- `audited` = tanggal audit terakhir. Riwayat perubahan tingkat dibaca dari git; tidak disimpan di JSON.

### Tanggal dengan ketidakpastian
- `start`/`end` = rentang tahun `[earliest, latest]` (inklusif, bilangan bulat, **tahun astronomis**: 1 M = 1, 1 SM = 0, 2 SM = −1), atau `null` bila tidak diketahui.
- `precision`: `year` (earliest = latest), `decade`, `century`, `range`. Abad ke-13 = 1201–1300.
- Sumber bertentangan → pakai `range` yang mencakup semua versi dan jelaskan tiap versi di `note`.
- `start.latest` boleh melewati `end.earliest`; yang ditolak hanya bila `start.earliest > end.latest`.
- Registri **tidak** memakai Cypher `date`. Aturan `[from, to)` tetap hanya untuk graf.
- Presisi Wikidata: ≥ 9 → `year`; 8 → `decade`; 7 → `century`; < 7 → `null`.
- **Ambil tanggal dari JSON (`wbgetentities`), bukan dari SPARQL.** Keduanya memakai angka berbeda untuk tahun SM: wafatnya
  Caesar (44 SM, Q1048) tertulis `-0044` di JSON dan `-0043` di WDQS/QLever (diperiksa 23 Des 2026).
- Konversi dari JSON, `n` = angka tahun tanpa tanda:
  | Presisi | Masehi | Sebelum Masehi |
  |---|---|---|
  | tahun | `n` | `1 − n` |
  | dekade | `d = ⌊n/10⌋·10` → `d` s.d. `d+9` | `d = ⌊n/10⌋·10` → `−8 − d` s.d. `1 − max(d, 1)` |
  | abad | `c = ⌈n/100⌉` → `100(c−1)+1` s.d. `100c` | `c = ⌈n/100⌉` → `1 − 100c` s.d. `−100(c−1)` |

  Tes: `+1300`/7 → 1201–1300; `+1301`/7 → 1301–1400; `-0044`/9 → −43; `-0044`/8 → −48 s.d. −39; `-0100`/7 → −99 s.d. 0.

## Sumber kandidat
**Wikidata, dua jalur, keduanya wajib.** Uji 22 Des 2026: jalur kelas memberi 207 item tetapi melewatkan Samudra Pasai,
Gorontalo, Soppeng, Bacan, Karangasem, dan Sumbawa. Semuanya ADA di Wikidata; sebagian tanpa `P17`, sebagian tanpa `P31`.
1. *Kelas* (SPARQL): `P31/P279*` ∈ {Q3024240, Q417175, Q12759805, Q7269, Q1250464} dan terkait Indonesia lewat
   `P17`, `P276`, `P1366`, atau `P36/P17` = Q252.
2. *Nama* (`wbsearchentities`, bahasa `id` lalu `en`): setiap benih `kind: polity`, dengan varian dan awalan
   "Kerajaan"/"Kesultanan". Ambil maks 5 hasil per nama. Tempat, orang, dan artikel lain yang
   bernama sama ikut muncul: buang manusia (Q5) dan halaman disambiguasi (Q4167410), catat jumlahnya di `meta.counts.excluded`.
   Item lain tetap disimpan di raw dengan `is_polity_class`; yang menjadi kandidat ditentukan `merge.py`.

`is_polity_class` = salah satu `P31` adalah atau turunan (`P279*`) dari lima kelas di atas. Hasil uji 23 Des 2026: Samudra Pasai,
Soppeng, Bacan, Karangasem, dan item untuk kedelapan stub percontohan termasuk kelas polity; Gorontalo dan Sumbawa tidak punya `P31`,
jadi tetap lolos. Untuk Kutai hanya ditemukan satu item, Q12491399 "Kutai Sultanate"; namanya tidak akan cocok otomatis dengan
benih Kutai mana pun, jadi hubungannya diputuskan manusia di R1-05.

QLever dipakai lebih dulu dan WDQS menjadi cadangan (D-12). `Retry-After` dan User-Agent mengikuti `hag/fetch_wikidata.py`. Lisensi CC0.

**Cliopatria** (Seshat, CC BY 4.0), rilis dipin **v0.2.2**, berkas `cliopatria.geojson.zip` (±47 MB saat diperiksa 22 Des 2026).
Catat versi, nama, ukuran, dan lisensi yang **benar-benar** ditemui saat mengunduh; bila lisensinya berbeda, berhenti dan laporkan.
- Unduh ke folder sementara, **jangan di-commit**. Unduh sekali;
  importir membaca berkas lokal, jadi menjalankannya lagi tidak mengunduh ulang.
- Ambil fitur `Type = POLITY`. Kotak Nusantara = bujur 94–142, lintang −12–8. Catat semua alasan masuk di `match`:
  | Nilai | Arti | Masuk `candidates.json`? |
  |---|---|---|
  | `centroid` | titik tengah kotak-batas fitur ada di kotak Nusantara | ya |
  | `qid` | wilayahnya menyentuh kotak **dan** QID-nya ada di `raw/wikidata.json` | ya |
  | `name` | wilayahnya menyentuh kotak **dan** nama ternormalisasi sama dengan benih polity | ya |
  | `overlap` | hanya ada titik sudut poligon di dalam kotak | tidak; daftarnya dicetak di laporan untuk diputuskan manusia |

  Syarat menyentuh kotak mencegah nama mirip dari tempat lain: benih "Aru" menemukan Aruba di Wikidata (audit A-02).
  `overlap` menangkap polity yang pusatnya di luar, tetapi juga kekuasaan kolonial; karena itu tidak otomatis menjadi kandidat.
- Satu `Name` = satu item. Simpan **setiap fitur** sebagai `phases` (`from`, `to`, `bbox`), jangan dilebur menjadi satu rentang;
  **buang geometri**. Nama sama dengan QID berbeda = item terpisah.
- Tahunnya adalah tahun peta, bukan bukti berdiri/runtuh. Dipakai hanya untuk `start_raw`/`end_raw`
  (`from` terkecil, `to` terbesar) bila Wikidata tidak punya tanggal.
- Hasil untuk Nusantara belum pernah diuji. Laporkan jumlahnya apa adanya, termasuk bila sedikit.

**Benih** (`seeds.json`): benih polity yang tidak cocok dengan kandidat mana pun menjadi kandidat `seed:<slug>`,
supaya kekosongannya terlihat (lihat "Identitas kandidat"). Benih `kind: group` (mis. "polity Batak") tidak menjadi kandidat, tetapi tampil di
laporan cakupan sebagai kelompok yang belum diaudit.

## Deduplikasi
`merge.py` hanya **mengusulkan**. Pasangan dengan nama ternormalisasi sama (huruf kecil, tanpa diakritik, tanpa kata
"kerajaan/kesultanan/kingdom of/sultanate of/…") dicetak di laporan. Penggabungan diputuskan manusia, karena nama sama bisa
berarti polity berbeda: Kutai Martadipura ≠ Kutai Kertanegara, Mataram Kuno ≠ Mataram Islam. Sebaliknya,
Kerajaan Gowa dan Kesultanan Gowa bisa jadi satu polity yang berganti agama negara. Contoh yang sudah terlihat: Gelgel ×2, Manggarai ×2, Demak ×2.

## Matriks cakupan (`docs/registry-coverage.md`)
- Baris = wilayah + "belum ditentukan". Kolom = "sebelum abad ke-4", abad ke-4 s.d. ke-20, "tanpa tanggal".
- Isi sel: `terverifikasi / kandidat`. Entri masuk ke setiap abad yang mungkin dilewatinya
  (`start.earliest` s.d. `end.latest`). Kandidat memakai `start_raw`/`end_raw` dengan cara sama.
  Bila salah satu ujung tidak diketahui, entri hanya masuk "tanpa tanggal".
- Kandidat `duplicate`, `rejected`, `reference`, dan `promoted` tidak dihitung sebagai kandidat.
- Sel kosong ditulis `·` dengan keterangan: "belum ditemukan atau belum diaudit, bukan bukti tidak ada".
- Di atas matriks, tulis: **"Sel menghitung kemungkinan keberadaan. Satu polity bisa muncul di banyak abad, jadi sel tidak boleh
  dijumlahkan."** Tepat di bawahnya, jumlah unik entri terverifikasi dan kandidat, termasuk berapa yang tanpa tanggal.
- Juga di atas matriks: total per status, total per tingkat, benih yang belum ditemukan, kelompok yang belum diaudit,
  benih ambigu, item Cliopatria yang hanya `overlap`, dan usulan duplikat.
- Deterministik: input sama → berkas sama persis. Laporan memuat dua tanggal dari berkas, bukan jam
  sistem: `fetched_at` raw terbaru, dan `audited`/`reviewed` terbaru.

## Stub percontohan
Majapahit, Sriwijaya, Deli, Klungkung, Kutai Kertanegara, Gowa, Ternate, Kaimana.

Dipilih untuk menguji format, bukan karena paling penting: tanggal prasasti (Sriwijaya), abad saja, polity bernama mirip
(Kutai), berlanjut sampai abad ke-20 (Deli), dan sumber sangat tipis (Kaimana). **Bila Kaimana tidak punya sumber yang bisa
dibaca, biarkan di Tingkat 0 dan laporkan. Itu hasil yang sah.**

## Kriteria selesai R1
R1 membuktikan **pipanya**, bukan kelengkapan registri. Kelengkapan dikerjakan di R2 (`docs/03-tasks.md`).
1. `python -m hag.registry.validate` exit 0.
2. Impor ulang tidak mengubah keputusan triase (dibuktikan dengan tes).
3. Setiap benih polity tercantum di `seed_refs` atau menjadi kandidat `seed:`; setiap wilayah dan abad tampil di matriks.
4. Stub percontohan mencapai Tingkat 1 atau dijelaskan kenapa tidak.
5. `data/history.rl` tidak berubah (hash sama) dan semua tes lama lulus.
