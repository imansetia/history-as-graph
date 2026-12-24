# Cakupan registri polity Nusantara

Dihasilkan oleh `python -m hag.registry.coverage`; jangan diedit tangan. Data mentah per 2026-12-23; keputusan terakhir 2026-12-24.

**Sel menghitung kemungkinan keberadaan. Satu polity bisa muncul di banyak abad, jadi sel tidak boleh dijumlahkan.**

- Entri terverifikasi: 8, termasuk 3 tanpa rentang tanggal lengkap.
- Kandidat belum diputuskan: 268, termasuk 176 tanpa rentang tanggal lengkap.

## Status kandidat
| Status | Jumlah |
| --- | --- |
| `unreviewed` | 268 |
| `promoted` | 8 |
| `duplicate` | 1 |
| `rejected` | 10 |
| `reference` | 5 |

## Tingkat kedalaman
| Tingkat | Jumlah |
| --- | --- |
| 0 (kandidat belum diputuskan) | 268 |
| 1 | 8 |

## Matriks wilayah × abad
Isi sel: terverifikasi / kandidat. `·` = belum ditemukan atau belum diaudit, bukan bukti tidak ada.

| Wilayah | <4 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | tanpa tanggal |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sumatra | · | · | · | · | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 2 | 1 / 3 | 0 / 5 | 0 / 6 | 0 / 6 | 1 / 7 | 1 / 8 | 1 / 9 | 1 / 7 | 0 / 8 |
| jawa | · | · | 0 / 1 | 0 / 1 | 0 / 3 | 0 / 3 | 0 / 3 | 0 / 3 | 0 / 6 | 0 / 4 | 1 / 4 | 1 / 2 | 1 / 4 | 1 / 6 | 0 / 3 | 0 / 5 | 0 / 4 | 0 / 3 | 0 / 4 |
| bali-nusa-tenggara | · | · | · | · | · | · | · | · | · | · | · | · | · | · | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 | 0 / 11 |
| kalimantan | · | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 1 | 1 / 2 | 1 / 2 | 1 / 4 | 1 / 5 | 1 / 8 | 1 / 8 | 1 / 6 | 0 / 11 |
| sulawesi | · | · | · | · | · | · | · | · | · | · | 0 / 1 | 0 / 2 | 0 / 4 | 0 / 4 | 0 / 5 | 0 / 5 | 0 / 5 | 0 / 4 | 1 / 10 |
| maluku-papua | · | · | · | · | · | · | · | · | · | · | 0 / 1 | 0 / 1 | 0 / 2 | 0 / 2 | 0 / 2 | 0 / 2 | 0 / 2 | 0 / 1 | 2 / 11 |
| perbatasan | · | · | · | · | · | · | · | · | · | 0 / 1 | 0 / 1 | 0 / 2 | 0 / 3 | 0 / 5 | 0 / 4 | 0 / 4 | 0 / 4 | 0 / 3 | 0 / 1 |
| belum ditentukan | 0 / 2 | 0 / 2 | 0 / 3 | 0 / 5 | 0 / 5 | 0 / 4 | 0 / 4 | 0 / 5 | 0 / 5 | 0 / 5 | 0 / 6 | 0 / 9 | 0 / 10 | 0 / 11 | 0 / 16 | 0 / 21 | 0 / 22 | 0 / 20 | 0 / 120 |

## Benih yang belum ditemukan di Wikidata atau Cliopatria
- Banda (`seed:banda`, maluku-papua)
- Kampar (`seed:kampar`, sumatra)
- Kei (`seed:kei`, maluku-papua)
- Medang (`seed:medang`, jawa)
- Misool (`seed:misool`, maluku-papua)
- Onin (`seed:onin-fakfak`, maluku-papua)
- Pane (`seed:pane`, sumatra)
- Raja Ampat (`seed:raja-ampat`, maluku-papua)
- Sangir (`seed:sangir`, sulawesi)
- Seram (`seed:seram`, maluku-papua)
- Talaud (`seed:talaud`, sulawesi)
- Waigeo (`seed:waigeo`, maluku-papua)
- Warmadewa (`seed:warmadewa`, bali-nusa-tenggara)

