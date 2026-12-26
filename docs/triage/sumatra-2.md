# Triase Sumatra, putaran kedua (R2-11)

Tanggal: 2026-12-26. Lingkup: kandidat tanpa wilayah yang terletak di Sumatra, lima benih Aceh (D-25), dan `seed:kampar` yang tertahan dari putaran pertama. Putaran pertama ada di `docs/triage/sumatra.md`.

| Keputusan | Jumlah |
|---|---|
| Naik ke Tingkat 1 | 25 |
| Duplikat | 2 |
| Ditolak | 4 |
| Belum cukup sumber | 6 |

4 dari 25 entri punya rentang tanggal lengkap; 14 berstatus `limited`.

## Naik ke Tingkat 1
| Polity | Tipe | Mulai | Akhir | Status bukti | Sumber |
|---|---|---|---|---|---|
| Lamuri (`pol:lamuri`) | `kingdom` | 801–900 | 1451–1500 | `confirmed` | hadi |
| Pidie (`pol:pidie`) | `kingdom` | – | 1521 | `confirmed` | hadi |
| Daya (Aceh) (`pol:daya-aceh`) | `kingdom` | – | 1520 | `confirmed` | hadi |
| Peureulak (`pol:peureulak`) | `sultanate` | – | 1292 | `limited` | rahman-perlak, hadi |
| Linge (`pol:linge`) | `kingdom` | – | – | `limited` | prasetiya, hadi |
| Trumon (`pol:trumon`) | `kingdom` | 1778 | – | `confirmed` | inayatillah |
| Kesultanan Bilah (`pol:bilah`) | `sultanate` | 1630–1650 | 1946–1948 | `confirmed` | rambe-bilah, ichsan |
| Kesultanan Kota Pinang (`pol:kota-pinang`) | `sultanate` | 1401–1500 | – | `confirmed` | sari-kotapinang, rambe-bilah |
| Kualuh (`pol:kualuh`) | `sultanate` | – | – | `limited` | ansari-panai, sari-kotapinang, sidiq |
| Lima Puluh (`pol:lima-puluh`) | `principality` | – | – | `limited` | ramadhan-limalaras |
| Pelalawan (`pol:pelalawan`) | `kingdom` | – | 1945 | `confirmed` | wardana, wahyuni |
| Gunung Sahilan (`pol:gunung-sahilan`) | `kingdom` | 1501–1550 | – | `confirmed` | amanan, mulianto |
| Tambusai (`pol:tambusai`) | `kingdom` | – | – | `limited` | toro |
| Jambu Lipo (`pol:jambu-lipo`) | `kingdom` | – | – | `limited` | puspita |
| Selebar (`pol:selebar`) | `kingdom` | – | – | `limited` | herlina-bengkulu |
| Sekala Brak (`pol:sekala-brak`) | `kingdom` | – | – | `limited` | chandra |
| Keratuan Darah Putih (`pol:darah-putih`) | `principality` | 1501–1600 | 1856 | `confirmed` | arfi, eminak-darahputih |
| Sibayak Lingga (`pol:sibayak-lingga`) | `principality` | – | 1946–1948 | `limited` | lumbangaol, ichsan |
| Sibayak Barusjahe (`pol:sibayak-barusjahe`) | `principality` | – | 1946–1948 | `limited` | lumbangaol, ichsan |
| Sibayak Sarinembah (`pol:sibayak-sarinembah`) | `principality` | – | 1946–1948 | `limited` | lumbangaol, ichsan |
| Sibayak Suka (`pol:sibayak-suka`) | `principality` | – | 1946–1948 | `limited` | lumbangaol, ichsan |
| Sibayak Kutabuluh (`pol:sibayak-kutabuluh`) | `principality` | – | 1946–1948 | `limited` | lumbangaol, ichsan |
| Urung Senembah (`pol:urung-senembah`) | `principality` | – | – | `confirmed` | maulana-senembah, aini-hamparan |
| Urung Sukapiring (`pol:sukapiring`) | `principality` | – | – | `limited` | aini-hamparan, maulana-senembah |
| Negara Sumatera Timur (`pol:negara-sumatera-timur`) | `other` | 1947 | 1950 | `confirmed` | ichsan, wiki-nst |

`–` berarti belum bersumber dan tercatat di `gaps`. Sitasi lengkap ada di `data/registry/polities.json`.

