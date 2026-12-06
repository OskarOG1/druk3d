# Ocena: silnik-wydech

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| kolektor_zbiorczy_L | tak | tak | 200.0×38.7×43.5 | 100.7 | 4019 | 3 h 40 min | 45.8 | 2.52 |
| kolektor_zbiorczy_P | tak | tak | 200.0×38.7×43.5 | 100.7 | 4082 | 3 h 40 min | 45.9 | 2.52 |
| podpora_rury | tak | tak | 14.0×46.0×85.6 | 19.2 | 308 | 1 h 10 min | 12.2 | 0.67 |
| podpora_tlumika | tak | tak | 14.0×70.0×85.6 | 27.1 | 812 | 1 h 37 min | 16.8 | 0.92 |
| tlumik | tak | tak | 60.0×60.0×124.0 | 240.6 | 133 | 4 h 14 min | 73.3 | 4.03 |

**Razem czesci (bez probek):** 488.3 cm³ bryly, 194 g, 14 h 22 min druku (jedna po drugiej), filament 10.67 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- kolektor_zbiorczy_L: 4019 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- kolektor_zbiorczy_P: 4082 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- podpora_rury: 308 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- podpora_tlumika: 812 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- tlumik: 133 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
4 katow, 12 czesci wydechu, 266 czesci w scenie, 24 par w poblizu (<3.0 mm bbox)
Najmniejsze luzy:
  kolek_tlumika_L            / kolektor_zbiorczy_L         0.100 mm
  kolek_tlumika_L            / tlumik_L                    0.100 mm
  kolek_tlumika_P            / kolektor_zbiorczy_P         0.100 mm
  kolek_tlumika_P            / tlumik_P                    0.100 mm
  kolektor_zbiorczy_L        / tlumik_L                    0.181 mm
  kolektor_zbiorczy_P        / tlumik_P                    0.181 mm
  kolektor_zbiorczy_L        / podpora_rury_L1             0.200 mm
  kolektor_zbiorczy_L        / podpora_rury_L2             0.200 mm
  kolektor_zbiorczy_P        / podpora_rury_P1             0.200 mm
  kolektor_zbiorczy_P        / podpora_rury_P2             0.200 mm
  podpora_tlumika_L          / tlumik_L                    0.200 mm
  podpora_tlumika_P          / tlumik_P                    0.200 mm
WYNIK: brak kolizji
```

## Podsumowanie v1.1-test

Pelny zestaw 10 szt.: ok. 321 g i 23,7 h (2×45,9 g + 2×73,3 g + 4×12,2 g + 2×16,8 g). Nawisy kolektora ok. 4050 mm² (w tym ok. 700 mm² to scianki dokladnie 45°). Test kolizji: 4 katy (co 180°) z kolkami i zaciskami V: brak kolizji, luz zacisk-kolektor 0,295 mm, kolek 0,0995 mm.
