# Silnik v0.3-test (V2 90°): instrukcja

Wersja testowa: V2 90° z jednym czopem korbowym, dwiema głowicami z zaworami, wałkiem rozrządu w „V” (OHV) i kołem zamachowym. Napęd korbką ręczną. 2 obroty wału to jeden cykl zaworów. Stoły `.3mf` pod stół **350 × 320 mm**.

## 1. Próbki (`stol_probki.3mf` lub `probki/*.stl`)

Jak w v0.2: `test_walek_8mm` (wcisk 0,0 / 0,1 / 0,2 dla krzywek i koła, obrót +0,2 / +0,3 / +0,4 dla łożysk), `test_zebatki_*` (kołek koła 44 w odległościach 49,9 / 50,1 / 50,3 mm od środkowego kołka koła 22: wybierz lekki, bez zacinania), `test_sworznie_4mm`, `test_sworznie_poziome_4mm`, `test_czop_i_szesciokat`, `test_tlok_w_cylindrze`. Wyniki wpisz do `3_polaczenia.md`.

## 2. Zestaw (`stol_czesci.3mf` lub `stl/*.stl`)

PLA, wypełnienie 15%, 3 obrysy, warstwa 0,2 mm. Ok. 238 g i ok. 21,5 h (profil ogólny PrusaSlicera, jedna część po drugiej). **Blok V drukuj pierwszy**: ma 1753 mm² nawisów (cylindry pod 45°), a poza modelem nie sprawdzę, czy PLA to utrzyma bez podpór. Części są ustawione do druku, nie obracaj ich.

| Część | Szt. |
|---|---|
| podstawa | 1 |
| blok_V | 1 |
| wal_polowa_napedowa | 1 |
| wal_polowa_wolna (długi sześciokąt) | 1 |
| korbowod | 2 |
| tlok | 2 |
| korbka | 1 |
| kolo_zamachowe (zębnik z=22) | 1 |
| kolo_rozrzadu (z=44) | 1 |
| krzywka | 4 |
| glowica | 2 |
| dzwignia | 4 |
| zawor | 4 |
| kolnierz | 4 |

## 3. Części kupne

| Element | Norma / wymiar | Szt. |
|---|---|---|
| Kołek walcowy stalowy 4×16 | ISO 8734 / DIN 6325 | 8 |
| Kołek walcowy stalowy 4×26 (czop korbowy) | jak wyżej | 1 |
| Kołek walcowy stalowy 4×24 (sworznie tłokowe 2 + trzonki zaworów 4) | jak wyżej | 6 |
| Pręt stalowy Ø4 × 73,3 (popychacz) | pręt ciągniony, cięty | 4 |
| Pręt stalowy Ø4 × 34 (oś dźwigni) | pręt ciągniony, cięty | 2 |
| Pręt stalowy Ø8 × 58 (wałek rozrządu) | pręt ciągniony, cięty | 1 |
| Sprężynka ściskana Ø7 × 11, drut 0,6 | do sprawdzenia u dostawcy | 4 |

Wymiary pochodzą z modelu. Sprawdź dostępność, zanim kupisz.

## 4. Składanie

Kolejność i fazy krzywek są w `3_polaczenia.md` (sekcje „Fazy rozrządu” i „Kolejność składania”). Skrót: kołki w podstawie, wał z dwoma korbowodami i tłokami, blok V na kołki, wałek z 4 krzywkami i kołem z=44, koło zamachowe z zębnikiem, głowice, popychacze, korbka.

Znane ograniczenia: brak przeciwciężaru na wale (do v0.4), osie dźwigni i głowice bez zabezpieczenia przed wysunięciem, krzywki i koło na wcisk bez klina.
