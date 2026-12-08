# Zbiorcza lista części: silnik V8 + skrzynia biegów + układ wydechowy (Etap 3)

Kanoniczny zbiorczy BOM dla scalonego zespołu (`silnik v1.13` + `skrzynia v0.2` + `wydech v1.4`), stół `350 × 320 × 325 mm`, gabaryt złożenia `~871 × 305 × 240 mm` (`X: -545.05 .. +326.0 mm`).

- **Podsumowanie części drukowanych (`PLA / PETG / PA12 / TPU-95A`):** **98 pozycji, 214 szt.**
  - Silnik core (`v1.0`–`v1.5` + `v1.13`): **49 pozycji = 139 szt.**
  - Osprzęt (`v1.7`–`v1.11`): **18 pozycji = 34 szt.**
  - Skrzynia biegów (`v0.2`): **25 pozycji = 27 szt.**
  - Układ wydechowy (`v1.4`): **6 pozycji = 14 szt.**
  - **Mapa materiałów (Etap 3):**
    - `PLA`: **34 pozycje, 54 szt.** (obudowy, bloki, podstawa, podest, pokrywy, miska, dzwon, chłodnica, wydech, detale wizualne)
    - `PETG`: **40 pozycji, 114 szt.** (elementy zginane, wciskowe, pod stałym naciskiem sprężyn / pełzanie, mocowania: korbka, widełki, wał napędowy, dźwignie, tłoki, korbowody, ściany skrzyni)
    - `PA12`: **18 pozycji, 35 szt.** (koła zębate, krzywki, piasty i tuleje ślizgowo-cierne pod obciążeniem)
    - `TPU-95A`: **6 pozycji, 11 szt.** (pasek klinowy, przewody zapłonowe, węże odpowietrzenia)
- **Części kupne / stalowe (`STAL_KOLKI`):** **19 pozycji, 142 szt.** (zestaw bazowy + wkręty retencyjne M3×5 do korbki i koła pompy oraz M3×10 do podpory wału; bez 8 opcjonalnych wkrętów M3 do łap).

