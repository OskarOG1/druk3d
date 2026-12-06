# Skrzynia biegów v0.1-test: instrukcja

Ręczna skrzynia 4 biegi + wsteczny, napęd korbką, osobna od silnika (łączy ją `tuleja_sprzegla`). Najpierw próbki, potem zestaw. Stoły `.3mf` są ułożone pod stół **350 × 320 mm**. Na innej drukarce zaimportuj `.stl` i kliknij „Arrange”.

Przełożenia z modelu (wejście/wyjście): 1: 2,55; 2: 1,66; 3: 1,19; 4: 1,00; R: −1,98 (obroty przeciwne). Kolejność dźwigni: R N 1 2 3 4 (liniowo). Zmieniaj bieg przy zatrzymanej korbce (zęby czołowe, bez synchronizatorów).

## 1. Próbki (`stol_probki.3mf` lub `probki/*.stl`)

| Próbka | Co sprawdzić |
|---|---|
| test_tuleja_szesciokat + test_piasta_szesciokat | piasta ma wejść w gniazda 0,2 / 0,4 / 0,6; tuleja przesuwna ma jeździć bez zacierania (model: 0,4) |
| test_zabki_kolo + test_zabki_tuleja | złóż oba pierścienie zębów czołowych (obrót zębów o 30°), mają wejść lekko, bez wyczuwalnego luzu kątowego |
| test_walek_8mm, test_zebatki_plyta, test_zebatka_16, test_zebatka_32 | jak w silnik-v02 (wcisk i obrót na pręcie Ø8, luz międzyzębny 36,1 / 36,3 / 36,5) |
| test_sworznie_4mm, test_sworznie_poziome_4mm | kołek Ø4 w otworach pionowych i poziomych |

Wyniki wpisz do `3_polaczenia.md`.

## 2. Zestaw (`stol_obudowa.3mf`, `stol_mechanizm.3mf` lub `stl/*.stl`)

- PLA, wypełnienie 15%, 3 obrysy, warstwa 0,2 mm. Części są obrócone do druku, nie obracaj ich.
- Razem ok. 308 g i ok. 27 h 46 min (PrusaSlicer, profil ogólny, jedna część po drugiej): zapisz realny czas i wagę.
- **Bez podpór oprócz miejsc ryzyka:** `tuleja_B` (pierścień zębów wstecznego 24 z wisi ok. 6 mm nad szyjką, ~870 mm² nawisu), `tuleja_A` (okolica rowka, ~500 mm²), `kolo_posrednie`. Jeśli wydruk się zwiesi, włącz podpory tylko pod tymi trzema częściami.
- `plyta_zmiany` ma dźwignię z gałką stojącą na płycie (druk na płasko, dźwignia do góry).

| Część | Szt. |
|---|---|
| podstawa, sciana_przod, przegroda, sciana_tyl, plyta_zmiany | po 1 |
| widelki_A, widelki_B, widelki_I | po 1 |
| kolo_wejsciowe (20 z + zęby czołowe), kolo_posr_0 (28 z) | po 1 |
| kolo_3_wal (22 z), kolo_3_posr (26 z) | po 1 |
| kolo_2_wal (26 z), kolo_2_posr (22 z) | po 1 |
| kolo_1_wal (31 z), kolo_1_posr (17 z), kolo_R_posr (17 z) | po 1 |
| kolo_posrednie (15 z, wsteczny) | 1 |
| piasta_A, piasta_B (sześciokąt AF 13) | po 1 |
| tuleja_A (3/4), tuleja_B (1/2 + 24 z wsteczny) | po 1 |
| pierscien (oporowy) | 3 |
| tarcza_wyjsciowa, korbka, raczka | po 1 |
| tuleja_sprzegla (opcjonalna, do wału silnika, sześciokąt 8 mm) | 1 |

## 3. Części kupne i składanie

Lista kupnych i kolejność składania: `../../3_polaczenia.md`. Podglądy: `podglad/` (złożenie z płytą i bez, widok z góry na 1 biegu i wstecznym, GIF-y obrotu i zmiany biegów).

## 4. Znane ryzyka (z symulacji i rozważań, bez wydruku)

- Koła i piasty trzyma tylko wcisk na pręcie Ø8 (bez kołka poprzecznego). Przy zacinaniu zębów czołowych mogą się obracać na pręcie.
- Rowki krzywkowe płyty: przejście koła pośredniego (14,5 mm skoku) idzie pod ok. 46° do osi, możliwy opór. Pierwsza korekta: mniejsze `IDL_TRAVEL` albo dłuższy skok płyty (`PITCH_U`, teraz 18 mm).
- Płyta leży na ścianach i trzymają ją 2 kołki 4×16. Odwrócenie skrzyni ją zdejmie.
- Luz osiowy wałów ok. 0–2 mm (pierścienie), zęby czołowe mają 1,5 mm luzu w neutrze.
