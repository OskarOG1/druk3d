# Ocena: silnik-wydech

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| kolektor_zbiorczy_L | tak | tak | 200.0×38.7×43.5 | 100.7 | 4019 | 3 h 40 min | 45.8 | 2.52 |
| kolektor_zbiorczy_P | tak | tak | 200.0×38.7×43.5 | 100.7 | 4082 | 3 h 40 min | 45.9 | 2.52 |
| podpora_rury | tak | tak | 14.0×46.0×85.6 | 19.2 | 308 | 1 h 10 min | 12.2 | 0.67 |
| podpora_stozek | tak | tak | 10.0×70.0×85.6 | 26.4 | 580 | 1 h 23 min | 15.9 | 0.87 |
| podpora_tlumika | tak | tak | 14.0×70.0×85.6 | 27.1 | 812 | 1 h 37 min | 16.8 | 0.92 |
| tlumik | tak | tak | 60.0×60.0×124.0 | 240.6 | 133 | 4 h 14 min | 73.3 | 4.03 |

**Razem czesci (bez probek):** 514.7 cm³ bryly, 210 g, 15 h 45 min druku (jedna po drugiej), filament 11.55 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- kolektor_zbiorczy_L: 4019 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- kolektor_zbiorczy_P: 4082 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- podpora_rury: 308 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- podpora_stozek: 580 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- podpora_tlumika: 812 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- tlumik: 133 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
8 katow, 16 czesci wydechu, 270 czesci w scenie, 30 par w poblizu (<3.0 mm bbox)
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

## Podsumowanie v1.2-test

Pelny zestaw 14 szt.: ok. 384 g i 29,2 h (v1.1 + 4 x podpora_stozek 15,9 g / 1 h 23 min). Test kolizji: 8 katow (co 90 st.), 270 czesci w scenie: brak kolizji, luz kolek 0,0995 mm.