| Część | Szt. | Wersja | Moduł | Materiał | Wymiary mm | Uwagi |
|---|---|---|---|---|---|---|
| alternator | 1 | v1.3 | silnik_osprzet | PLA | 58.0×58.0×55.5 | 2 h 29 min, 45.0 g/szt. |
| blok_V | 3 | v1.0 | silnik_korpus | PLA | 52.5×165.5×82.7 | 7 h 33 min, 91.3 g/szt., nawisy >45° |
| blok_V_czolo | 1 | v1.5 | silnik_korpus | PLA | 52.5×165.5×82.7 | 7 h 37 min, 91.6 g/szt., 2 otwory pod kołki płyty pompy |
| chlodnica | 1 | v1.4 | silnik_chlodzenie_pompa | PLA | 24.0×110.0×120.0 | 7 h 23 min, 111.2 g/szt., w v1.13 przesunięta o +71 mm |
| dzwignia | 16 | v1.0 | silnik_korpus | PETG | 48.0×6.0×6.0 | 0 h 8 min, 1.4 g/szt., D8: ROCK_L=24.0 mm; Etap 3: PETG (odporność na pełzanie pod sprężyną) |
| dzwon | 1 | v1.2 | silnik_sprzeglo_dzwon | PLA | 106.0×78.0×59.0 | 4 h 17 min, 62.7 g/szt. |
| filtr_powietrza | 1 | v1.3 | silnik_osprzet | PLA | 100.0×100.0×30.0 | 4 h 1 min, 66.5 g/szt. |
| gaznik | 1 | v1.3 | silnik_osprzet | PLA | 70.0×70.0×30.0 | 1 h 44 min, 25.1 g/szt. |
| glowica | 8 | v1.0 | silnik_korpus | PETG | 46.0×67.0×30.0 | 1 h 33 min, 14.2 g/szt.; Etap 3: PETG (wcisk kołków + nacisk sprężyn) |
| kolektor_ssacy | 1 | v1.3 | silnik_osprzet | PLA | 198.5×68.2×18.0 | 4 h 7 min, 64.3 g/szt. |
| kolektor_wydechowy | 2 | v1.3 | silnik_osprzet | PLA | 200.0×18.7×16.0 | 1 h 35 min, 23.6 g/szt. |
| kolnierz | 16 | v1.0 | silnik_korpus | PETG | 9.0×9.0×3.0 | 0 h 2 min, 0.2 g/szt., kołnierz zaworu; Etap 3: PETG (pełzanie pod sprężyną) |
| kolo_alternatora | 1 | v1.3 | silnik_osprzet | PETG | 38.0×38.0×9.0 | 0 h 22 min, 5.0 g/szt.; Etap 3: PETG (naciąg paska) |
| kolo_pompy | 1 | v1.5 | silnik_chlodzenie_pompa | PETG | 37.0×37.0×9.0 | 0 h 25 min, 4.9 g/szt.; Etap 3: PETG + otwór promieniowy Ø3.0 pod wkręt dociskowy M3 |
| kolo_rozrzadu | 1 | v1.0 | silnik_korpus | PA12 | 69.0×69.0×7.5 | 1 h 7 min, 13.6 g/szt., z=44; Etap 3: PA12 (koło zębate) |
| kolo_zamachowe | 1 | v1.2 | silnik_sprzeglo_dzwon | PA12 | 70.0×70.0×18.0 | 1 h 42 min, 20.4 g/szt., z=22 + 4 otwory Ø4; Etap 3: PA12 (koło zębate + tarcie) |
| korbka | 1 | v1.13 | silnik_korbka | PETG | 39.0×131.5×15.0 | Etap 3: druk poziomy XY w PETG, żebro usztywniające, kanały kropelkowe (0 mm² nawisów), otwór M3 na piaście + kołek Ø4×120 |
| korbowod | 8 | v1.0 | silnik_korpus | PETG | 13.0×68.5×6.0 | 0 h 14 min, 2.6 g/szt.; Etap 3: PETG (obciążenia zmienne, brak kruchości) |
| krzywka | 16 | v1.0 | silnik_korpus | PA12 | 20.0×16.0×5.0 | 0 h 6 min, 0.9 g/szt., D8: CAM_HALF=50°; Etap 3: PA12 (niskie tarcie + odporność na pełzanie) |
| lacznik | 3 | v1.0 | silnik_korpus | PETG | 14.0×14.0×15.0 | 0 h 20 min, 1.9 g/szt., łącznik wału korbowego; Etap 3: PETG (skręcany) |
| miska_olejowa | 1 | v1.2 | silnik_obudowy | PLA | 263.8×87.0×24.0 | 7 h 21 min, 89.5 g/szt. |
| obudowa_termostatu | 1 | v1.4 | silnik_chlodzenie_pompa | PLA | 30.0×30.0×20.8 | 0 h 26 min, 6.3 g/szt. |
| oslona_wentylatora | 1 | v1.5 | silnik_chlodzenie_pompa | PLA | 100.0×100.0×14.0 | 1 h 15 min, 17.9 g/szt., w v1.13 przesunięta o +71 mm |
| pasek | 1 | v1.5 | silnik_chlodzenie_pompa | TPU-95A | 99.0×40.0×6.0 | 0 h 16 min, 4.3 g/szt.; Etap 3: TPU-95A (elastyczny pasek napędowy) |
| plyta_dzwonu | 1 | v1.5 | silnik_sprzeglo_dzwon | PLA | 93.55×90.0×8.0 | D5 zamknięte: kanoniczny STL v1.5 (X_GB_END=-237.55, zastępuje archiwalny STL v1.2 89.25 mm) |
| plyta_pompy | 1 | v1.5 | silnik_chlodzenie_pompa | PETG | 26.0×44.0×9.0 | 0 h 31 min, 5.4 g/szt.; Etap 3: PETG (wcisk kołków) |
| plyta_stojaka | 1 | v1.13 | silnik_chlodzenie_pompa | PETG | 171.0×140.0×8.0 | 5 h 42 min, 77.5 g/szt., X=155..326 mm; Etap 3: PETG (podstawa nośna stojaka) |
| podest_silnika | 1 | v1.2 | silnik_obudowy | PLA | 263.8×87.0×21.6 | 9 h 19 min, 120.3 g/szt. |
| podstawa | 1 | v1.0 | silnik_korpus | PLA | 256.8×80.0×46.0 | 10 h 47 min, 123.6 g/szt. |
| podstawka_alternatora | 1 | v1.5 | silnik_chlodzenie_pompa | PLA | 40.0×30.0×82.8 | 2 h 4 min, 35.3 g/szt. |
| pokrywa_rozrzadu | 1 | v1.1 | silnik_obudowy | PLA | 81.0×130.3×8.4 | 0 h 36 min, 9.2 g/szt. |
| pokrywa_zaworow | 2 | v1.1 | silnik_obudowy | PLA | 233.0×62.5×29.5 | 5 h 40 min, 77.3 g/szt. |
| pompa_wody | 1 | v1.5 | silnik_chlodzenie_pompa | PETG | 38.0×38.0×10.5 | 0 h 29 min, 5.8 g/szt., otwór przelotowy Ø9.2; Etap 3: PETG |
| slupek_widelek | 2 | v1.2 | silnik_sprzeglo_dzwon | PETG | 56.0×7.0×7.0 | 0 h 13 min, 2.3 g/szt.; Etap 3: PETG (wcisk kołków + oparcie sworznia) |
| suwak_sprzegla | 1 | v1.2 | silnik_sprzeglo_dzwon | PETG | 57.9×58.0×68.6 | 1 h 41 min, 18.0 g/szt., Etap 2: nawis 0–1° 2055→0 mm²; Etap 3: PETG |
| tarcza_silnika | 1 | v1.2 | silnik_sprzeglo_dzwon | PETG | 60.0×60.0×14.6 | 1 h 14 min, 14.5 g/szt.; Etap 3: PETG (wcisk 4 kołków Ø4 + moment) |
| tlok | 8 | v1.0 | silnik_korpus | PETG | 29.7×29.7×24.0 | 0 h 49 min, 8.4 g/szt.; Etap 3: PETG (wcisk sworznia Ø4) |
| tuleja_wejsciowa | 1 | v1.5 | silnik_sprzeglo_dzwon | PETG | 20.0×20.0×47.0 | 0 h 55 min, 8.6 g/szt., z kieszenią Ø9×4 mm; Etap 3: PETG (wcisk na pręt Ø8) |
| wal_lewa_lacz | 1 | v1.0 | silnik_korpus | PETG | 43.0×40.0×23.0 | 0 h 36 min, 5.7 g/szt.; Etap 3: PETG (wcisk czopów + moment) |
| wal_lewa_lacz_d30 | 2 | v1.0 | silnik_korpus | PETG | 43.0×40.0×23.0 | 0 h 36 min, 5.7 g/szt.; Etap 3: PETG |
| wal_lewa_zamach | 1 | v1.0 | silnik_korpus | PETG | 43.0×40.0×39.0 | 0 h 47 min, 6.8 g/szt.; Etap 3: PETG |
| wal_prawa_korbka | 1 | v1.0 | silnik_korpus | PETG | 43.0×40.0×26.0 | 0 h 38 min, 5.9 g/szt.; Etap 3: PETG (czop sześciokątny korbki) |
| wal_prawa_lacz | 1 | v1.0 | silnik_korpus | PETG | 43.0×40.0×23.0 | 0 h 36 min, 5.7 g/szt.; Etap 3: PETG |
| wal_prawa_lacz_d30 | 2 | v1.0 | silnik_korpus | PETG | 43.0×40.0×23.0 | 0 h 36 min, 5.7 g/szt.; Etap 3: PETG |
| waz_dolny | 1 | v1.13 | silnik_chlodzenie_pompa | PLA | 174.0×41.5×119.8 | 1 h 52 min, 24.6 g/szt., D10: nawis 252 mm² |
| waz_gorny | 1 | v1.13 | silnik_chlodzenie_pompa | PLA | 197.2×57.0×16.0 | 1 h 53 min, 27.7 g/szt. |
| wentylator | 1 | v1.4 | silnik_chlodzenie_pompa | PLA | 88.0×83.4×6.0 | 0 h 38 min, 6.8 g/szt., w v1.13 przesunięty o +71 mm |
| widelki_sprzegla | 1 | v1.2 | silnik_sprzeglo_dzwon | PETG | 108.0×18.6×6.0 | Etap 3: pogrubione 3.4→6.0 mm w PETG (otwór przelotowy Ø4.3, 3.6× mniejsze ugięcie, FEA zaliczony) |
| zawor | 16 | v1.0 | silnik_korpus | PETG | 10.0×10.0×1.5 | 0 h 1 min, 0.1 g/szt., talerzyk zaworu; Etap 3: PETG (wcisk na trzonek) |
| aparat_zaplonowy | 1 | v1.7 | silnik_zaplon | PLA | 40.0×40.0×46.5 | 1 h 22 min, 16.7 g/szt., zastępuje aparat_zaplonowy v1.3 |
| swieca | 8 | v1.7 | silnik_zaplon | PLA | 7.6×7.6×24.0 | 0 h 13 min, 1.1 g/szt., klejona do głowicy |
| przewod_1 | 2 | v1.7 | silnik_zaplon | TPU-95A | 156.0×121.0×25.7 | 0 h 19 min, 2.7 g/szt.; Etap 2: płaska stopa 0.45 mm; Etap 3: TPU-95A; D6: STL L, P odbicie Y |
| przewod_2 | 2 | v1.7 | silnik_zaplon | TPU-95A | 103.0×121.0×25.7 | 0 h 16 min, 2.3 g/szt.; Etap 2: płaska stopa 0.45 mm; Etap 3: TPU-95A; D6: STL L, P odbicie Y |
| przewod_3 | 2 | v1.7 | silnik_zaplon | TPU-95A | 53.0×121.0×25.7 | 0 h 14 min, 1.8 g/szt.; Etap 2: płaska stopa 0.45 mm; Etap 3: TPU-95A; D6: STL L, P odbicie Y |
| przewod_4 | 2 | v1.7 | silnik_zaplon | TPU-95A | 6.0×121.0×25.7 | 0 h 13 min, 1.4 g/szt.; Etap 2: płaska stopa 0.45 mm; Etap 3: TPU-95A; D6: STL L, P odbicie Y |
| filtr_oleju | 1 | v1.8 | silnik_paliwo_olej | PLA | 27.6×27.6×35.0 | 0 h 29 min, 7.2 g/szt., klejony do miski |
| pompa_paliwa | 1 | v1.8 | silnik_paliwo_olej | PLA | 23.0×25.5×24.5 | 0 h 17 min, 3.8 g/szt., klejona do miski |
| odpowietrzenie | 2 | v1.8 | silnik_paliwo_olej | PLA | 16.0×16.0×15.5 | 0 h 11 min, 1.5 g/szt., klejone do pokrywy zaworów |
| waz_odpowietrzenia | 2 | v1.8 | silnik_paliwo_olej | TPU-95A | 5.0×56.4×5.0 | 0 h 4 min, 0.9 g/szt.; Etap 3: TPU-95A (elastyczny wężyk) |
| rozrusznik | 1 | v1.9 | silnik_rozrusznik | PLA | 40.5×28.0×51.0 | 0 h 57 min, 14.2 g/szt., klejony do uchwytu |
| uchwyt_rozrusznika | 1 | v1.9 | silnik_rozrusznik | PLA | 24.0×13.5×30.0 | 0 h 20 min, 4.2 g/szt., klejony do dzwonu |
| kolnierz_walu | 1 | v1.10 | silnik_wal_napedowy | PETG | 44.0×44.0×14.5 | Etap 2: nawis 1318→0 mm²; Etap 3: PETG + ujednolicone otwory Ø6.0 (D7 zamknięte) |
| kolek_walu | 2 | v1.10 | silnik_wal_napedowy | PETG | 6.0×6.0×7.6 | Etap 3: PETG, ujednolicony do Ø6.0 (D7 zamknięte, zamienny z ISO 8734 Ø6×8) |
| rura_walu | 1 | v1.10 | silnik_wal_napedowy | PETG | 14.0×14.0×150.0 | Etap 3: PETG, pogrubiona ścianka 2.0→3.0 mm (14/8 mm, opcjonalny pręt Ø8), koniec X=-545.05 mm |
| podpora_walu | 1 | v1.10 | silnik_wal_napedowy | PETG | 81.0×40.0×10.0 | Etap 3: PETG, otwór Ø15.2 + 2 otwory montażowe Ø3.2 w stopie pod M3 |
| lapa_L | 2 | v1.11 | silnik_lapy | PETG | 45.0×30.0×24.0 | Etap 3: PETG; posiada 2 otwory przelotowe Ø3.4 pod opcjonalne wkręty M3 |
| lapa_P | 2 | v1.11 | silnik_lapy | PETG | 45.0×30.0×24.0 | Etap 3: PETG; posiada 2 otwory przelotowe Ø3.4 pod opcjonalne wkręty M3 |
| laczka_podstaw | 1 | skrzynia v0.2 | skrzynia_biegow | PETG | 10.0×80.0×3.0 | 0 h 10 min, 2.1 g/szt., spina podstawę skrzyni i płytę dzwonu; Etap 3: PETG |
| sk_kolo_1_posr | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 28.3×28.4×8.0 | 0 h 21 min, 3.0 g/szt. (STL skrzynia: kolo_1_posr.stl); Etap 3: PA12 |
| sk_kolo_1_wal | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 49.4×49.5×13.0 | 0 h 51 min, 8.7 g/szt. (STL skrzynia: kolo_1_wal.stl); Etap 3: PA12 |
| sk_kolo_2_posr | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 36.0×35.8×8.0 | 0 h 24 min, 4.5 g/szt. (STL skrzynia: kolo_2_posr.stl); Etap 3: PA12 |
| sk_kolo_2_wal | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 42.0×41.8×13.0 | 0 h 43 min, 6.8 g/szt. (STL skrzynia: kolo_2_wal.stl); Etap 3: PA12 |
| sk_kolo_3_posr | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 42.0×41.8×8.0 | 0 h 31 min, 5.8 g/szt. (STL skrzynia: kolo_3_posr.stl); Etap 3: PA12 |
| sk_kolo_3_wal | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 36.0×35.8×13.0 | 0 h 36 min, 5.4 g/szt. (STL skrzynia: kolo_3_wal.stl); Etap 3: PA12 |
| sk_kolo_R_posr | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 28.3×28.4×8.0 | 0 h 21 min, 3.0 g/szt. (STL skrzynia: kolo_R_posr.stl); Etap 3: PA12 |
| sk_kolo_posr_0 | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 45.0×45.0×8.0 | 0 h 34 min, 6.7 g/szt. (STL skrzynia: kolo_posr_0.stl); Etap 3: PA12 |
| sk_kolo_posrednie | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 25.3×25.4×16.6 | 0 h 29 min, 3.7 g/szt. (STL skrzynia: kolo_posrednie.stl); Etap 3: PA12 |
| sk_kolo_wejsciowe | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 33.0×33.0×13.0 | 0 h 28 min, 4.4 g/szt. (STL skrzynia: kolo_wejsciowe.stl); Etap 3: PA12 |
| sk_piasta_A | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 15.0×13.0×28.0 | 0 h 38 min, 3.5 g/szt. (STL skrzynia: piasta_A.stl); Etap 3: PA12 |
| sk_piasta_B | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 15.0×13.0×29.0 | 0 h 39 min, 3.6 g/szt. (STL skrzynia: piasta_B.stl); Etap 3: PA12 |
| sk_pierscien | 3 | skrzynia v0.2 | skrzynia_biegow | PA12 | 16.0×16.0×3.0 | 0 h 5 min, 0.6 g/szt. (STL: pierscien.stl; 3 szt.); Etap 3: PA12 |
| sk_plyta_zmiany | 1 | skrzynia v0.2 | skrzynia_biegow | PETG | 159.0×151.0×48.0 | 5 h 29 min, 64.9 g/szt. (STL skrzynia: plyta_zmiany.stl); Etap 3: PETG |
| sk_podstawa | 1 | skrzynia v0.2 | skrzynia_biegow | PETG | 155.0×100.0×8.0 | 4 h 13 min, 52.5 g/szt. (STL skrzynia: podstawa.stl); Etap 3: PETG |
| sk_przegroda | 1 | skrzynia v0.2 | skrzynia_biegow | PETG | 94.0×88.0×8.0 | 2 h 24 min, 29.4 g/szt. (STL skrzynia: przegroda.stl); Etap 3: PETG |
| sk_sciana_przod | 1 | skrzynia v0.2 | skrzynia_biegow | PETG | 94.0×88.0×8.0 | 2 h 18 min, 29.2 g/szt. (STL skrzynia: sciana_przod.stl); Etap 3: PETG |
| sk_sciana_tyl | 1 | skrzynia v0.2 | skrzynia_biegow | PETG | 94.0×88.0×8.0 | 2 h 24 min, 29.5 g/szt. (STL skrzynia: sciana_tyl.stl); Etap 3: PETG |
| sk_tarcza_wyjsciowa | 1 | skrzynia v0.2 | skrzynia_biegow | PETG | 44.0×44.0×4.7 | 0 h 26 min, 4.5 g/szt. (STL skrzynia: tarcza_wyjsciowa.stl); Etap 3: PETG |
| sk_tuleja_A | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 27.0×27.0×25.6 | 0 h 38 min, 5.5 g/szt. (STL skrzynia: tuleja_A.stl); Etap 3: PA12 |
| sk_tuleja_B | 1 | skrzynia v0.2 | skrzynia_biegow | PA12 | 39.0×39.0×26.6 | 0 h 50 min, 8.5 g/szt. (STL skrzynia: tuleja_B.stl); Etap 3: PA12 |
| sk_widelki_A | 1 | skrzynia v0.2 | skrzynia_biegow | PETG | 31.0×32.6×12.0 | 0 h 20 min, 3.2 g/szt. (STL skrzynia: widelki_A.stl); Etap 3: PETG |
| sk_widelki_B | 1 | skrzynia v0.2 | skrzynia_biegow | PETG | 31.0×35.6×12.0 | 0 h 20 min, 3.2 g/szt. (STL skrzynia: widelki_B.stl); Etap 3: PETG |
| sk_widelki_I | 1 | skrzynia v0.2 | skrzynia_biegow | PETG | 62.5×27.8×17.8 | 0 h 21 min, 3.2 g/szt. (STL skrzynia: widelki_I.stl); Etap 3: PETG |
| kolektor_zbiorczy_L | 1 | wydech v1.4 | uklad_wydechowy | PLA | 200.0×93.6×43.5 | 5 h 6 min, 59.0 g/szt., z opaskami na cylindry bloku |
| kolektor_zbiorczy_P | 1 | wydech v1.4 | uklad_wydechowy | PLA | 200.0×93.6×43.5 | 5 h 5 min, 58.9 g/szt., z opaskami na cylindry bloku |
| podpora_rury | 4 | wydech v1.4 | uklad_wydechowy | PLA | 85.6×46.0×14.0 | 1 h 10 min, 12.2 g/szt., Etap 2: druk na boku (nawis 308→0 mm²) |
| podpora_stozek | 4 | wydech v1.4 | uklad_wydechowy | PLA | 85.6×70.0×10.0 | 1 h 23 min, 15.9 g/szt., Etap 2: druk na boku (nawis 580→0 mm²) |
| podpora_tlumika | 2 | wydech v1.4 | uklad_wydechowy | PLA | 85.6×70.0×14.0 | 1 h 37 min, 16.8 g/szt., Etap 2: druk na boku (nawis 812→0 mm²) |
| tlumik | 2 | wydech v1.4 | uklad_wydechowy | PLA | 60.0×60.0×124.0 | 4 h 14 min, 73.3 g/szt. |
| kolek_4x16 | 42 | v1.5+skrzynia v0.2 | silnik_korpus | STAL_KOLKI | 4.0×4.0×16.0 | część kupna ISO 8734: 16 podstawa + 16 głowice + 4 tarcza + 2 słupki + 2 pompa + 2 skrzynia |
| kolek_4x26 | 4 | v1.0 | silnik_korpus | STAL_KOLKI | 4.0×4.0×26.0 | część kupna ISO 8734: czopy korbowe (4 moduły) |
| kolek_4x24 | 24 | v1.0 | silnik_korpus | STAL_KOLKI | 4.0×4.0×24.0 | część kupna ISO 8734: 8 sworzni tłokowych + 16 trzonków zaworów |
| pret_4x73_3 | 16 | v1.0 | silnik_korpus | STAL_KOLKI | 4.0×4.0×73.3 | część kupna cięta: popychacze (kod: PUSH_L=73.286 mm) |
| pret_4x34 | 8 | v1.0 | silnik_korpus | STAL_KOLKI | 4.0×4.0×34.0 | część kupna cięta: osie dźwigni |
| sprezynka_7x11 | 16 | v1.0 | silnik_korpus | STAL_KOLKI | 7.0×7.0×11.0 | część kupna: sprężynka ściskana Ø7×11, drut 0.6 mm |
| sworzen_4x36 | 1 | v1.2 | silnik_sprzeglo_dzwon | STAL_KOLKI | 4.0×4.0×36.0 | część kupna ISO 8734: oś widełek sprzęgła |
| kolek_4x12 | 16 | v1.4+skrzynia v0.2 | skrzynia_biegow | STAL_KOLKI | 4.0×4.0×12.0 | część kupna ISO 8734: 1 wentylator v1.4 + 15 skrzynia (12 ściany–podstawa + 3 widełki) |
| pret_8x270 | 1 | v1.5 | silnik_korpus | STAL_KOLKI | 8.0×8.0×270.0 | część kupna cięta: wałek rozrządu (zastępuje Ø8×238 z v1.0) |
| kolek_4x120 | 1 | v1.13 | silnik_korbka | STAL_KOLKI | 4.0×4.0×120.0 | część kupna ISO 8734: wzmocnienie trzpienia korbki v1.13 (zastępuje Ø4×70) |
| pret_8x31 | 1 | skrzynia v0.2 | skrzynia_biegow | STAL_KOLKI | 8.0×8.0×31.0 | część kupna cięta: wał wejściowy skrzyni |
| pret_8x125 | 1 | skrzynia v0.2 | skrzynia_biegow | STAL_KOLKI | 8.0×8.0×125.0 | część kupna cięta: wał główny skrzyni |
| pret_8x151 | 1 | skrzynia v0.2 | skrzynia_biegow | STAL_KOLKI | 8.0×8.0×151.0 | część kupna cięta: wałek pośredni skrzyni |
| pret_8x70 | 1 | skrzynia v0.2 | skrzynia_biegow | STAL_KOLKI | 8.0×8.0×70.0 | część kupna cięta: wałeczek koła pośredniego wstecznego |
| pret_4x135 | 2 | skrzynia v0.2 | skrzynia_biegow | STAL_KOLKI | 4.0×4.0×135.0 | część kupna cięta: szyny widełek A i B |
| pret_4x71 | 1 | skrzynia v0.2 | skrzynia_biegow | STAL_KOLKI | 4.0×4.0×71.0 | część kupna cięta: szyna widełek koła pośredniego I |
| kolek_4x28 | 2 | wydech v1.4 | uklad_wydechowy | STAL_KOLKI | 4.0×4.0×28.0 | część kupna ISO 8734: kołki poprzeczne czopów tłumików |
| wkret_dociskowy_M3x5 | 2 | v1.13+v1.5 | silnik_korbka | STAL_KOLKI | 3.0×3.0×5.0 | Etap 3: DIN 916 M3×5 — retencja osiowa korbki na czopie wału (1 szt.) i koła pompy na pręcie Ø8 (1 szt.) |
| wkret_M3x10 | 2 | v1.10 | silnik_wal_napedowy | STAL_KOLKI | 3.0×3.0×10.0 | Etap 3: mocowanie stopy podpora_walu do podstawy/stołu (2 otwory Ø3.2) |

