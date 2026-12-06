# Ocena: silnik-v111

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| lapa_L | tak | tak | 45.0×30.0×24.0 | 9.8 | 32 | 0 h 36 min | 7.2 | 0.40 |
| lapa_P | tak | tak | 45.0×30.0×24.0 | 9.8 | 32 | 0 h 34 min | 7.1 | 0.39 |

**Razem czesci (bez probek):** 19.7 cm³ bryly, 14 g, 1 h 10 min druku (jedna po drugiej), filament 0.79 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- lapa_L: 32 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- lapa_P: 32 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci nowe w scenie: 4, kroki co 90 st. (0-630), caly zespol: silnik + skrzynia (bieg 5) + wydech.
Najmniejsze luzy (poza zamierzonymi stykami):
  lapa_L_1                   / podstawa                    3.500 mm (przy 0 st)
  lapa_L_2                   / podstawa                    3.500 mm (przy 0 st)
  lapa_P_1                   / podstawa                    3.500 mm (przy 0 st)
  lapa_P_2                   / podstawa                    3.500 mm (przy 0 st)
WYNIK: brak kolizji
```
