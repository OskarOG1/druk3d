# Ocena: silnik-wydech

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| kolektor_zbiorczy_L | tak | tak | 204.0×41.5×38.0 | 102.0 | 4247 | 3 h 36 min | 47.0 | 2.59 |
| kolektor_zbiorczy_P | tak | tak | 204.0×41.5×38.0 | 102.0 | 4278 | 3 h 36 min | 47.1 | 2.59 |
| podpora_rury | tak | tak | 14.0×46.0×85.6 | 19.2 | 308 | 1 h 10 min | 12.2 | 0.67 |
| podpora_tlumika | tak | tak | 14.0×70.0×85.6 | 27.1 | 812 | 1 h 37 min | 16.8 | 0.92 |
| tlumik | tak | tak | 60.0×60.0×124.0 | 240.8 | 78 | 4 h 7 min | 72.7 | 4.00 |

**Razem czesci (bez probek):** 491.1 cm³ bryly, 196 g, 14 h 6 min druku (jedna po drugiej), filament 10.77 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- kolektor_zbiorczy_L: 4247 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- kolektor_zbiorczy_P: 4278 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- podpora_rury: 308 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- podpora_tlumika: 812 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- tlumik: 78 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
4 katow, 10 czesci wydechu, 264 czesci w scenie, 12 par w poblizu (<3.0 mm bbox)
Najmniejsze luzy:
  kolektor_zbiorczy_L        / tlumik_L                    0.181 mm
  kolektor_zbiorczy_P        / tlumik_P                    0.181 mm
  kolektor_zbiorczy_L        / podpora_rury_L1             0.200 mm
  kolektor_zbiorczy_L        / podpora_rury_L2             0.200 mm
  kolektor_zbiorczy_P        / podpora_rury_P1             0.200 mm
  kolektor_zbiorczy_P        / podpora_rury_P2             0.200 mm
  podpora_tlumika_L          / tlumik_L                    0.200 mm
  podpora_tlumika_P          / tlumik_P                    0.200 mm
  kolektor_zbiorczy_L        / kolektor_wydechowy_L        0.295 mm
  kolektor_zbiorczy_P        / kolektor_wydechowy_P        0.295 mm
  tlumik_L                   / kolektor_wydechowy_L       12.295 mm
  tlumik_P                   / kolektor_wydechowy_P       12.295 mm
WYNIK: brak kolizji
```

## Pełny zestaw (10 sztuk) i nawisy: korekta 6.12 (15:40)

Liczby w tabeli są na 1 sztukę każdej z 5 części. Pełny zestaw (2 kolektory zbiorcze + 2 tłumiki + 4 podpory rury + 2 podpory tłumika): **ok. 322 g i ok. 23,3 h**.

Nawisy kolektorów zbiorczych (ok. 4250 mm²): ok. 700 mm² to ścianki dokładnie 45° (próg > 45° łapie je przez zaokrąglenia, jak przy bloku V; przy progu 0,72 zostaje 3538 mm²), reszta 3100–3500 mm² to ścianki rur i kołnierzy 45° o kącie ≥ 41° od poziomu. Rury zbiorcze są pełne (bez kanału) i mają płaską stopę 17 mm do druku, więc nie ma mostkowania. Wymaga sprawdzenia w slicerze.
