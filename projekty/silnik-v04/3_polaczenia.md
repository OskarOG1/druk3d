# Silnik v0.4 (V4 90°): połączenia i pasowania

Bazą są połączenia v0.1–v0.3 (`../silnik-v03/3_polaczenia.md`). Wartości **[założenie]** potwierdzą dopiero wydrukowane próbki. Og nie ma drukarki, więc nic nie jest jeszcze potwierdzone wydrukiem.

## Zmiany względem v0.3

| # | Części | Rodzaj | Wymiar | Luz / wcisk | Parametr | Status |
|---|---|---|---|---|---|---|
| 1 | policzki wału sąsiednich modułów ↔ tuleja | sześciokąt 8 mm w tulei, przenosi moment, ustala fazę czopów (180° = 3 × 60°, hex się pokrywa) | gniazda 8,2 × 7,5 mm głębokości z każdej strony | 0,2 | `CLR_HEX` | [założenie] |
| 2 | czop korbowy 4×26 ↔ policzki modułu i 2 korbowody | jak v0.3, po jednym czopie na moduł | otwory Ø4,0 / Ø4,3 | 0,0 / 0,3 | `PRESS`, `CLR_PIN` | [założenie] |
| 3 | blok V ×2 ↔ podstawa | po 4 kołki 4×16, wcisk | otwory Ø4,0 | 0,0 | `PRESS` | [założenie] |
| 4 | wałek rozrządu ↔ ścianki obu bloków | 4 łożyska Ø8,3 | otwory poziome | 0,3 | `CLR_J` | [założenie] |
| 5 | pozostałe połączenia | jak v0.3 | jak v0.3 | jak v0.3 | – | [założenie] |

## Zabezpieczenie przed wypadnięciem

| Element | Co go trzyma | Status |
|---|---|---|
| tuleja wału | tylko dopasowanie sześciokątów, luka 1 mm do policzków | [założenie], ryzyko: może się przesuwać osiowo. W v1.0 rozważyć kołek poprzeczny |
| wałek rozrządu | koło z=44 na wcisk i krzywki | [założenie] |
| reszta | jak v0.3 | [założenie] |

## Próbki

Te same co v0.3 (`../silnik-v03/wyjscie/stl/test_*.stl`), z uzupełnieniem: sześciokąt z `test_czop_i_szesciokat` (v0.1) obejmuje gniazdo tulei (luz 0,2).

### Wyniki próbek

| Data | Drukarka / filament | Próbka | Wynik | Przyjęty parametr |
|---|---|---|---|---|
| – | – | – | czeka na wydruk (brak drukarki) | – |

## Części kupne (V4)

| Element | Norma / wymiar | Ilość |
|---|---|---|
| Kołek walcowy stalowy 4×16 | ISO 8734 / DIN 6325 | 16 (8 podstawa + 8 głowice) |
| Kołek walcowy stalowy 4×26 (czop korbowy) | jak wyżej | 2 |
| Kołek walcowy stalowy 4×24 (sworznie tłokowe 4 + trzonki zaworów 8) | jak wyżej | 12 |
| Pręt stalowy Ø4 × 73,3 (popychacz) | pręt ciągniony, cięty | 8 |
| Pręt stalowy Ø4 × 34 (oś dźwigni) | pręt ciągniony, cięty | 4 |
| Pręt stalowy Ø8 × 118 (wałek rozrządu) | pręt ciągniony, cięty | 1 |
| Sprężynka ściskana Ø7 × 11, drut 0,6 | do sprawdzenia u dostawcy | 8 |

## Fazy rozrządu (kąt środka garbu w płaszczyźnie YZ przy θ = 0, korba modułu 1 w górze)

| Moduł (x) | Krzywka | Kąt przy θ = 0 | GMP cylindra przy θ |
|---|---|---|---|
| 0 (x = −30), czop 0° | ssąca L / wydechowa L | 112,5° / 202,5° | −45° |
| 0 | ssąca P / wydechowa P | −22,5° / 67,5° | +45° |
| 1 (x = +30), czop 180° | ssąca L / wydechowa L | 202,5° / 292,5° | −225° |
| 1 | ssąca P / wydechowa P | 67,5° / 157,5° | −135° |

Okna otwarcia z symulacji mają środek na środku suwu ssania i wydechu danego cylindra (np. moduł 0 L: ssanie 45°, wydech −135°).

## Kolejność składania

1. Wciśnij po 4 kołki 4×16 w ściany podstawy przy każdym module.
2. Złóż wał: moduł po lewej (zamach): policzek lewy z długim sześciokątem, 2 korbowody na czopie 4×26, policzek prawy. Tuleja na sześciokąty policzków sąsiadujących modułów. Moduł po prawej analogicznie, czop przesunięty o 180°.
3. Włóż tłoki z sworzniami 4×24 w korbowody. Połóż wał w gniazdach podstawy.
4. Nasuń 2 bloki V na kołki, wprowadzając tłoki w cylindry.
5. Przełóż wałek Ø8×118 przez ścianki bloków, wciśnij 8 krzywek (fazy w `wyjscie/` po wygenerowaniu: `PSI/2` względem v0.3) i koło z=44.
6. Nałóż koło zamachowe z zębnikiem na długi sześciokąt, zazębiając z kołem z=44.
7. Złóż 4 głowice osobno, nasuń na kołki 4×16, włóż 8 popychaczy.
8. Wciśnij korbkę. Obracaj dwa pełne obroty: każdy z 8 zaworów otwiera się raz.
