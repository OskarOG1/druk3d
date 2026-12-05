# Silnik v0.1 (moduł tłokowy): połączenia i pasowania

Parametry w `model/generuj.py`. Wartości oznaczone **[założenie]** potwierdzą dopiero wydrukowane próbki.

## Połączenia

| # | Części | Rodzaj | Wymiar | Luz / wcisk | Parametr | Status |
|---|---|---|---|---|---|---|
| 1 | tłok ↔ cylinder | ślizg | Ø30 / tłok Ø29,7 | 0,3 na średnicy | `CLR_P` | [założenie] |
| 2 | sworzeń korbowy 4×20 ↔ ramiona wału | wcisk, ustala fazę obu połówek | otwór Ø4,0, pionowy | 0,0 | `PRESS` | [założenie] |
| 3 | sworzeń korbowy ↔ korbowód (duże oczko) | obrót | otwór Ø4,3, pionowy | 0,3 | `CLR_PIN` | [założenie] |
| 4 | sworzeń tłokowy 4×24 ↔ tłok | wcisk | otwór Ø4,0, **poziomy** | 0,0 | `PRESS` | [założenie] |
| 5 | sworzeń tłokowy ↔ korbowód (małe oczko) | obrót | otwór Ø4,3, pionowy | 0,3 | `CLR_PIN` | [założenie] |
| 6 | czop wału Ø10 ↔ łożysko (podstawa + blok) | obrót | łożysko Ø10,3 | 0,3 | `CLR_J` | [założenie] |
| 7 | sześciokąt 8 ↔ korbka | przeniesienie momentu, wcisk | gniazdo 8,2 | 0,2 | `CLR_HEX` | [założenie] |
| 8 | kołki 4×16 ↔ podstawa i blok | wcisk, ustalenie bloku | otwory Ø4,0, pionowe, gł. 8,5 | 0,0 | `PRESS` | [założenie] |

## Zabezpieczenie przed wypadnięciem (sprawdzone w modelu)

| Element | Co go trzyma | Maks. przesunięcie | Status |
|---|---|---|---|
| sworzeń tłokowy | ścianka cylindra | 3,0 mm; w tłoku zostaje min. 5,5 mm | [dane: geometria] |
| sworzeń korbowy | ścianki łożysk | 0,5 mm | [dane: geometria] |
| połówki wału | ścianki łożysk + sworzeń | 0,5 mm osiowo | [dane: geometria] |
| korbka | tylko tarcie na sześciokącie | brak ogranicznika | [założenie] |
| blok cylindra | tylko tarcie na 4 kołkach | brak ogranicznika | [założenie] |

Ryzyko: korbka albo blok mogą się zsuwać. Jeśli wyjdzie to na wydruku, dodam w v0.2 poprzeczny kołek albo zatrzask.

## Próbki (`wyjscie/stl/test_*.stl`)

| Próbka | Sprawdza | Warianty | Połączenia |
|---|---|---|---|
| test_tlok_w_cylindrze | luz tłoka | 0,2 / 0,3 / 0,4 | 1 |
| test_sworznie_4mm | otwory pionowe Ø4 | −0,1 / 0 / +0,2 / +0,3 / +0,4 | 2, 3, 5, 8 |
| test_sworznie_poziome_4mm | otwory poziome Ø4 (jak w tłoku) | −0,1 / 0 / +0,2 / +0,3 / +0,4 | 4 |
| test_czop_i_szesciokat | łożysko Ø10, gniazdo sześciokąta + trzpień | +0,2 / 0,3 / 0,4 oraz +0,1 / 0,2 / 0,3 | 6, 7 |

Wartości są wygrawerowane na próbkach. Do każdego otworu włóż kołek i zapisz wynik: za luźno / pasuje / nie wchodzi.

### Wyniki próbek

| Data | Drukarka / filament | Próbka | Wynik | Przyjęty parametr |
|---|---|---|---|---|
| – | – | – | czeka na wydruk | – |

## Części kupne

| Element | Norma | Ilość |
|---|---|---|
| Kołek walcowy stalowy 4×20 | ISO 8734 / DIN 6325 | 1 |
| Kołek walcowy stalowy 4×24 | ISO 8734 / DIN 6325 | 1 |
| Kołek walcowy stalowy 4×16 | ISO 8734 / DIN 6325 | 4 |

Długości 16, 20 i 24 mm dla Ø4 to wymiary, które przyjąłem w modelu. Przed zakupem sprawdź dostępność u dostawcy.

## Kolejność składania

1. Wciśnij 4 kołki 4×16 w ścianki podstawy.
2. Wciśnij sworzeń 4×20 w ramię połówki napędowej (z sześciokątem). Nałóż korbowód dużym oczkiem i dociśnij połówkę wolną.
3. Włóż małe oczko korbowodu w szczelinę tłoka i przeciśnij sworzeń 4×24 przez tłok.
4. Połóż czopy wału w półkolistych gniazdach podstawy.
5. Nasuń blok cylindra od góry. Tłok wchodzi w cylinder od spodu, a blok siada na kołkach.
6. Wciśnij korbkę na sześciokąt.
