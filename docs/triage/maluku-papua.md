# Triase Maluku–Papua (R2-09)

Tanggal: 2026-12-26. Lingkup: semua kandidat dan benih berwilayah Maluku–Papua, ditambah enam kandidat tanpa wilayah yang terletak di sana (Iha, Sahulau, Sekar, Patipi, Arguni, dan Republik Maluku Selatan). Ternate dan Kaimana sudah ada sejak percontohan.

| Keputusan | Jumlah |
|---|---|
| Naik ke Tingkat 1 | 14 |
| Duplikat | 1 |
| Ditolak | 4 |
| Belum cukup sumber | 0 |

2 dari 14 entri punya rentang tanggal lengkap; 6 berstatus `limited`.

## Naik ke Tingkat 1
| Polity | Tipe | Mulai | Akhir | Status bukti | Sumber |
|---|---|---|---|---|---|
| Kesultanan Tidore (`pol:tidore`) | `sultanate` | – | – | `confirmed` | widjojo, hagerdal-papua, taniputera, de-clercq, uu60 |
| Kesultanan Bacan (`pol:bacan`) | `sultanate` | – | – | `confirmed` | widjojo, taniputera, hagerdal-papua, uu60 |
| Kesultanan Jailolo (`pol:jailolo`) | `sultanate` | – | 1832 | `confirmed` | widjojo, taniputera |
| Salawati (`pol:salawati`) | `kingdom` | – | – | `confirmed` | widjojo, hagerdal-papua, taniputera |
| Waigeo (`pol:waigeo`) | `kingdom` | – | – | `confirmed` | widjojo, hagerdal-papua, taniputera |
| Misool (`pol:misool`) | `kingdom` | – | – | `confirmed` | widjojo, hagerdal-papua, taniputera |
| Obi (`pol:obi`) | `kingdom` | – | – | `limited` | taniputera |
| Banda (`pol:banda`) | `other` | – | 1621 | `limited` | widjojo |
| Iha (`pol:iha`) | `kingdom` | – | – | `limited` | handoko-sirisori, taniputera |
| Sahulau (`pol:sahulau`) | `kingdom` | 1501–1600 | 1858 | `limited` | sudarmika, taniputera |
| Sekar (`pol:sekar`) | `kingdom` | – | – | `confirmed` | taniputera, ernas |
| Patipi (`pol:patipi`) | `kingdom` | – | – | `limited` | taniputera, ernas |
| Arguni (`pol:arguni`) | `kingdom` | – | – | `limited` | taniputera, ernas |
| Republik Maluku Selatan (`pol:maluku-selatan`) | `other` | 1950 | 1950 | `confirmed` | engelenhoven, britannica-ambon |

`–` berarti belum bersumber dan tercatat di `gaps`. Sitasi lengkap ada di `data/registry/polities.json`.

Entri lama yang ikut diperbarui: `pol:ternate` mendapat UU 60/1958 sebagai patokan masa akhirnya (tahun akhir tetap kosong), dan `pol:kaimana` mendapat Taniputera sebagai sumber kedua; tahun mulainya dikosongkan karena kedua sumber berasal dari tradisi yang tidak cocok satu sama lain.

Tabel ini sudah memuat perbaikan audit R2-09 (26 Des 2026).

