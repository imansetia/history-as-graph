# Triase Jawa, putaran ketiga: Madura dan pesisir (R2-14)

Tanggal: 2026-12-26. Lingkup: 11 benih D-28 dan `wd:Q56228999` (Plakaran) yang tertahan dari putaran kedua, dan satu item yang terjaring saat fetch ulang. Putaran sebelumnya ada di `docs/triage/jawa.md` dan `docs/triage/jawa-2.md`.

| Keputusan | Jumlah |
|---|---|
| Naik ke Tingkat 1 | 11 |
| Duplikat | 3 |
| Ditolak | 1 |
| Belum cukup sumber | 0 |

2 dari 11 entri punya rentang tanggal lengkap; 2 berstatus `limited`.

## Naik ke Tingkat 1
| Polity | Tipe | Mulai | Akhir | Status bukti | Sumber |
|---|---|---|---|---|---|
| Madura Barat (Bangkalan) (`pol:madura-barat`) | `principality` | – | 1885 | `confirmed` | stenross-madura, romadhon-madura, graaf-pigeaud |
| Sumenep (`pol:sumenep`) | `principality` | – | 1883 | `confirmed` | stenross-madura, romadhon-madura, iswahyudi-madura, graaf-pigeaud |
| Pamekasan (`pol:pamekasan`) | `principality` | – | 1858 | `confirmed` | stenross-madura, romadhon-madura |
| Tuban (`pol:tuban`) | `port-polity` | – | 1619 | `confirmed` | graaf-pigeaud |
| Gresik (`pol:gresik`) | `port-polity` | – | 1535 | `confirmed` | graaf-pigeaud |
| Kudus (`pol:kudus`) | `other` | 1540–1549 | 1590 | `confirmed` | graaf-pigeaud |
| Pasuruan (`pol:pasuruan`) | `kingdom` | – | 1616–1617 | `confirmed` | graaf-pigeaud |
| Panarukan (`pol:panarukan`) | `principality` | – | 1639 | `limited` | graaf-pigeaud, margana-blambangan |
| Malang-Lumajang (keluarga Surapati) (`pol:malang-lumajang`) | `principality` | 1686–1687 | 1767–1768 | `confirmed` | margana-blambangan, graaf-pigeaud |
| Wengker (`pol:wengker`) | `kingdom` | – | – | `confirmed` | pradipta, kubontubuh-carey, sofiana-ponorogo |
| Timbanganten (`pol:timbanganten`) | `kingdom` | – | – | `limited` | lasmiyati-ukur |

`–` berarti belum bersumber dan tercatat di `gaps`. Sitasi lengkap ada di `data/registry/polities.json`.

## Keputusan lain
| Kandidat | Keputusan | Alasan |
|---|---|---|
| Kerajaan Plakaran (`wd:Q56228999`) | duplikat dari `seed:madura-barat` | Palakaran adalah kediaman raja Madura Barat, bukan kerajaan lain (Pigeaud dan De Graaf, indeks hlm. 179) |
| Sumenep (`seed:sumenep`) | duplikat dari `wd:Q12488403` | benih D-28 yang sama; item Wikidatanya baru ditemukan saat fetch ulang |
| Wengker (`seed:wengker`) | duplikat dari `wd:Q56392646` | benih D-28 yang sama; item Wikidatanya baru ditemukan saat fetch ulang |
| Pamekasan Madurese (`wd:Q141265750`) | ditolak | bukan polity: dialek Pamekasan dari bahasa Madura; terjaring lewat nama benih Pamekasan |

## Pilihan yang perlu diperiksa auditor
- **Penaklukan 1624 bukan akhir Madura.** Madura Barat dan Sumenep kehilangan kemerdekaan pada 1624, tetapi punya penguasa sendiri lagi sampai dihapus Belanda pada 1885 dan 1883.
- **Akhir karena Mataram** dipakai untuk Tuban (1619), Pasuruan (1616-1617), dan Panarukan (1639), karena sesudahnya diperintah gubernur, penguasanya lari, atau kemerdekaannya dinyatakan berakhir.
- **Gresik berakhir sekitar 1535** karena masuk ke negeri Giri, bukan karena kotanya hilang.
- **Malang-Lumajang** menyatukan masa Surapati di Pasuruan dan keturunannya di Malang dan Lumajang dalam satu entri.
- **Wengker** pada masa Airlangga dan masa Majapahit dicatat dalam satu entri tanpa tanggal.

## Usulan benih baru
Disebut sumber yang dibaca, tetapi belum ada di registri. **Belum ditambahkan; menunggu pemilik (Q-30).**

| Usulan | Sumber |
|---|---|
| Lamajang (Lumajang pada masa Wiraraja, akhir abad ke-13) | Pigeaud dan De Graaf, hlm. 17 |

## Cara membaca sumber
- **PDF yang diurai per halaman (D-17).** Selisih halaman cetak terhadap halaman PDF: Pigeaud dan De Graaf (-10), Stenross (-19), Romadhon (-5), Margana bab 1 (+15) dan bab 2 (+51), Pradipta (+169), Kubontubuh dan Carey (-14), Lasmiyati (+380), dan Sofiana (+20). Halaman Iswahyudi disebut menurut halaman PDF.
- **Gagal diakses, tidak terbaca:** artikel tentang Cakraningrat I (El Tarikh 2023), artikel tentang pemberontakan di Blega (Universitas Syiah Kuala 2024), dan artikel tentang Masjid Jamik Sumenep (Sinektika 2024).
