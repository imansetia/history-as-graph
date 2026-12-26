# Triase Jawa, putaran pertama (R2-12)

Tanggal: 2026-12-26. Lingkup: kerajaan utama Jawa, yaitu semua kandidat berwilayah Jawa ditambah tiga item tanpa wilayah tentang ibu kota Sunda dan Mataram. Majapahit sudah ada sejak percontohan. Sekitar 40 kandidat Jawa lain tanpa wilayah menunggu putaran kedua dan ketiga.

| Keputusan | Jumlah |
|---|---|
| Naik ke Tingkat 1 | 17 |
| Duplikat | 5 |
| Ditolak | 1 |
| Belum cukup sumber | 0 |

12 dari 17 entri punya rentang tanggal lengkap; 0 berstatus `limited`.

## Naik ke Tingkat 1
| Polity | Tipe | Mulai | Akhir | Status bukti | Sumber |
|---|---|---|---|---|---|
| Tarumanagara (`pol:tarumanagara`) | `kingdom` | 401–500 | 601–700 | `confirmed` | gunawan-sunda, widyonugrahanto, herlina-sunda |
| Kerajaan Sunda (`pol:sunda`) | `kingdom` | – | 1579 | `confirmed` | herlina-sunda, lubis-galuh, gunawan-sunda |
| Kerajaan Galuh (`pol:galuh`) | `kingdom` | – | – | `confirmed` | lubis-galuh, herlina-sunda |
| Mataram Kuno (`pol:mataram-kuno`) | `kingdom` | – | – | `confirmed` | bastiawan-janggala, griffiths-sangguran, kusen, pradipta |
| Kahuripan (kerajaan Airlangga) (`pol:kahuripan`) | `kingdom` | – | 1052–1053 | `confirmed` | bastiawan-janggala, pradipta |
| Janggala (`pol:janggala`) | `kingdom` | 1052–1053 | – | `confirmed` | bastiawan-janggala |
| Kadiri (`pol:kadiri`) | `kingdom` | 1052–1053 | 1222 | `confirmed` | bastiawan-janggala |
| Singhasari (`pol:singhasari`) | `kingdom` | 1222 | 1292 | `confirmed` | bastiawan-janggala, kubontubuh-carey, britannica |
| Kesultanan Demak (`pol:demak`) | `sultanate` | 1478–1518 | 1546–1589 | `confirmed` | putri-demak, facal, maulana-demak, fahmi-pajang, susilo-mataram, graaf-pigeaud |
| Kesultanan Pajang (`pol:pajang`) | `sultanate` | 1546–1568 | 1582–1588 | `confirmed` | camila-pajang, fahmi-pajang, facal, qomarun-solo, susilo-mataram, graaf-pigeaud |
| Mataram (Islam) (`pol:mataram-islam`) | `kingdom` | 1576–1588 | 1755 | `confirmed` | britannica-mataram, fahmi-pajang, qomarun-solo, carey-prophecy, ricklefs-islamisation, graaf-pigeaud |
| Kesultanan Banten (`pol:banten`) | `sultanate` | 1524–1552 | 1808–1813 | `confirmed` | nurtawab-banten, facal, wibowo-banten, carey-prophecy, graaf-pigeaud |
| Kesultanan Cirebon (`pol:cirebon`) | `sultanate` | 1479–1527 | 1677 | `confirmed` | dwicahyo-cirebon, tendi-1685, facal, erwantoro-cirebon, hernawan-cirebon, graaf-pigeaud |
| Kasunanan Surakarta (`pol:surakarta`) | `kingdom` | 1755 | 1946–1950 | `confirmed` | carey-prophecy, ricklefs-islamisation, huda-surakarta, qomarun-solo |
| Kesultanan Yogyakarta (`pol:yogyakarta`) | `sultanate` | 1755 | 1950 | `confirmed` | carey-prophecy, ricklefs-islamisation, thaib-diy |
| Mangkunegaran (`pol:mangkunegaran`) | `principality` | 1757 | 1946–1950 | `confirmed` | ricklefs-islamisation, carey-prophecy, huda-surakarta |
| Pakualaman (`pol:pakualaman`) | `principality` | 1812 | 1950 | `confirmed` | carey-prophecy, ricklefs-islamisation, thaib-diy |

`–` berarti belum bersumber dan tercatat di `gaps`. Sitasi lengkap ada di `data/registry/polities.json`.

Tabel ini sudah memuat perbaikan audit R2-12 (26 Des 2026), termasuk sumber baru De Graaf dan Pigeaud, Erwantoro, dan Hernawan.

