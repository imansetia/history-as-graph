# Triase Kalimantan, putaran kedua (R2-06)

Tanggal: 2026-12-26. Lingkup: 20 benih yang ditambahkan lewat D-18, yang menghasilkan 22 kandidat (termasuk `wd:Q142450184`). Putaran pertama ada di `docs/triage/kalimantan.md`.

| Keputusan | Jumlah |
|---|---|
| Naik ke Tingkat 1 | 20 |
| Duplikat | 1 |
| Ditolak | 1 |

13 dari 20 entri punya rentang tanggal lengkap; 2 berstatus `limited`.

## Naik ke Tingkat 1
| Polity | Tipe | Mulai | Akhir | Status bukti | Sumber |
|---|---|---|---|---|---|
| Sukadana (dinasti Raja Akil) (`pol:sukadana`) | `kingdom` | 1827 | 1956–1959 | `confirmed` | taniputera, uu27 |
| Belitang (Kapuas) (`pol:belitang-kapuas`) | `kingdom` | – | – | `limited` | taniputera, sekadaukab |
| Bunut (`pol:bunut`) | `kingdom` | 1813–1821 | 1909–1910 | `confirmed` | taniputera, suprianto, rahmayani |
| Jongkong (`pol:jongkong`) | `kingdom` | 1800 | 1917 | `confirmed` | taniputera, suprianto, rahmayani |
| Piasa (`pol:piasa`) | `kingdom` | – | 1916–1917 | `confirmed` | taniputera, suprianto, rahmayani |
| Selimbau (`pol:selimbau`) | `kingdom` | – | 1917–1923 | `confirmed` | taniputera, suprianto, rahmayani |
| Silat (`pol:silat`) | `kingdom` | – | 1910 | `confirmed` | taniputera, rahmayani, suprianto |
| Suhaid (`pol:suhaid`) | `kingdom` | 1700 | 1910–1916 | `confirmed` | taniputera, suprianto, rahmayani |
| Heshun (`pol:heshun`) | `federation` | 1776–1807 | 1853–1854 | `confirmed` | yuan1, yuan6, ji, taniputera |
| Santiaogou (`pol:santiaogou`) | `other` | 1819–1822 | 1850 | `confirmed` | yuan2, yuan4, ji, taniputera |
| Cantung (`pol:cantung`) | `kingdom` | 1780–1825 | 1903–1905 | `confirmed` | effendi, taniputera |
| Batulicin (`pol:batulicin`) | `kingdom` | 1780–1825 | 1903–1905 | `confirmed` | effendi, taniputera |
| Buntar Laut (`pol:buntar-laut`) | `kingdom` | 1780 | 1846 | `confirmed` | effendi, taniputera |
| Cingal (`pol:cingal`) | `kingdom` | 1800 | 1903–1905 | `confirmed` | effendi, taniputera |
| Manunggul (`pol:manunggul`) | `kingdom` | 1800–1820 | 1903–1905 | `confirmed` | effendi, taniputera |
| Sampanahan (`pol:sampanahan`) | `kingdom` | 1820–1841 | 1903–1905 | `confirmed` | effendi, taniputera |
| Kusan (`pol:kusan`) | `kingdom` | – | 1861 | `confirmed` | mansyur, taniputera, effendi |
| Pulau Laut (`pol:pulau-laut`) | `kingdom` | 1850 | 1903–1905 | `confirmed` | taniputera, yahya, effendi |
| Sabamban (`pol:sabamban`) | `kingdom` | – | 1903–1905 | `confirmed` | taniputera, effendi |
| Sebuku (Tidung) (`pol:sebuku-tidung`) | `federation` | – | – | `limited` | taniputera |

`–` berarti belum bersumber dan tercatat di `gaps`. Sitasi lengkap ada di `data/registry/polities.json`. Akhir `pol:tanah-bumbu` juga diselaraskan menjadi 1903–1905.

## Keputusan lain
| Kandidat | Keputusan | Alasan |
|---|---|---|
| 大港公司 (`wd:Q142450184`) | duplikat `seed:heshun` | Kongsi Dagang (Taikong): anggota Heshun yang paling kuat, namanya dipakai untuk seluruh persekutuan (Yuan, bab 1) |
| Jongkong (`wd:Q75012728`) | ditolak | bukan polity: perahu kayu dari Indonesia (deskripsi Wikidata) |

`wd:Q12502383` (Pamukan) dan `wd:Q19746546` (Nan Sarunai) dari putaran pertama tetap menunggu sumber yang lebih baik.

## Usulan benih baru
Disebut sumber yang dibaca, tetapi belum ada di registri. **Belum ditambahkan; menunggu pemilik (Q-20).**

| Wilayah | Usulan | Sumber |
|---|---|---|
| Kalimantan Barat | Hulu Aik; Pinoh dan Kapuas Hulu (neo-swapraja) | Taniputera, hlm. 159; UU 27/1959, hlm. 4 (Pasal 1 angka 18 dan 19) |
| Kalimantan Utara | Mandul, Sembawang, Sesayap | Taniputera, hlm. 351 |

## Cara membaca sumber
- **PDF yang diurai per halaman (D-17):** Taniputera (halaman cetak = halaman PDF - 15), Effendi, UU 27/1959, Suprianto dkk. (halaman cetak = halaman PDF + 273; diunduh lewat salinan Wayback Machine), Rahmayani dkk. (PDF - 1), Ji (PDF - 8), Yahya dan Effendi (PDF + 670), dan Lintasan Sejarah Maritim (PDF - 15).
- **Laman web:** Yuan dibaca di salinan daring situs penulis, jadi locator-nya bab dan bagian, bukan halaman. Yang dibaca adalah bagian yang dikutip, bukan seluruh bab. Laman Pemerintah Kabupaten Sekadau dicatat sebagai `other`.
- **Tidak terbaca:** *Nanga Bunut: Suatu Tinjauan Sejarah Sosial Budaya* (81 halaman, semuanya pindaian tanpa lapisan teks), artikel Gandasari tentang Selimbau (server tidak merespons), dan artikel Okushima tentang Tidung (hanya ditemukan di ResearchGate dan Academia.edu, jadi tidak dibuka).
- **Bukan sumber mandiri:** buku Lintasan Sejarah Maritim memuat ulang tulisan Effendi tentang Tanah Bumbu, jadi yang dipakai hanya bab Mansyur tentang Pagatan, untuk Kusan.
- **Catatan kaki Taniputera diperiksa:** bagian Batulicin, Cantung, dan Buntar Laut sebagian merujuk Wikipedia (hlm. 283-284). Karena itu tahun untuk ketiganya diambil dari Effendi, yang memakai laporan Schwaner (1853).
- Daftar raja Suhaid, Jongkong, dan Selimbau dalam Suprianto dkk. memakai tahun bulat dan sebagian bersifat tradisi; ini ditulis di `note` atau `notes`.