## Części wycofane
- `korbka` (v1.0 `39.5 mm`, v1.6 `54.5 mm`, v1.12 `79.5 mm`) oraz kupny `kolek_4x70` — zastąpione przez `korbka` (`v1.13`, `39.0×131.5×15.0 mm` PETG poziomo) i `kolek_4x120`.
- `plyta_stojaka` (`v1.4`, `100 mm`), `waz_dolny` (`v1.5`), `waz_gorny` (`v1.4`) — zastąpione wersjami `v1.13` (+71 mm odsunięcia stojaka).
- `aparat_zaplonowy` (`v1.3`) — zastąpiony przez `aparat_zaplonowy` (`v1.7`, z gniazdami przewodów).
- `wspornik_pompy` (`v1.4`), `kolo_pompy` (`v1.3`), `pompa_wody` (`v1.3`), `oslona_wentylatora` (`v1.4`), `podstawka_alternatora` (`v1.4`), `pasek` (`v1.3`) — zastąpione w `v1.5`.
- `tuleja_wejsciowa` (`v1.2`, `43 mm`), `plyta_dzwonu` (`v1.2`, `89.25 mm`), `kolo_zamachowe` (`v1.0`), `miska_olejowa` (`v1.1`), `pręt Ø8×238` (`v1.0`).
- Ze skrzyni biegów w zespole: `korbka` (skrzyni), `raczka` (skrzyni), `kolek_4x40` (korbki skrzyni) oraz `tuleja_sprzegla` (zastąpiona przez `tuleja_wejsciowa` `v1.5` `47 mm`).

