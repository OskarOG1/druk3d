# Wzorzec-korbka v0.1: architektura i interfejsy

## Układ współrzędnych złożenia
- **Oś wału:** `X` (kierunek od wyjścia silnika `x = 0.0` w stronę korbki `x = +98.5 mm`). **[dane]**
- **Oś pionowa:** `Z`, płaszczyzna podstawy podpory `Z = 0.0 mm`, oś wału `Z = 46.0 mm` (zgodna z `archiwum/projekty/silnik/model/generuj.py`: `AX_Z = 46.0`). **[dane]**
- **Stół drukarki:** `350.0 × 320.0 × 325.0 mm`. **[dane]**

## Podział na moduły

| Moduł | Rola | Zakres w osi X (złożenie) | Status |
|---|---|---|---|
| `silnik_wyjscie` | Sześciokąt wyjściowy wału silnika `8.0 mm` (`AX_Z = 46.0`) | `x <= 0.0 .. +10.0` | [dane: `silnik`] |
| `lacznik_walu` | Sprzęgło pośrednie: gniazdo `8.2` -> czop `Ø10.0` -> trzpień `8.0` + otwór retencyjny `M3` | `x = 0.0 .. 48.5` | [dane] |
| `podpora_lozyskowa` | Zewnętrzne łożysko ślizgowe `Ø10.3` na wysokości `Z = 46.0 mm` | `x = 16.0 .. 38.0` (wieża `19.0 .. 35.0`) | [dane] |
| `korbka` | Piasta `15.0 mm` + ramię `ARM = 45.0 mm` + rączka `Ø10.0 × 45.0 mm` (łącznie `60.0 mm`) | `x = 38.5 .. 98.5` | [dane] |
| `kolek_stalowy` | Wkładka wzmacniająca `Ø4 × 60 mm` (ISO 8734, kupna) wewnątrz rączki i ramienia korbki | `x = 38.5 .. 98.5` | [dane] |

## Porty i budżet luzów (`interfejsy.json`)

| Para portów | Typ | Pozycja `[x, y, z]` | Wymiar / Pasowanie | Luz osiowy / promieniowy |
|---|---|---|---|---|
| `silnik_hex_out` <-> `lacznik_hex_in` | `wal_szesciokat` | `[0.0, 0.0, 46.0]` | `8.0 mm`, `szesciokat` (`+0.2`) | `±0.5 mm` / `0.2 mm` |
| `lacznik_czop_out` <-> `podpora_lozysko_in` | `styk_osiowy` | `[27.0, 0.0, 46.0]` | `Ø10.0 mm`, `obrot` (`+0.3`) | `2.0 mm` luzu obustronnie / `0.3 mm` |
| `lacznik_korbka_hex_out` <-> `korbka_hex_in` | `wal_szesciokat` | `[38.5, 0.0, 46.0]` | `8.0 mm`, `szesciokat` (`+0.2`) | `±0.5 mm` / `0.2 mm` |
| `korbka_retencja_out` <-> `lacznik_retencja_in` | `kolki_ustalajace` | `[43.5, 0.0, 46.0]` | `M3 / Ø3.2 mm`, `luz` (`+0.2`) | blokada osiowa M3 |
| `korbka_kolek_gniazdo` <-> `kolek_stalowy_pin` | `kolki_ustalajace` | `[38.5, 44.955, 44.0]` | `Ø4.0 mm`, `wcisk` (`0.0`) | `±0.5 mm` / `0.0 mm` |

## Ryzyka styków i prześwity
1. **Prześwit korbka – podpora w pełnym obrocie (`0–360°`):** podstawa podpory kończy się na `x = 38.0 mm`, a piasta korbki zaczyna na `x = 38.5 mm` (`0.5 mm` luzu osiowego do podstawy oraz `3.5 mm` do wieży podpory `x = 35.0 mm`). Dzięki temu przy `ARM = 45.0 mm` korbka nie uderza w podporę przy dolnym martwym punkcie. **[dane: geometria]**
   - *Uwaga montażowa:* ponieważ `AX_Z = 46.0 mm` i `ARM = 45.0 mm` (`R_raczki = 5.0 mm`, dolna krawędź rączki schodzi do `Z = -4.0 mm`), korbka pracuje na wysunięciu poza krawędź stołu lub na płycie dystansowej silnika.
2. **Luz osiowy w łożysku:** czop łącznika ma `19.85 mm` (`x = 17.0 .. 36.85`), a wieża podpory ma `16.0 mm` (`x = 19.0 .. 35.0`) — ok. `1.9 mm` luzu między kołnierzami zapobiega tarciu czołowemu (lekcja z tulei `silnik` v1.2/v1.5). **[dane]**
3. **Retencja osiowa korbki:** poprzeczna śruba `M3` na `x = 43.5 mm` przechodzi przez gniazdo w piaście korbki i wchodzi w otwór trzpienia łącznika, całkowicie eliminując samoczynne zsunięcie się korbki podczas kręcenia. **[dane]**