## Keputusan lain
| Kandidat | Keputusan | Alasan |
|---|---|---|
| Kota Pinang (`wd:Q15824305`) | duplikat dari `wd:Q11950939` | nama dan tempat sama: Kesultanan Kota Pinang; Wikidata punya dua item |
| Kampar (`seed:kampar`) | duplikat dari `wd:Q12491400` | kerajaan yang sama: Pekantua Kampar berganti nama menjadi Pelalawan sekitar 1725 (Wardana, hlm. 41) |
| Kepaksian Bejalan Diway (`wd:Q56228972`) | ditolak | bukan polity tersendiri: satu dari empat kepaksian yang bersama-sama memerintah Sekala Brak (Chandra dkk., hlm. 7) |
| Kepaksian Belunguh (`wd:Q56228973`) | ditolak | bukan polity tersendiri: satu dari empat kepaksian yang bersama-sama memerintah Sekala Brak (Chandra dkk., hlm. 7) |
| Kepaksian Nyekhupa (`wd:Q56228974`) | ditolak | bukan polity tersendiri: satu dari empat kepaksian yang bersama-sama memerintah Sekala Brak (Chandra dkk., hlm. 7) |
| Kerajaan Swarnabhumi (`wd:Q56229011`) | ditolak | bukan polity: Suwarnabhumi adalah nama untuk Sumatra, seperti dalam prasasti 1286 (Rajani, hlm. 238); kerajaannya adalah Melayu (wd:Q3112053) |
| Meulaboh (`wd:Q1026402`) | belum cukup sumber | Hadi (hlm. 10) mencatat Meulaboh di antara kerajaan yang disebut Tome Pires, tetapi menulis bahwa keterangannya tidak cukup |
| Tamiang (`wd:Q25688484`) | belum cukup sumber | Hadi (hlm. 10) menyebutnya bagian persekutuan Pasai, sedangkan artikel arsitektur (Jurnal Mesil 2024) menyebut empat kerajaan di Tamiang: Karang, Benua Raja, Bendahara, dan Seruway. Belum jelas apakah satu polity |
| Royaume de Keritang (`wd:Q20465038`) | belum cukup sumber | skripsi UNJA 2022 menghubungkannya dengan awal Kesultanan Indragiri, tetapi berkasnya gagal diunduh; mungkin duplikat dari wd:Q2040947 |
| Bentan (`wd:Q135184658`) | belum cukup sumber | kerajaan di Bintan dalam Sejarah Melayu; belum ada sumber akademik terbaca |
| Kerajaan Bungo Satangkai (`wd:Q12491031`) | belum cukup sumber | belum ada sumber akademik terbaca (OpenAlex dan Firecrawl) |
| Kerajaan Baringin (`wd:Q56228977`) | belum cukup sumber | belum ada sumber akademik terbaca; letaknya pun belum dipastikan |

Kelima benih Aceh kemudian cocok dengan item Wikidata, jadi benihnya ditandai duplikat dari item itu: Peureulak (`wd:Q7362320`), Trumon (`wd:Q11953238`), Linge (`wd:Q13408078`), Tamiang (`wd:Q25688484`), dan Daya (`wd:Q61118436`). Kelimanya tidak dihitung di tabel jumlah.

Pannai (`wd:Q11939974`) dan Zabag (`wd:Q8063424`) masih tertahan dari putaran pertama.

## Usulan benih baru
Disebut sumber yang dibaca, tetapi belum ada di registri. **Belum ditambahkan; menunggu pemilik (Q-26).**

| Wilayah | Usulan | Sumber |
|---|---|---|
| Aceh | Kuala Batee, Susoh | Inayatillah dkk., hlm. 311 dan 317 |
| Labuhanbatu dan Batu Bara | Panai (Labuhanbilik), Kampung Raja, Lima Laras | Ansari dan An-nadwi, hlm. 209; Lasmini dkk. (Briliant 9(1), 2024), hlm. 96-97; Ramadhan, hlm. 226 |
| Deli | Serbanyaman (Sunggal), Sepuluh Dua Kuta (Hamparan Perak) | Aini dkk., hlm. 75 |
| Rokan | Rambah, Kepenuhan, Rokan IV Koto, Kunto Darussalam | Toro dan Almadina, hlm. 1.809-1.810 |
| Bengkulu | Sungai Serut, Sungai Lemau, Manjuto (Mukomuko) | Herlina, hlm. 103 dan 105 |

Kerajaan Simalungun, antara lain Raya dan Silimakuta (Lumbangaol, hlm. 1), sudah tercakup kelompok `group:batak` dan perlu putaran tersendiri.

## Cara membaca sumber
- **PDF yang diurai per halaman (D-17):** semua artikel dan tesis di tabel. Halaman cetak dihitung dari halaman PDF: Hadi (-10), Rahman dkk. (+225), Prasetiya dkk. (+5900), Inayatillah dkk. (+310), Rambe dkk. (+24), Ansari dan An-nadwi (+208), Ramadhan (+222), Wardana (+39), Wahyuni dkk. (+70), Amanan (+52), Mulianto dan Fikri (+489), Toro dan Almadina (+1807), Puspita dan Salam (+148), Herlina (+102), Arfi (+86), Maulana dan Naldo (+341), dan Aini dkk. (+73). Sari, Chandra dkk., dan Lumbangaol memakai nomor yang sama.
- **Hanya abstrak:** Ichsan.
- **Laman web:** Wikipedia untuk tahun awal Negara Sumatera Timur.
- **Gagal diakses, tidak terbaca:** disertasi van Langenberg tentang Sumatera Timur (repositori University of Sydney), Pelzer, *Planters against Peasants* (Brill), artikel tentang situs Lamreh (IJAPS), artikel tentang benteng Trumon, artikel tentang Kualuh (ResearchGate), dan skripsi UNJA tentang Keritang.
- Sebagian besar kerajaan kecil ini hanya dibahas artikel jurnal kampus yang bersandar pada wawancara dan silsilah. Tradisi pendirian ditulis di `notes`, bukan di `start`.