## Kelompok yang belum diaudit
- Batak (sumatra)
- Nias (sumatra)
- Mentawai (sumatra)
- Bangka (sumatra)
- Belitung (sumatra)
- Kepulauan Riau (sumatra)
- Jawa lokal lain (jawa)
- Bali kuno (bali-nusa-tenggara)
- Lombok (bali-nusa-tenggara)
- Sumbawa (bali-nusa-tenggara)
- Flores (bali-nusa-tenggara)
- Sumba (bali-nusa-tenggara)
- Timor (bali-nusa-tenggara)
- Kepulauan sekitar Nusa Tenggara (bali-nusa-tenggara)
- Kalimantan sungai/pedalaman lain (kalimantan)
- Toraja (sulawesi)
- Sulawesi tengah/tenggara (sulawesi)
- Papua pesisir lain (maluku-papua)
- Semenanjung Melayu lain (perbatasan)
- Timor bagian timur (perbatasan)
- Utara Kalimantan (perbatasan)
- Pasifik terkait (perbatasan)

## Benih dengan beberapa kandidat
- Banjar: banjar (`wd:Q638626`), Sultanate of Banjar (`wd:Q1660566`)
- Barus: Barus (`wd:Q19745982`), Kesultanan Barus (`wd:Q20427315`)
- Berau: Sultanate of Bulungan (`wd:Q3503548`), Kesultanan Berau (`wd:Q12491395`)
- Buton: Sultanate of Buton (`wd:Q12491396`), Sejarah Buton (Wolio) (`wd:Q12512880`)
- Demak: Sultanate of Demak (`wd:Q49322`), kerajaan demak (`wd:Q20581158`)
- Gelgel: sizzling (`wd:Q19807593`), Kerajaan Gelgel (`wd:Q56228986`), Kingdom of Gelgel (`wd:Q122118517`)
- Gowa: Sultanate of Gowa (`wd:Q1408641`), Kingdom of Gowa (`wd:Q20581170`)
- Jailolo: Kesultanan Jailolo (`wd:Q56229013`), Sultanate of Jailolo (`wd:Q98115359`)
- Jambi: Jambi Sultanate (`wd:Q1679856`), Melayu (`wd:Q3112053`)
- Kotawaringin: Kotawaringin (`wd:Q10997467`), Kotawaringin Malay (`wd:Q97211641`)
- Malaka: Malacca sultanate (`wd:Q46652`), Malaka Kingdom (`wd:Q118713901`)
- Mengwi: Kingdom of Mengwi (`wd:Q109435757`), Kingdom of Mengwi (`wd:Q122233934`)
- Pagaruyung: Pagaruyung Kingdom (`wd:Q3177715`), Minangkabau (`wd:Q6863163`)
- Pahang: Pahang Sultanate (`wd:Q30592233`), Pahang Kingdom (`wd:Q48724193`)
- Palembang: Palembang Sultanate (`wd:Q3503555`), Kingdom of Palembang (`wd:Q112963228`)
- Sambas: Sultanate of Sambas (`wd:Q3109927`), Kerajaan Sambas (`wd:Q12491052`)
- Sanggau: Kerajaan Sanggau (`wd:Q19752216`), Kesultanan Sanggau (`wd:Q96386468`)
- Sriwijaya: Srivijaya (`wd:Q234197`), Zabag kingdom (`wd:Q8063424`), Kerajaan Sriwijaya (`wd:Q97263896`)
- Sunda: Sunda Kingdom (`wd:Q1469742`), Kerajaan Sunda (`wd:Q65343031`)

## Kandidat yang diklaim beberapa benih
- Melayu: Jambi (`seed:jambi`), Melayu (`seed:melayu`)
- Sultanate of Bulungan: Berau (`seed:berau`), Bulungan (`seed:bulungan`)
- Haru: Aru (`seed:aru`), Aru (`seed:aru-haru`)

## Usulan duplikat
Hanya usulan berdasarkan nama atau QID yang sama; penggabungan diputuskan manusia.

