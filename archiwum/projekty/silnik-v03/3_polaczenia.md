# Silnik v0.3 (V2 90°): połączenia i pasowania

Bazą są połączenia z `../silnik/3_polaczenia.md` (v0.1) i `../silnik-v02/3_polaczenia.md` (v0.2). Wartości **[założenie]** potwierdzą dopiero wydrukowane próbki. Og nie ma drukarki, więc na razie nic nie jest potwierdzone wydrukiem.

## Zmiany względem v0.2

| # | Części | Rodzaj | Wymiar | Luz / wcisk | Parametr | Status |
|---|---|---|---|---|---|---|
| 1 | czop korbowy 4×26 ↔ oba policzki wału i 2 korbowody | wcisk w policzkach, obrót w korbowodach | otwory Ø4,0 (policzki), Ø4,3 (korbowody) | 0,0 / 0,3 | `PRESS`, `CLR_PIN` | [założenie] |
| 2 | blok V ↔ podstawa | 4 kołki 4×16, wcisk | otwory Ø4,0 | 0,0 | `PRESS` | [założenie] |
| 3 | głowica L / P ↔ blok V | 2 kołki 4×16 na głowicę, wcisk | otwory Ø4,0 w skosie 45° | 0,0 | `PRESS` | [założenie] |
| 4 | wałek rozrządu Ø8 ↔ ścianki blok V (2 łożyska) | obrót | otwory Ø8,3 poziome | 0,3 | `CLR_J` | [założenie] |
| 5 | 4 krzywki i koło z=44 ↔ wałek Ø8 | wcisk, fazę ustawia się wg znaków | otwory Ø8,0 | 0,0 | `PRESS` | [założenie] |
| 6 | koło zamachowe z zębnikiem z=22 ↔ wał (sześciokąt 23 mm) | sześciokąt, moment | gniazdo 8,2 | 0,2 | `CLR_HEX` | [założenie] |
| 7 | zębnik z=22 ↔ koło z=44 | zazębienie 2:1, moduł 1,5 | oś 49,8 mm | luz międzyzębny 0,3 | `BACKLASH` | [założenie] |
| 8 | popychacz Ø4 ↔ żebro w bloku V i płyta głowicy | ślizg, 2 prowadzenia | otwory Ø4,3 | 0,3 | `CLR_PIN` | [założenie] |
| 9 | reszta banku (dźwignie, zawory, kołnierze, trzonki, sprężynki) | jak v0.2 | jak v0.2 | jak v0.2 | `CLR_PIN`, `PRESS` | [założenie] |

## Zabezpieczenie przed wypadnięciem

| Element | Co go trzyma | Status |
|---|---|---|
| czop korbowy 4×26 | policzki wału, ścianki bloku (0,5 mm luzu osiowego) | [dane: geometria] |
| wałek rozrządu | koło z=44 i krzywki na wcisk, ścianki bloku | [założenie] |
| głowice | 2 kołki 4×16 i ciężar | [założenie], brak ogranicznika odrywania |
| osie dźwigni | tylko dopasowanie | [założenie], ryzyko wysunięcia (jak v0.2) |

## Próbki

Te same co v0.2 (`../silnik-v02/wyjscie/stl/test_*.stl`), z jedną zmianą: `test_zebatki_*` dla zębatek 22/44 w `wyjscie/stl/`. Dla czopu 4×26 wystarczą otwory Ø4 z `test_sworznie_4mm`. Skos 45° otworów w bloku V nie ma osobnej próbki: obejmuje go `test_sworznie_poziome_4mm` w orientacji obróconej o 45° w slicerze.

### Wyniki próbek

| Data | Drukarka / filament | Próbka | Wynik | Przyjęty parametr |
|---|---|---|---|---|
| – | – | – | czeka na wydruk (brak drukarki) | – |

## Części kupne (v0.3)

| Element | Norma / wymiar | Ilość |
|---|---|---|
| Kołek walcowy stalowy 4×16 | ISO 8734 / DIN 6325 | 8 (4 podstawa + 4 głowice) |
| Kołek walcowy stalowy 4×20 | jak wyżej (sworzeń korbowy v0.1 zastąpiony 4×26) | 0 |
| Kołek walcowy stalowy 4×26 | czop korbowy | 1 |
| Kołek walcowy stalowy 4×24 | sworznie tłokowe (2) i trzonki zaworów (4) | 6 |
| Pręt stalowy Ø4 × 73,3 | popychacz | 4 |
| Pręt stalowy Ø4 × 34 | oś dźwigni | 2 |
| Pręt stalowy Ø8 × 58 | wałek rozrządu | 1 |
| Sprężynka ściskana Ø7 × 11, drut 0,6 | do sprawdzenia u dostawcy | 4 |

Długości to wymiary z modelu i trzeba je sprawdzić u dostawcy.

## Fazy rozrządu (po złożeniu wałka)

Kąty krzywek mierzone w płaszczyźnie YZ (od +Y do +Z) przy wale w położeniu θ = 0 (korba w górze):

| Krzywka | Kąt środka garbu przy θ = 0 |
|---|---|
| ssąca bank L | 112,5° |
| wydechowa bank L | 202,5° |
| ssąca bank P | −22,5° |
| wydechowa bank P | 67,5° |

Wynik symulacji (kąt wału θ, otwarcie zaworu): ssący L −64° do 154°, wydechowy L −244° do −26°, ssący P 26° do 244°, wydechowy P −154° do 64°. GMP banku L przy θ = −45°, banku P przy θ = +45°. Interwały zapłonu 270°/450° (V2 90° na jednym czopie).

## Kolejność składania

1. Wciśnij 4 kołki 4×16 w ściany podstawy.
2. Złóż wał z dwoma korbowodami: czop 4×26 przez policzek napędowy, korbowód L, korbowód P i policzek wolny. Włóż tłoki z sworzniami 4×24.
3. Połóż czopy wału w gniazdach podstawy. Nasuń blok V na kołki, wprowadzając tłoki w cylindry.
4. Przełóż wałek Ø8×58 przez ścianki bloku, wciśnij 4 krzywki wg tabeli faz oraz koło z=44.
5. Nałóż koło zamachowe z zębnikiem na długi sześciokąt, zazębiając z kołem z=44 (znaki na zębach).
6. Złóż 2 głowice osobno (zawory, sprężynki, osie dźwigni), nasuń na kołki 4×16 w górnych płaszczyznach cylindrów.
7. Włóż 4 popychacze od góry przez płyty głowic i żebra bloku, aż oprą się o krzywki. Dźwignie siądą na popychaczach.
8. Wciśnij korbkę. Obracaj dwa pełne obroty: każdy zawór otwiera się raz.
