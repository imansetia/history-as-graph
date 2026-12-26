# Triase Sulawesi, putaran ketiga (R2-07)

Tanggal: 2026-12-26. Lingkup: 17 benih yang ditambahkan lewat D-19, yang menghasilkan 18 kandidat. Putaran sebelumnya ada di `docs/triage/sulawesi.md` dan `docs/triage/sulawesi-2.md`.

| Keputusan | Jumlah |
|---|---|
| Naik ke Tingkat 1 | 17 |
| Ditolak | 1 |

3 dari 17 entri punya rentang tanggal lengkap; 3 berstatus `limited`.

## Naik ke Tingkat 1
| Polity | Tipe | Mulai | Akhir | Status bukti | Sumber |
|---|---|---|---|---|---|
| Kaidipang Besar (`pol:kaidipang-besar`) | `kingdom` | 1911 | 1950–1959 | `confirmed` | taniputera, pendidikan-sulut, uu29, pn-kotamobagu, sulutnews |
| Kendahe-Tahuna (`pol:kendahe-tahuna`) | `kingdom` | 1893–1898 | – | `confirmed` | sejarah-sulut, taniputera |
| Kolongan (Sangihe) (`pol:kolongan-sangihe`) | `kingdom` | – | – | `confirmed` | taniputera, pareda, lapian |
| Limau (Sangihe) (`pol:limau-sangihe`) | `kingdom` | – | – | `limited` | taniputera |
| Sawang (Sangihe) (`pol:sawang-sangihe`) | `kingdom` | – | – | `limited` | taniputera |
| Bangga (Sulawesi Tengah) (`pol:bangga-sulawesi-tengah`) | `kingdom` | – | – | `limited` | taniputera, sulteng |
| Dolo (Sulawesi Tengah) (`pol:dolo-sulawesi-tengah`) | `kingdom` | – | – | `confirmed` | taniputera, nadjamuddin |
| Togean (`pol:togean`) | `kingdom` | 1762 | 1899 | `confirmed` | taniputera, velthoen |
| Bangkala (`pol:bangkala`) | `kingdom` | 1401–1500 | – | `confirmed` | caldwell-bougas, taniputera, andaya |
| Binamu (`pol:binamu`) | `kingdom` | 1401–1600 | – | `confirmed` | caldwell-bougas, taniputera |
| Bantaeng (`pol:bantaeng`) | `kingdom` | – | – | `confirmed` | taniputera, bougas, andaya |
| Laikang (`pol:laikang`) | `kingdom` | 1501–1600 | 1905 | `confirmed` | taniputera, sila, caldwell-bougas, andaya |
| Nepo (Barru) (`pol:nepo-barru`) | `kingdom` | – | 1906 | `confirmed` | taniputera, andaya, ibrahim-nepo |
| Sanrobone (`pol:sanrobone`) | `kingdom` | – | – | `confirmed` | taniputera, andaya, noorduyn |
| Tellu Limpoe (Sinjai) (`pol:tellu-limpoe-sinjai`) | `federation` | – | – | `confirmed` | taniputera, amri, andaya |
| Mekongga (`pol:mekongga`) | `kingdom` | 1451–1500 | – | `confirmed` | sejarah-sultra, taniputera, velthoen |
| Moronene (`pol:moronene`) | `kingdom` | – | – | `confirmed` | taniputera, sejarah-sultra |

`–` berarti belum bersumber dan tercatat di `gaps`. Sitasi lengkap ada di `data/registry/polities.json`.

## Keputusan lain
| Kandidat | Keputusan | Alasan |
|---|---|---|
| Bangkala (`wd:Q126453586`) | ditolak | bukan polity: halaman disambiguasi Wikipedia; kerajaannya ada di wd:Q109440983 |

`wd:Q121535896` (Binuang) dan `wd:Q136525733` (Tolinggula) dari putaran sebelumnya tetap menunggu sumber yang lebih baik.

## Benih baru
Disebut sumber yang dibaca, tetapi belum ada di registri. **Ditambahkan ke antrean atas persetujuan pemilik (D-21); belum ditriase.**

| Wilayah | Usulan | Sumber |
|---|---|---|
| Sulawesi Selatan | Siang, Bulo-Bulo, Lamatti, Tondong | Taniputera, hlm. 680 dan 730-731; Andaya, PDF 21, 37, dan 41 |
| Sulawesi Tenggara | Poleang, Rumbia, Kabaena | Taniputera, hlm. 807-809; Sejarah Kebangkitan Nasional Sulawesi Tenggara, hlm. 18 |

`group:toraja` dan `group:talaud` tetap terbuka.

## Cara membaca sumber
- **PDF yang diurai per halaman (D-17):** Taniputera (halaman cetak = halaman PDF - 15), Caldwell dan Bougas (PDF + 454), Andaya, Sila (PDF - 18), Velthoen, Noorduyn, Lapian, Pareda dan Panambunan, Nadjamuddin dkk. (PDF + 425), skripsi Ibrahim (PDF - 18), dokumen Pemerintah Provinsi Sulawesi Tengah, serta dua buku proyek Departemen Pendidikan dan Kebudayaan tentang Sulawesi Tenggara (PDF - 7) dan Sulawesi Utara. Kedua buku terakhir hasil pindaian dengan OCR yang banyak salah huruf.
- **Laman web:** Sejarah Kebangkitan Nasional Sulawesi Utara (penampil daring, satu halaman), Pengadilan Negeri Kotamobagu, dan Sulutnews.
- **Gagal diakses, hanya abstrak terbaca:** Bougas (hlm. 83-123; unduhan PDF di Persée ditolak) dan Amri (jumlah halaman tidak diketahui; unduhan di Neliti ditolak dan situs jurnalnya tidak ditemukan). Tahun tidak diambil dari keduanya, jadi `start` Bantaeng tetap kosong.
- **Gagal diakses, tidak terbaca sama sekali (jumlah halaman tidak diketahui):** artikel Rahman tentang Konfederasi Turatea (unduhan di Neliti ditolak) dan artikel tentang kerajaan Kaili di rsdjournal.org (yang terkirim bukan PDF). Akibatnya Bangkala, Binamu, Dolo, dan Bangga belum punya pembanding dari sana.
- **Halaman kosong dalam berkas yang terbaca:** Andaya 4 dari 377, Sila 16 dari 164, Velthoen 7 dari 358, buku Sulawesi Tenggara 1 dari 148, dan buku Sulawesi Utara 3 dari 142. Tidak ada klaim yang bergantung padanya.
- **Catatan kaki Taniputera diperiksa:** tahun raja Moronene berasal dari sebuah blog, jadi tidak dipakai. Silsilah tambahan Mekongga dan Sanrobone berasal dari wawancara atau kiriman pribadi dan juga tidak dipakai.
- Awal daftar raja tidak dipakai sebagai tahun berdiri. Tahun mulai hanya diisi bila sumber menyebut pembentukannya: Kaidipang Besar, Kendahe-Tahuna, Togean, Bangkala, Binamu, Laikang, dan Mekongga.
- Tabel ini sudah memuat perbaikan audit R2-07 (26 Des 2026).
