# Ocena: silnik-wydech

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| kolektor_zbiorczy_L | tak | tak | 200.0×93.6×43.5 | 114.5 | 600 | 5 h 6 min | 59.0 | 3.25 |
| kolektor_zbiorczy_P | tak | tak | 200.0×93.6×43.5 | 114.5 | 590 | 5 h 5 min | 58.9 | 3.24 |
| podpora_rury | tak | tak | 14.0×46.0×85.6 | 19.2 | 308 | 1 h 10 min | 12.2 | 0.67 |
| podpora_stozek | tak | tak | 10.0×70.0×85.6 | 26.4 | 580 | 1 h 23 min | 15.9 | 0.87 |
| podpora_tlumika | tak | tak | 14.0×70.0×85.6 | 27.1 | 812 | 1 h 37 min | 16.8 | 0.92 |
| tlumik | tak | tak | 60.0×60.0×124.0 | 240.6 | 133 | 4 h 14 min | 73.3 | 4.03 |

**Razem czesci (bez probek):** 542.3 cm³ bryly, 236 g, 18 h 36 min druku (jedna po drugiej), filament 12.99 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- kolektor_zbiorczy_L: 600 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- kolektor_zbiorczy_P: 590 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- podpora_rury: 308 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- podpora_stozek: 580 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- podpora_tlumika: 812 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- tlumik: 133 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
8 katow, 16 czesci wydechu, 281 czesci w scenie, 62 par w poblizu (<3.0 mm bbox)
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

## Podsumowanie v1.4-test

Opaski na cylindrach bloku (2 na kolektor) z zebrem do stopy rury: nawisy <30 st. 119 mm², 30-44 st. 66 mm², dokladnie 45 st. 1227 mm² (rozbicie z STL). Pelny zestaw 14 szt.: ok. 411 g i 32,1 h. Test z silnikiem v1.5 i skrzynia: 8 katow, 281 czesci: brak kolizji, luz opaska-blok 0,2998 mm.
