# Ocena: silnik-v18

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| filtr_oleju | tak | tak | 27.6×27.6×35.0 | 16.3 | 344 | 0 h 29 min | 7.2 | 0.39 |
| odpowietrzenie | tak | tak | 16.0×16.0×15.5 | 2.2 | 47 | 0 h 11 min | 1.5 | 0.08 |
| pompa_paliwa | tak | tak | 23.0×25.5×24.5 | 7.0 | 246 | 0 h 17 min | 3.8 | 0.21 |
| waz_odpowietrzenia | tak | tak | 5.0×56.4×5.0 | 0.7 | 299 | 0 h 4 min | 0.9 | 0.05 |

**Razem czesci (bez probek):** 26.2 cm³ bryly, 13 g, 1 h 2 min druku (jedna po drugiej), filament 0.74 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- filtr_oleju: 344 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- odpowietrzenie: 47 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- pompa_paliwa: 246 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- waz_odpowietrzenia: 299 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci nowe w scenie: 6, kroki co 90 st. (0-630), caly zespol: silnik + skrzynia (bieg 5) + wydech.
Najmniejsze luzy (poza zamierzonymi stykami):
  przewod_L_1                / waz_odpowietrzenia_L        1.500 mm (przy 0 st)
  przewod_L_2                / waz_odpowietrzenia_L        1.500 mm (przy 0 st)
  przewod_P_1                / waz_odpowietrzenia_P        1.500 mm (przy 0 st)
  przewod_P_2                / waz_odpowietrzenia_P        1.500 mm (przy 0 st)
  filtr_oleju                / podest_silnika              2.400 mm (przy 0 st)
  podest_silnika             / pompa_paliwa                3.311 mm (przy 0 st)
  filtr_oleju                / podstawa                    3.500 mm (przy 0 st)
  podstawa                   / pompa_paliwa                3.500 mm (przy 0 st)
  pokrywa_zaworow_L          / waz_odpowietrzenia_L        7.500 mm (przy 0 st)
  pokrywa_zaworow_P          / waz_odpowietrzenia_P        7.500 mm (przy 0 st)
  glowica_L_m1               / odpowietrzenie_L           11.236 mm (przy 0 st)
  glowica_L_m2               / odpowietrzenie_L           11.236 mm (przy 0 st)
  glowica_P_m1               / odpowietrzenie_P           11.236 mm (przy 0 st)
  glowica_P_m2               / odpowietrzenie_P           11.236 mm (przy 0 st)
  odpowietrzenie_L           / przewod_L_2                21.500 mm (przy 0 st)
WYNIK: brak kolizji
```
