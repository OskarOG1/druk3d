# Skrzynia biegów: połączenia i pasowania

Wartości **[założenie]** potwierdzą dopiero wydrukowane próbki (Og nie ma jeszcze drukarki). Luzy jak w v0.2 (obrót 0,3, wcisk 0,0, luz międzyzębny 0,3).

| # | Części | Rodzaj | Wymiar | Luz / wcisk | Parametr | Status |
|---|---|---|---|---|---|---|
| 1 | wał Ø8 ↔ koła kół napędowych (wejściowe, 5 kół wałka pośredniego), piasty A i B, tarcza, pierścienie, korbka | wcisk | otwór Ø8,0 | 0,0 | `PRESS` | [założenie] |
| 2 | wał Ø8 ↔ koła wolne 22 / 26 / 31 i kolo posrednie | obrót | otwór Ø8,3 | 0,3 | `CLR_J` | [założenie] |
| 3 | wał Ø8 ↔ ściany (łożyska) | obrót | otwór Ø8,3 | 0,3 | `CLR_J` | [założenie] |
| 4 | waleczek Ø8 koła pośredniego ↔ przegroda i ściana tylna | wcisk | otwór Ø8,0 | 0,0 | `PRESS` | [założenie] |
| 5 | piasta sześciokątna AF 13 ↔ tuleja przesuwna | ślizg po sześciokącie | gniazdo AF 13,4 | 0,4 | `CLR_HEX` | [założenie], próbka `test_tuleja_szesciokat` (0,2 / 0,4 / 0,6) |
| 6 | zęby czołowe tulei ↔ zęby koła wolnego | zazębienie czołowe | 6 zębów po 20°, luz kątowy 10° z każdej strony | – | `DOG_W` | [założenie], próbki `test_zabki_*` |
| 7 | koła współpracujące | zazębienie m 1,5 | oś 36,3 mm (suma zębów 48) | luz międzyzębny ok. 0,3 | `BL` | [założenie], jak próbka v0.2 (36,1 / 36,3 / 36,5) |
| 8 | koło pośrednie 15 z ↔ koło 17 z i koło wsteczne 24 z | zazębienie | osie 24,3 i 29,55 mm | j.w. | `BL` | [założenie] |
| 9 | widełki ↔ rowek tulei | ślizg | rowek 5,6 mm, widełki 4,6 mm | 0,5 po stronie | `FORK_T` | [założenie] |
| 10 | widełki ↔ szyny Ø4 | ślizg | otwór Ø4,3 poziomy | 0,3 | `CLR_PIN` | [założenie] |
| 11 | szyny Ø4 ↔ ściany | wcisk, otwory poziome (w tylnej i przedniej ślepe, 5 mm) | Ø4,0 | 0,0 | `PRESS` | [założenie] |
| 12 | kołek 4×12 ↔ widełki | wcisk | otwór Ø4,0 pionowy, gł. 6 | 0,0 | `PRESS` | [założenie] |
| 13 | kołek 4×12 w widełkach ↔ rowek płyty | ślizg | rowek 5,0 | 0,5 | `SLOT_R` | [założenie] |
| 14 | kołki 4×16 w ścianach ↔ rowki prowadzące płytę | ślizg | rowek 5,0 | 0,5 | `SLOT_R` | [założenie] |
| 15 | ściany ↔ podstawa | 12 kołków 4×12, wcisk | otwory Ø4,0 pionowe, gł. 6 w każdej części | 0,0 | `PRESS` | [założenie] |
| 16 | koło pośrednie ↔ widełki I | pierścień widełek w rowku koła | rowek 5,6 mm, otwór pierścienia Ø15,2 | 0,3 | – | [założenie] |

## Zabezpieczenie przed wypadnięciem

