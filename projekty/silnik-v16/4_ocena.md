# Ocena: silnik-v16

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| aparat_zaplonowy | tak | tak | 40.0×40.0×46.5 | 40.9 | 348 | 1 h 22 min | 16.7 | 0.92 |
| przewod_1 | tak | tak | 156.0×121.0×26.2 | 2.1 | 580 | 0 h 19 min | 2.7 | 0.15 |
| przewod_2 | tak | tak | 103.0×121.0×26.2 | 1.7 | 414 | 0 h 16 min | 2.3 | 0.13 |
| przewod_3 | tak | tak | 53.0×121.0×26.2 | 1.4 | 343 | 0 h 14 min | 1.8 | 0.10 |
| przewod_4 | tak | tak | 6.0×121.0×26.2 | 1.1 | 379 | 0 h 13 min | 1.4 | 0.08 |
| swieca | tak | tak | 7.6×7.6×24.0 | 0.9 | 26 | 0 h 13 min | 1.1 | 0.06 |

**Razem czesci (bez probek):** 48.1 cm³ bryly, 26 g, 2 h 37 min druku (jedna po drugiej), filament 1.44 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- aparat_zaplonowy: 348 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- przewod_1: 580 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- przewod_2: 414 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- przewod_3: 343 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- przewod_4: 379 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- swieca: 26 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci nowe w scenie: 17, kroki co 90 st. (0-630), caly zespol: silnik + skrzynia (bieg 5) + wydech.
Najmniejsze luzy (poza zamierzonymi stykami):
  przewod_L_1                / przewod_L_2                 1.000 mm (przy 0 st)
  przewod_L_2                / przewod_L_3                 1.000 mm (przy 0 st)
  przewod_P_1                / przewod_P_2                 1.000 mm (przy 0 st)
  przewod_P_2                / przewod_P_3                 1.000 mm (przy 0 st)
  pokrywa_zaworow_L          / swieca_L_m0                 1.700 mm (przy 0 st)
  pokrywa_zaworow_L          / swieca_L_m1                 1.700 mm (przy 0 st)
  pokrywa_zaworow_L          / swieca_L_m2                 1.700 mm (przy 0 st)
  pokrywa_zaworow_L          / swieca_L_m3                 1.700 mm (przy 0 st)
  pokrywa_zaworow_P          / swieca_P_m0                 1.700 mm (przy 0 st)
  pokrywa_zaworow_P          / swieca_P_m1                 1.700 mm (przy 0 st)
  pokrywa_zaworow_P          / swieca_P_m2                 1.700 mm (przy 0 st)
  pokrywa_zaworow_P          / swieca_P_m3                 1.700 mm (przy 0 st)
  pokrywa_zaworow_L          / przewod_L_1                 3.000 mm (przy 0 st)
  pokrywa_zaworow_L          / przewod_L_2                 3.000 mm (przy 0 st)
  pokrywa_zaworow_L          / przewod_L_3                 3.000 mm (przy 0 st)
WYNIK: brak kolizji
```