## Keputusan lain
| Kandidat | Keputusan | Alasan |
|---|---|---|
| Medang (`seed:medang`) | duplikat dari `wd:Q402580` | kerajaan yang sama: Medang adalah nama tempat dalam rumusan prasasti Mataram Kuno (Griffiths dkk., hlm. 175-176) |
| kerajaan demak (`wd:Q20581158`) | duplikat dari `wd:Q49322` | nama dan tempat sama: Kesultanan Demak; Wikidata punya dua item |
| Kerajaan Sunda (`wd:Q65343031`) | duplikat dari `wd:Q1469742` | kerajaan yang sama: item ini hanya tertaut ke halaman Wikipedia bahasa Sunda "Kerajaan Sunda", yang memuat raja-raja yang sama (Tarusbawa, Sanjaya, sampai 1579) dan sudah ditandai untuk digabung dengan halaman "Karajaan Sunda" milik wd:Q1469742 |
| Pakuan Pajajaran (`wd:Q3177676`) | duplikat dari `wd:Q1469742` | Pakuan Pajajaran adalah ibu kota Kerajaan Sunda (Herlina, hlm. 167-170) |
| Kasunanan Kartasura (`wd:Q120239797`) | duplikat dari `wd:Q402145` | Kartasura adalah tempat keraton Mataram pada 1680-1745, sebelum Pakubuwana II pindah ke Surakarta (Carey, hlm. 105; Ricklefs, hlm. 6-7; Qomarun dan Prayitno, hlm. 82) |
| Kartosuro (`wd:Q11240305`) | ditolak | bukan polity: Keraton Kartasura adalah istana; kerajaannya Mataram (wd:Q402145) |

## Pilihan yang perlu diperiksa auditor
- **Pembagian kerajaan dihitung sebagai akhir.** Kerajaan Airlangga (1052-1053), Mataram (1755), dan Cirebon (1677) berakhir karena dibagi menjadi beberapa kerajaan. Pecahannya menjadi entri sendiri.
- **Surakarta mulai 1755**, bukan 1745, karena 1745 adalah perpindahan ibu kota Mataram.
- **Akhir 1950 untuk Yogyakarta dan Pakualaman** berarti penggabungan menjadi Daerah Istimewa Yogyakarta (UU 3/1950); keratonnya tetap ada.
- **Demak dan Pajang** memakai rentang karena artikel yang terbaca tidak sepakat.

## Benih baru
Disebut sumber yang dibaca, tetapi belum ada di registri. **Ditambahkan ke antrean atas persetujuan pemilik (D-27).**

| Usulan | Sumber |
|---|---|
| Kanoman (Cirebon) | Tendi, Marihandono, dan Abdurakhman, Al-Jami'ah 57(1), 2019, hlm. 124 |
| Jipang | Putri dan Hudaidah, hlm. 191 dan 193; Susilo dan Asmara, hlm. 115 |
| Saunggalah (Kuningan) | Herlina, hlm. 167-168 |

## Cara membaca sumber
- **PDF yang diurai per halaman (D-17):** semua sumber di tabel kecuali yang disebut di bawah. Selisih halaman cetak terhadap halaman PDF: Carey (-31), Ricklefs (-23), Gunawan (-37), Griffiths dkk. (+131), Pradipta (+169), Herlina (+166), Fahmi (-10), Putri dan Hudaidah (+184), Maulana dkk. (+260), Susilo dan Asmara (+113), Camila dan Hudaidah (+54), Qomarun dan Prayitno (+79), Huda (+401), Thaib (+237), Nurtawab (+114), Wibowo (+104), Dwicahyo (+26), Tendi (+70), Facal (+90), Kusen (+80), Pigeaud dan De Graaf (-10), Erwantoro (+169), dan Hernawan (+288).
- **Laman web:** artikel Bastiawan dkk. dibaca pada bagian yang disebut, dalam versi HTML penerbit, jadi penunjuknya nama bagian, bukan halaman; dan Britannica.
- **Salinan arsip web dari berkas resmi**, karena situs asalnya mati atau berpindah: Lubis dkk., Widyonugrahanto dkk., Kusen, dan Fahmi.
- **Gagal diakses, tidak terbaca:** dua artikel BKI/Brill tentang pembagian kerajaan Airlangga ("Belahan and the division of Airlangga's realm" dan "The sage who divided Java in 1052"), artikel tentang prasasti telapak kaki Purnawarman, dan artikel Kindai Etam tentang sima masa Airlangga.
- UU 3/1950 yang ada di peraturan.go.id adalah UU Grasi milik RIS dengan nomor yang sama. Isi UU 3/1950 tentang Yogyakarta dibaca melalui Thaib.