## Próbki jednorazowe
- `archiwum/projekty/silnik/wyjscie/stl/test_tlok_w_cylindrze.stl` — kalibracja `CLR_P` (`0.2 / 0.3 / 0.4 mm`).
- `archiwum/projekty/silnik/wyjscie/stl/test_sworznie_4mm.stl` i `archiwum/projekty/silnik/wyjscie/stl/test_sworznie_poziome_4mm.stl` — kalibracja `PRESS` / `CLR_PIN` (`-0.1 / 0.0 / +0.2 / +0.3 / +0.4 mm`).
- `archiwum/projekty/silnik/wyjscie/stl/test_czop_i_szesciokat.stl` — kalibracja `CLR_J` (`+0.2 / 0.3 / 0.4 mm`) i `CLR_HEX` (`+0.1 / 0.2 / 0.3 mm`).
- `archiwum/projekty/silnik-v02/wyjscie/stl/test_walek_8mm.stl` — kalibracja wałka `Ø8 mm` (`PRESS` / `CLR_J`).
- `archiwum/projekty/silnik-v03/wyjscie/stl/test_zebatki_plyta.stl`, `archiwum/projekty/silnik-v03/wyjscie/stl/test_zebatka_16.stl`, `archiwum/projekty/silnik-v03/wyjscie/stl/test_zebatka_32.stl` — kalibracja `BACKLASH` (`0.1 / 0.3 / 0.5 mm`).
- `projekty/silnik-skrzynia/wyjscie/stl/test_tuleja_szesciokat.stl`, `projekty/silnik-skrzynia/wyjscie/stl/test_piasta_szesciokat.stl`, `projekty/silnik-skrzynia/wyjscie/stl/test_zabki_kolo.stl`, `projekty/silnik-skrzynia/wyjscie/stl/test_zabki_tuleja.stl` — kalibracja wariantu skrzyniowego `CLR_HEX` (`0.2 / 0.4 / 0.6 mm` na `AF13`) i zazębienia kłowego.

