# Ocena: silnik-v13

Stol 320x330x330 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| alternator | tak | tak | 58.0×58.0×55.5 | 146.5 | 0 | 2 h 29 min | 45.0 | 2.47 |
| aparat_zaplonowy | tak | tak | 40.0×40.0×38.0 | 39.3 | 348 | 0 h 57 min | 14.8 | 0.81 |
| filtr_powietrza | tak | tak | 100.0×100.0×30.0 | 204.1 | 0 | 4 h 1 min | 66.5 | 3.66 |
| gaznik | tak | tak | 70.0×70.0×30.0 | 62.5 | 0 | 1 h 44 min | 25.1 | 1.38 |
| kolektor_ssacy | tak | tak | 198.5×68.2×18.0 | 186.7 | 791 | 4 h 7 min | 64.3 | 3.54 |
| kolektor_wydechowy | tak | tak | 200.0×18.7×16.0 | 52.0 | 130 | 1 h 35 min | 23.6 | 1.30 |
| kolo_alternatora | tak | tak | 38.0×38.0×9.0 | 10.2 | 0 | 0 h 22 min | 5.0 | 0.28 |
| kolo_pompy | tak | tak | 40.0×40.0×9.0 | 11.3 | 0 | 0 h 24 min | 5.4 | 0.30 |
| pasek | tak | tak | 102.0×60.0×5.0 | 3.1 | 0 | 0 h 14 min | 3.8 | 0.21 |
| pompa_wody | tak | tak | 46.0×46.0×21.2 | 35.2 | 0 | 0 h 50 min | 13.0 | 0.71 |

**Razem czesci (bez probek):** 751.0 cm³ bryly, 266 g, 16 h 43 min druku (jedna po drugiej), filament 14.65 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- aparat_zaplonowy: 348 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- kolektor_ssacy: 791 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- kolektor_wydechowy: 130 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci nowe: 11, pary: 2299, kroki co 90 st.
Najmniejsze luzy:
  blok_V_m0              / kolektor_wydechowy_L    0.300 mm (przy 0 st)
  blok_V_m0              / kolektor_wydechowy_P    0.300 mm (przy 0 st)
  blok_V_m1              / kolektor_wydechowy_L    0.300 mm (przy 0 st)
  blok_V_m1              / kolektor_wydechowy_P    0.300 mm (przy 0 st)
  blok_V_m2              / kolektor_wydechowy_L    0.300 mm (przy 0 st)
  blok_V_m2              / kolektor_wydechowy_P    0.300 mm (przy 0 st)
  blok_V_m3              / kolektor_wydechowy_L    0.300 mm (przy 0 st)
  blok_V_m3              / kolektor_wydechowy_P    0.300 mm (przy 0 st)
  glowica_L_m0           / kolektor_wydechowy_L    0.300 mm (przy 0 st)
  glowica_L_m1           / kolektor_wydechowy_L    0.300 mm (przy 0 st)
  glowica_L_m2           / kolektor_wydechowy_L    0.300 mm (przy 0 st)
  glowica_L_m3           / kolektor_wydechowy_L    0.300 mm (przy 0 st)
  glowica_P_m0           / kolektor_wydechowy_P    0.300 mm (przy 0 st)
  glowica_P_m1           / kolektor_wydechowy_P    0.300 mm (przy 0 st)
  glowica_P_m2           / kolektor_wydechowy_P    0.300 mm (przy 0 st)
WYNIK: brak kolizji
```

## Zestaw z ilościami (kolektor wydechowy ×2, reszta po 1)
Razem ok. 290 g, ok. 18 h 20 min, filament ok. 16 zł. Wszystko wizualne, bez mocowań. Sprawdzenie: `wyjscie/sprawdz_ruchu.txt` (2299 par, 720° co 90°, brak kolizji; kolektory wydechowe 0,3 mm od głowic i bloków). Nawisy: kolektor ssący 791 mm² (progi kanałów 2 mm), aparat 348 mm² (stopień 3 mm), reszta małe.
