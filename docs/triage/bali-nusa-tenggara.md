# Triase Bali–Nusa Tenggara (R2-02, percontohan)

Tanggal: 2026-12-24. Kandidat diperiksa: 29, yaitu 11 yang wilayahnya sudah diketahui dari benih dan 18 yang sebelumnya tanpa wilayah.

| Keputusan | Jumlah |
|---|---|
| Naik ke Tingkat 1 | 19 |
| Duplikat | 3 |
| Belum cukup sumber | 7 |

Klungkung sudah diproses di R1-05.

## Naik ke Tingkat 1
| Polity | Tipe | Mulai | Akhir | Status bukti | Sumber |
|---|---|---|---|---|---|
| Gelgel (`pol:gelgel`) | `kingdom` | 1353 | 1651–1686 | `confirmed` | suwitha, hagerdal-gelgel |
| Buleleng (`pol:buleleng`) | `kingdom` | 1655–1665 | – | `confirmed` | candrasangkala, farram |
| Mengwi (`pol:mengwi`) | `kingdom` | – | 1891 | `confirmed` | schulte-nordholt, farram |
| Karangasem (`pol:karangasem`) | `kingdom` | – | – | `confirmed` | candrasangkala, farram |
| Jembrana (`pol:jembrana`) | `kingdom` | – | – | `limited` | farram |
| Bedahulu (`pol:bedahulu`) | `kingdom` | 701–800 | 1343–1347 | `limited` | wiki-bedahulu |
| Kesultanan Bima (`pol:bima`) | `sultanate` | – | 1951 | `confirmed` | noorduyn, boers, sila |
| Dompu (`pol:dompu`) | `sultanate` | – | – | `confirmed` | noorduyn, boers |
| Kesultanan Sumbawa (`pol:sumbawa`) | `sultanate` | – | – | `confirmed` | noorduyn, boers |
| Pekat (`pol:pekat`) | `principality` | – | 1815 | `confirmed` | boers |
| Selaparang (`pol:selaparang`) | `principality` | – | 1692 | `confirmed` | candrasangkala |
| Amarasi (`pol:amarasi`) | `principality` | – | – | `confirmed` | hagerdal-timor |
| Sonbai (`pol:sonbai`) | `principality` | – | – | `confirmed` | hagerdal-timor |
| Insana (`pol:insana`) | `principality` | – | – | `confirmed` | hagerdal-timor |
| Lakekun (`pol:lakekun`) | `principality` | – | – | `confirmed` | hagerdal-timor |
| Wewiku-Wehali (`pol:wewiku-wehali`) | `kingdom` | – | – | `confirmed` | hagerdal-timor |
| Sikka (`pol:sikka`) | `kingdom` | 1607 | 1954 | `confirmed` | lewis, wiki-sikka |
| Larantuka (`pol:larantuka`) | `kingdom` | – | 1962 | `confirmed` | barnes |
| Manggarai (`pol:manggarai`) | `kingdom` | 1924–1930 | – | `limited` | worldmark, wiki-manggarai |

`–` berarti belum bersumber dan tercatat di `gaps`. Sitasi lengkap ada di `data/registry/polities.json`.

## Duplikat
| Kandidat | Disamakan dengan | Alasan |
|---|---|---|
| Kingdom of Gelgel (`wd:Q122118517`) | `wd:Q56228986` | kerajaan Gelgel yang sama di Bali; tahun 1265 di Wikidata tidak ditopang sumber yang dibaca |
| Kingdom of Mengwi (`wd:Q122233934`) | `wd:Q109435757` | kerajaan Mengwi yang sama di Bali; hanya satu Mengwi di antara sembilan kerajaan menurut Farram |
| Kerajaan Manggarai (`wd:Q56228991`) | `wd:Q141804637` | kerajaan Manggarai yang sama di Flores; item ini tanpa data lain |

## Belum cukup sumber
| Kandidat | Temuan dan yang dibutuhkan |
|---|---|
| Warmadewa (`seed:warmadewa`) | Dinasti, bukan nama polity: prasasti Blanjong (abad ke-10) menyebut Raja Sri Kesari Warmadewa. Wikipedia mengaitkannya dengan Bedahulu. Pemilik perlu memutuskan apakah benih ini dihapus |
| Kerajaan Bali (`wd:Q12491027`) | Istilah payung untuk deretan kerajaan di Bali (Wikipedia: "a series of Hindu-Buddhist kingdoms"). Usul: ditolak, karena kerajaannya dicatat satu per satu |
| Kerajaan Payangan (`wd:Q56228997`) | Hägerdal (Candrasangkala) hanya mencatat kekalahan Payangan pada 1670 dan letaknya di Gianyar; belum jelas apakah polity |
| Kerajaan Pagesangan (`wd:Q56228993`) | Belum ada sumber terbaca; dicari sebagai kerajaan di Lombok abad ke-18 |
| Noimuti (`wd:Q1995514`) | Hägerdal menyebutnya desa atau negeri di bawah Sonbai yang menjadi pusat perlawanan setelah 1749; belum jelas apakah polity tersendiri |
| Naitimu (`wd:Q57981052`) | Hägerdal hanya menyebut Naitimu dalam mitos asal-usul Belu Utara (hlm. 64) |
| Fialaran (`wd:Q12520053`) | Wikidata menyamakan Tasifeto dengan Fialaran. Hägerdal mencatat Fialaran sebagai kerajaan Tetun; Therik (ANU Press) memuat susunan swapraja Belu Tasifeto 1916. Baca Therik hlm. 25 sebelum memutuskan |

## Audit kelompok dan usulan benih baru
Polity berikut disebut sumber yang dibaca tetapi belum ada di registri. **Belum ditambahkan; menunggu persetujuan pemilik.**

| Kelompok | Usulan benih | Sumber |
|---|---|---|
| Bali | Badung, Bangli, Gianyar, Tabanan | Farram |
| Lombok | Langko | Hägerdal, Candrasangkala |
| Sumbawa | Sanggar, Tambora | de Jong Boers |
| Timor | Amanatun, Amanuban, Biboki, Dirma, Fialaran, Jenilu, Lidak, Sorbian | Hägerdal, Lords of the Land |

Belum diaudit: Sumba, Flores selain Larantuka, Sikka, dan Manggarai, serta Rote, Sabu, Solor, dan Alor.

## Keterbatasan
- 16 dari 19 entri belum punya rentang tanggal lengkap (9 di antaranya tanpa tahun sama sekali), jadi tampil di kolom "tanpa tanggal".
- Farram, Noorduyn, Lewis, dan bagian akhir de Jong Boers dibaca lewat cuplikan teks yang diindeks mesin pencari, bukan seluruh dokumen.
- Buku Hägerdal tentang Timor dibaca lewat teks OCR di archive.org; halaman yang dikutip sudah dicocokkan dengan nomor di teks itu.