## Uwagi audytu Etapu 1–3
- **D4 (korekta sum):** W dokumentacji Obsidian widniało „140 szt. w 50 pozycjach”, jednak po wycofaniu `aparat_zaplonowy` `v1.3` w części silnikowej core pozostaje **49 pozycji = 139 szt.**; dodano brakującą `laczka_podstaw` (`skrzynia v0.2`) oraz wszystkie elementy stalowe `STAL_KOLKI`.
- **D5 (`plyta_dzwonu.stl`):** Zamknięte w Etapie 1 — dodano `plyta_dzwonu` do `silnik-v15/model/generuj.py:print_parts()` z `X_GB_END = -237.55` i wygenerowano kanoniczny STL `projekty/silnik-v15/wyjscie/stl/plyta_dzwonu.stl` (`93.55×90.0×8.0 mm`, szczelny, `z=0`); archiwalny plik STL w `silnik-v12/wydania/v1.2-test/` pozostaje nietknięty (`89.25 mm`).
- **D6 (`przewod_1..4`):** Eksport `v1.7` zawiera geometrię wyłącznie strony `L`; w Etapie 2 dodano płaską stopę `0.45 mm`, w Etapie 3 przypisano `TPU-95A` (stronę `P` odbić w slicerze wzdłuż Y).
- **D7 (`kolek_walu` `v1.10`):** Zamknięte w Etapie 3 — otwory `kolnierz_walu` oraz `kolek_walu` ujednolicone do standardu `Ø6.0` (zgodnego z `tarcza_wyjsciowa` skrzyni `Ø6.0`, zamiennego z kołkiem ISO 8734 `Ø6×8`).
- **D8 (`v0.2/v0.3` i `v1.13`):** Kanoniczne wymiary z kodu to `CAM_HALF = 50°`, `PUSH_L = 73.286 mm`, `ROCK_L = 24.0 mm`; przyrost masy/czasu `v1.13` z tabel `4_ocena.md` wynosi ok. `+50 g` / `+4 h 03 min`.
- **D9 (stół i gabaryt):** Kanoniczny stół `350 × 320 × 325 mm` (`v1.4+`); całkowity gabaryt złożenia wynosi `~871 × 305 × 240 mm`.
- **D10 (Etapy 2–3):** Zamknięte — Etap 2 zredukował nawisy `0–1°` (`suwak_sprzegla`, `kolnierz_walu`, `tarcza_silnika`, `tuleja_A/B`, itp.); Etap 3 przeprojektował `korbka` v1.13 do druku poziomego `XY` w `PETG` z retencją M3, pogrubił `widelki_sprzegla` (`3.4→6.0 mm` PETG) i `rura_walu` (`14/8 mm` PETG), dodał otwory retencyjne/montażowe (`kolo_pompy` M3, `podpora_walu` 2×Ø3.2) oraz wdrożył pełną mapę materiałów (`PLA / PETG / PA12 / TPU-95A / STAL_KOLKI`) z weryfikacją 3D FEA.
- **Opcjonalne elementy:** Łapy `v1.11` posiadają po 2 otwory `Ø3.4` pod opcjonalne wkręty `M3` (8 szt., nieliczone w zestawie bazowym — alternatywnie klejone do stołu).
- **Audyt `sk_pierscien`:** Zamknięte w Etapie 1 — w `silnik-skrzynia/model/generuj.py:assembly()` użyte są 3 pierścienie oporowe (`pierscien_wal_glowny`, `pierscien_posr_przod`, `pierscien_posr_tyl`), zaktualizowano ilość `sk_pierscien` w zbiorczym BOM z `1` na `3 szt.`.