- banjar: banjar (`wd:Q638626`), Sultanate of Banjar (`wd:Q1660566`)
- barus: Barus (`wd:Q19745982`), Kesultanan Barus (`wd:Q20427315`)
- berau: Sultanate of Bulungan (`wd:Q3503548`), Kesultanan Berau (`wd:Q12491395`)
- buton: Sultanate of Buton (`wd:Q12491396`), Sejarah Buton (Wolio) (`wd:Q12512880`)
- demak: Sultanate of Demak (`wd:Q49322`), kerajaan demak (`wd:Q20581158`)
- gelgel: sizzling (`wd:Q19807593`), Kerajaan Gelgel (`wd:Q56228986`), Kingdom of Gelgel (`wd:Q122118517`)
- gowa: Sultanate of Gowa (`wd:Q1408641`), Kingdom of Gowa (`wd:Q20581170`)
- jailolo: Kesultanan Jailolo (`wd:Q56229013`), Sultanate of Jailolo (`wd:Q98115359`)
- jambi: Jambi Sultanate (`wd:Q1679856`), Melayu (`wd:Q3112053`)
- kartasura: Kartosuro (`wd:Q11240305`), Kasunanan Kartasura (`wd:Q120239797`)
- kassa: Kerajaan Kassa (`wd:Q56228988`), Kassa (`wd:Q57981050`)
- kota pinang: Tasik (`wd:Q11950939`), Kota Pinang (`wd:Q15824305`)
- kotawaringin: Kotawaringin (`wd:Q10997467`), Kotawaringin Malay (`wd:Q97211641`)
- kutai: Kutai (`wd:Q1794655`), Kutai Sultanate (`wd:Q12491399`)
- makassar: Sultanate of Gowa (`wd:Q1408641`), Kesultanan Makasar (`wd:Q16770423`)
- malaka: Malacca sultanate (`wd:Q46652`), Malaka Kingdom (`wd:Q118713901`)
- malaya: Federation of Malaya (`wd:Q1479726`), Langkasuka (`wd:Q2320075`), Early history of Kedah (`wd:Q5326812`)
- manggarai: Kerajaan Manggarai (`wd:Q56228991`), Kingdom of Manggarai (`wd:Q141804637`)
- mataram: Mataram Sultanate (`wd:Q402145`), Mataram kingdom (`wd:Q402580`)
- mengwi: Kingdom of Mengwi (`wd:Q109435757`), Kingdom of Mengwi (`wd:Q122233934`)
- minangkabau: Pagaruyung Kingdom (`wd:Q3177715`), Minangkabau (`wd:Q6863163`)
- pahang: Pahang Sultanate (`wd:Q30592233`), Pahang Kingdom (`wd:Q48724193`)
- palembang: Palembang Sultanate (`wd:Q3503555`), Kingdom of Palembang (`wd:Q112963228`)
- sambas: Sultanate of Sambas (`wd:Q3109927`), Kerajaan Sambas (`wd:Q12491052`)
- sanggau: Kerajaan Sanggau (`wd:Q19752216`), Kesultanan Sanggau (`wd:Q96386468`)
- sriwijaya: Srivijaya (`wd:Q234197`), Zabag kingdom (`wd:Q8063424`), Kerajaan Sriwijaya (`wd:Q97263896`)
- sunda: Sunda Kingdom (`wd:Q1469742`), Kerajaan Sunda (`wd:Q65343031`)

## Item Cliopatria yang hanya bersinggungan
Tidak menjadi kandidat; diputuskan manusia bila perlu.

- (Batavian Republic) (Q188553)
- (British Empire) (Q8680)
- (Dutch Republic) (Q170072)
- Ayutthaya Kingdom (Q841364)
- British Colonial Empire (Q8680)
- Commonwealth of Australia (Q408)
- Empire of Japan (Q188712)
- Estado Novo (Q824489)
- First Spanish Republic (Q497777)
- German Empire (Q43287)
- Kingdom of Spain (Q1044536)
- Kingdom of Thailand (Q869)
- Papua New Guinea (Q691)
- Portuguese Republic (Q167360)
- Qajar Dynasty (Q189326)
- Rattanakosin Kingdom (Q1155700)
- Republic of the Philippines (Q928)
- Sukhothai Kingdom (Q863279)
- Territory of Papua and New Guinea (Q2301972)
- Thonburi Kingdom (Q1115291)
- United States of America (Q30)