## Keputusan lain
| Kandidat | Keputusan | Alasan |
|---|---|---|
| Kesultanan Jailolo (`wd:Q56229013`) | duplikat dari `wd:Q98115359` | nama dan tempat sama: Kesultanan Jailolo di Halmahera; Wikidata punya dua item untuk satu kesultanan |
| Raja Ampat (`seed:raja-ampat`) | ditolak | bukan satu polity: Widjojo (hlm. 115) menyebutnya empat kerajaan dengan raja masing-masing, yaitu Salawati, Waigeo, Misool, dan Waigama |
| Seram (`seed:seram`) | ditolak | bukan satu polity: nama pulau; Taniputera (hlm. 847) mendaftar banyak negeri dengan raja masing-masing. Kerajaan Seram 1826-1832 adalah lanjutan Jailolo (hlm. 835) |
| Kei (`seed:kei`) | ditolak | bukan satu polity: nama kepulauan; Adhuri (Selling the Sea, Fishing for Power, ANU Press, hlm. 30-31) mendaftar 22 kerajaan (ratschap) dengan raja masing-masing |
| Onin (`seed:onin-fakfak`) | ditolak | bukan satu polity: nama semenanjung dan kota; Taniputera (hlm. 898) dan Ernas (hlm. 14) menyebut beberapa kerajaan di sana. Raja Onin dalam sumber VOC adalah penguasa Rumbati (Hägerdal, hlm. 224) |

Benih `seed:aru` (Maluku) semula tidak punya kandidat sendiri. Karena namanya sama persis, penggabungan menempelkannya ke Kerajaan Haru di Sumatra (`wd:Q12491026`). Sumber yang dibaca tidak menyebut kerajaan di Kepulauan Aru. Sejak D-24 namanya "Aru (Maluku)" dan benih ini berdiri sendiri di antrean.

## Benih baru
Disebut sumber yang dibaca, tetapi belum ada di registri. **Ditambahkan ke antrean atas persetujuan pemilik (D-24); belum ditriase.**

| Wilayah | Usulan | Sumber |
|---|---|---|
| Raja Ampat | Waigama, Sailolof | Widjojo, hlm. 115-116; Taniputera, hlm. 901-902 |
| Fakfak dan Kaimana | Rumbati (varian Onin), Fatagar, Ati-Ati, Wertuar, Ugar, Namatota | Taniputera, hlm. 898-909; Ernas, hlm. 14; Hägerdal, hlm. 224 |
| Maluku Utara | Loloda, Moro | Taniputera, hlm. 838-840 |
| Ambon, Lease, dan Seram | Hitu, Hoamoal, Honimoa (Siri Sori), Soya, Amahai | Widjojo, hlm. 24-25; Taniputera, hlm. 847-851 dan 894-896; Handoko 2009 |
| Maluku Barat Daya | Kisar | Taniputera, hlm. 836-838 |
| Kelompok | Kerajaan-kerajaan Kei (22 ratschap); negeri-negeri Seram, Seram Laut, dan Gorong | Adhuri, hlm. 30-31; Taniputera, hlm. 827-828 dan 847 |

Samu-Samu, Mapia, Lautaka, dan Nunusaku tidak diusulkan: tiga yang pertama hanya disebut sekilas atau bersumber dari keluarga, dan Nunusaku adalah tempat dalam mitos.

## Cara membaca sumber
- **PDF yang diurai per halaman (D-17):** Taniputera (halaman cetak = halaman PDF - 15), Widjojo (PDF - 26), Hägerdal 2026 (halaman tercetak di berkas), De Clercq, Adhuri, Ernas, Sudarmika dan Handoko, van Engelenhoven (PDF - 1), dan UU 60/1958.
- **OCR pihak ketiga:** Handoko 2009 adalah pindaian, dibaca lewat layanan OCR daring. Nomor halamannya dicocokkan auditor dengan gambar pindaian (audit R2-09).
- **Laman web:** Britannica.
- **Gagal diakses, tidak terbaca:** Andaya, *The World of Maluku* (repositori University of Hawaii menampilkan pemeriksaan bot, 96 MB), van Donkersgoed tentang Banda (ditolak server), dan artikel Handoko tentang Jailolo (terunduh, 13 halaman pindaian, belum di-OCR). Andaya adalah buku pokok untuk wilayah ini; klaim yang bergantung padanya tidak diisikan.
- Bab Maluku dan Papua di Taniputera (hlm. 821-912) dibaca kecuali uraian panjang tentang Ternate dan Tidore, yang hanya dibaca bagian awal dan akhirnya.