| Element | Co go trzyma | Status |
|---|---|---|
| waly Ø8 osiowo | wał wejściowy: koło 20 z + korbka po obu stronach ściany; wał główny: pierścień wewnątrz i tarcza na zewnątrz tylnej ściany; wałek pośredni: 2 pierścienie | [założenie] |
| koła i piasty na wale | tylko wcisk (tarcie), bez kołka poprzecznego; moment ręczny mały, ale to ryzyko przy 4. biegu | [założenie], ryzyko |
| płyta zmiany biegów | ciężar + 2 kołki 4×16 w rowkach, bez ogranicznika odrywania | [założenie] |
| widełki | szyny i kołki w rowkach płyty | [dane: geometria] |
| koło pośrednie | waleczek wciśnięty w przegrodę i ścianę tylną, pierścień widełek | [założenie] |

## Próbki do wydruku (Og: przed zestawem)

| Próbka | Sprawdza | Warianty |
|---|---|---|
| test_tuleja_szesciokat + test_piasta_szesciokat | luz tulei przesuwnej na piaście (połączenie 5) | 0,2 / 0,4 / 0,6 mm |
| test_zabki_kolo + test_zabki_tuleja | wchodzenie zębów czołowych (połączenie 6), ręcznie dociśnij jedno do drugiego | 1 wariant (10° luzu), jeśli za ciasno zwiększ `GAP`/zmniejsz `DOG_W` |
| test_walek_8mm, test_zebatki_plyta, test_zebatka_16, test_zebatka_32, test_sworznie_4mm, test_sworznie_poziome_4mm | wcisk i obrót na Ø8, luz międzyzębny, otwory Ø4 | z projektów silnik-v02 / silnik (wspólne parametry) |

### Wyniki próbek

| Data | Drukarka / filament | Próbka | Wynik | Przyjęty parametr |
|---|---|---|---|---|
| – | – | – | czeka na wydruk | – |

## Części kupne (długości z modelu, do sprawdzenia u dostawcy)

| Element | Wymiar | Szt. |
|---|---|---|
| Pręt stalowy ciągniony Ø8 | 31 mm (wał wejściowy) | 1 |
| Pręt stalowy Ø8 | 125 mm (wał główny) | 1 |
| Pręt stalowy Ø8 | 151 mm (wałek pośredni) | 1 |
| Pręt stalowy Ø8 | 70 mm (waleczek koła pośredniego) | 1 |
| Pręt stalowy Ø4 | 135 mm (szyny A/B) | 2 |
| Pręt stalowy Ø4 | 71 mm (szyna widełek koła pośredniego) | 1 |
| Kołek walcowy 4×12 (ISO 8734) | ściany–podstawa (12) + widełki (3) | 15 |
| Kołek walcowy 4×16 | prowadzenie płyty | 2 |
| Kołek walcowy 4×40 | rączka korbki | 1 |

## Kolejność składania (część po części, ruch sprawdzaj po każdym kroku)

1. Wciśnij 12 kołków 4×12 w podstawę (6 mm), nałóż ściany przednią, przegrodę i tylną.
2. Wałek pośredni: wciśnij koła 28, 26, 22, 17 (1. bieg), 17 (wsteczny) wg pozycji z `INSTRUKCJA.md`, przełóż przez ściany, na końcach pierścienie oporowe.
3. Wał główny: piasta A i B na pręt (wcisk), nasuń koło 22 (zęby do tulei A), tuleję A, koło 26, tuleję B (zęby 24 z do tyłu), koło 31; pierścień i tarcza za tylną ścianą.
4. Wał wejściowy z kołem 20 z i korbką.
5. Koło pośrednie 15 z: nałóż pierścień widełek I na rowek koła, wsuń waleczek Ø8 przez przegrodę i ścianę tylną.
6. Szyny Ø4, widełki A i B w rowkach tulei, kołki 4×12 w widełki.
7. Kołki 4×16 w górę ścian, połóż płytę (kołki widełek w rowkach), nasuń dźwignię na pozycję N.
