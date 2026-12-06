# Skrzynia v0.2-test: mocowanie do silnika

Dwie nowe części (PLA, wypełnienie 15%): `tuleja_wejsciowa_v2` (1 szt., Ø20×47, druk wejściem sworznia na stole) i `laczka_podstaw` (1 szt., 10×80×3, płasko). Kupne: pręt wejściowy Ø8 stal (bez zmian).

## Co się zmienia
- **Zapas wciśnięcia:** tuleja ma 13 mm gniazda z wciskiem Ø8 plus kieszeń Ø9 × 4 mm bez wcisku. Pręt wystający ze ściany skrzyni może być o ok. 4 mm dłuższy lub krótszy, a tuleja nadal siada na ścianie. Poprzednio zapas wynosił 0 mm.
- **Przesunięcie skrzyni:** tuleja jest dłuższa o 4 mm (47), więc skrzynia z podstawą stoi 4 mm dalej w −X (X_GB0 w kodzie silnika v1.2–v1.5: −247,25; po zapasie 4 mm i luzie 0,3 mm: −251,55), a plyta_dzwonu wydłuża się o 4 mm (jej początek wyznacza X_GB_END).
- **Łączka podstaw:** płytka 3 mm na styku podstawy skrzyni i plyty dzwonu (zakładka 5 mm na każdą stronę, klejona), spina je w jedną podstawę. Zakładka ma tylko 5 mm, bo podstawa skrzyni wystaje 6 mm przed ścianę.
- **Wyjście wału:** istnieje już `tarcza_wyjsciowa` Ø44 (wcisk na wale głównym, 2 otwory Ø6 na r = 15). Nowego wyjścia nie dodawałem.

## Zmiana w silniku (do przeniesienia przez wątek silnika)
W `silnik-v12/model/generuj.py`: `TUL_L = 47.0`, a w `part_sleeve` dodać kieszeń `cut(cyl(4.5, 4.01, z0=TUL_PRESS))`. Do tego czasu `skrzynia/model/mocowanie.py` robi to w pamięci (patch), bez zmiany plików silnika.

## Test
`model/sprawdz_mocowanie.py 90`: silnik v1.3 + skrzynia (bieg 4) + wydech v1.2 + nowe części, 8 kątów co 90°, 271 części: brak kolizji. Luzy: tuleja / suwak sprzęgła 0,1 mm, łączka / ściana przednia 1,0 mm, plyta_dzwonu / podest 1,25 mm. Styki zamierzone (tuleja–ściana, tuleja–pręt, podstawa–płyta, łączka–podstawy, płyta–dzwon).

## Ryzyka [założenia]
- Zakładka łączki 5 mm na klej to mało; w razie potrzeby wydrukować dłuższą i podciąć podstawę.
- Silnik v1.5 (x > 110) nie zachodzi na skrzynię (x < −229), więc nie sprawdzałem go ponownie.

## Aktualizacja: luz tulei
Tył tulei ma 0,3 mm luzu do ściany skrzyni (skrzynia stoi dalej o 0,3 mm: X_GB0 = −251,55). Test z silnikiem v1.5 i wydechem: 8 kątów, 282 części, brak kolizji; luz tuleja–ściana 0,300 mm.
