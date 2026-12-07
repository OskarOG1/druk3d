# Wzorzec-korbka v0.1: połączenia i pasowania

Parametry w `model/generuj.py`. Wartości oznaczone **[założenie]** zostaną potwierdzone wydrukiem próbki `wyjscie/probki/test_szesciokat_i_kolek.stl`.

## Połączenia

| # | Części | Rodzaj | Wymiar nominalny | Luz / wcisk | Parametr | Status |
|---|---|---|---|---|---|---|
| 1 | `silnik` (sześciokąt) ↔ `lacznik_walu` (gniazdo) | przeniesienie momentu | sześciokąt `8.0 mm` / gniazdo `8.2 mm` | `+0.20 mm` (`szesciokat`) | `CLR_HEX` | [założenie] |
| 2 | `lacznik_walu` (czop) ↔ `podpora_lozyskowa` (łożysko) | obrót ślizgowy | czop `Ø10.0 mm` / otwór `Ø10.3 mm` (kropla `45°`) | `+0.30 mm` (`obrot`) | `CLR_J` | [założenie] |
| 3 | `lacznik_walu` (trzpień) ↔ `korbka` (gniazdo) | przeniesienie momentu | sześciokąt `8.0 mm` / gniazdo `8.2 mm` (kropla `45°`) | `+0.20 mm` (`szesciokat`) | `CLR_HEX` | [założenie] |
| 4 | `korbka` + `lacznik_walu` (otwór poprzeczny) | retencja osiowa `M3` | otwór `Ø3.2 mm` (kropla `45°`) + śruba `M3 × 16` | `+0.20 mm` (`luz`) | `M3_HOLE` | [dane: geometria] |
| 5 | `korbka` (otwór osiowy `60 mm`) ↔ `kolek_stalowy` `Ø4 × 60` | wzmocnienie osiowe na wcisk | otwór `Ø4.0 mm` (kropla `45°`) / kołek `Ø4.0 mm` | `0.00 mm` (`wcisk`) | `PRESS` | [założenie] |

## Zabezpieczenie osiowe przed wypadnięciem (rozwiązanie ryzyka z `silnik` v0.1–v1.13)

| Element | Co go trzyma | Maks. luz osiowy | Status |
|---|---|---|---|
| `korbka` na sześciokącie `lacznik_walu` | poprzeczna śruba `M3 × 16` z nakrętką przez otwór `Ø3.2 mm` na `x = 43.5 mm` | `0.0 mm` (blokada kształtowa) | [dane: geometria] |
| `lacznik_walu` w `podpora_lozyskowa` | kołnierz `Ø16 → Ø10` z lewej + kołnierz `Ø13` z prawej (`20.0 mm` na `16.0 mm` wieży) | `±2.0 mm` (bez tarcia czołowego) | [dane: geometria] |
| `kolek_stalowy` `Ø4 × 60` w rączce | wcisk w kanale `Ø4.0 mm` z daszkiem `45°` (270° styku kołowego na całej długości `60.0 mm`) | `0.0 mm` | [założenie] |

## Próbka pasowań (`wyjscie/probki/test_szesciokat_i_kolek.stl`)

| Próbka | Sprawdza | Warianty | Połączenia |
|---|---|---|---|
| `test_szesciokat_i_kolek` | gniazda sześciokątne `8 mm` (pionowe) | `+0.1 / +0.2 / +0.3 mm` | 1, 3 |
| `test_szesciokat_i_kolek` | otwory `Ø4 mm` pionowe | `-0.1 / 0.0 / +0.2 / +0.3 mm` | odniesienie |
| `test_szesciokat_i_kolek` | otwory `Ø4 mm` poziome z daszkiem `45°` | `0.0 / +0.2 mm` | 5 |

### Wyniki próbek (do uzupełnienia po wydruku)

| Data | Drukarka / filament | Próbka | Wynik | Przyjęty parametr |
|---|---|---|---|---|
| – | – | `test_szesciokat_i_kolek` | czeka na wydruk | – |

## Części kupne

| Element | Norma | Wymiar | Ilość |
|---|---|---|---|
| Kołek walcowy stalowy | ISO 8734 / DIN 6325 | `Ø4 × 60 mm` | 1 |
| Śruba z łbem walcowym imbusowym | DIN 912 | `M3 × 16 mm` | 1 |
| Nakrętka sześciokątna samohamowna | DIN 985 | `M3` | 1 |
| Śruba mocująca podstawę | DIN 912 | `M4 × 16 mm` | 4 |

## Kolejność składania
1. Przykręć `podpora_lozyskowa` czterema śrubami `M4 × 16` do płyty testowej / stanowiska silnika na osi `X`.
2. Wsuń `lacznik_walu` (czopem `Ø10 mm`) w gniazdo łożyskowe podpory i nasuń jego gniazdo `8.2 mm` na sześciokąt wyjściowy silnika.
3. Wciśnij kołek stalowy `Ø4 × 60 mm` w osiowy kanał rączki i ramienia `korbka` aż do zlicowania z płaszczyzną czołową.
4. Nasuń piastę `korbka` na sześciokątny trzpień `lacznik_walu` i zablokuj osiowo śrubą `M3 × 16` z nakrętką `M3`.
