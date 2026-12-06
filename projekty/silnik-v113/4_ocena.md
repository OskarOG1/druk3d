# Ocena: silnik-v113

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| korbka | tak | tak | 39.0×18.0×131.5 | 11.9 | 61 | 1 h 52 min | 11.2 | 0.62 |
| plyta_stojaka | tak | tak | 171.0×140.0×8.0 | 191.2 | 0 | 5 h 42 min | 77.5 | 4.26 |
| waz_dolny | tak | tak | 174.0×41.5×119.8 | 42.2 | 252 | 1 h 52 min | 24.6 | 1.35 |
| waz_gorny | tak | tak | 197.2×57.0×16.0 | 61.0 | 0 | 1 h 53 min | 27.7 | 1.52 |

**Razem czesci (bez probek):** 306.3 cm³ bryly, 141 g, 11 h 20 min druku (jedna po drugiej), filament 7.75 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- korbka: 61 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- waz_dolny: 252 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci nowe w scenie: 8, kroki co 90 st. (0-630), caly zespol: silnik + skrzynia (bieg 5) + wydech.
Najmniejsze luzy (poza zamierzonymi stykami):
  korbka                     / podstawa                    1.000 mm (przy 0 st)
  blok_V_m3                  / korbka                      1.005 mm (przy 0 st)
  chlodnica                  / kolek_wentylatora           2.000 mm (przy 0 st)
  korbka                     / pompa_wody                  2.300 mm (przy 180 st)
  kolki_m3                   / korbka                      3.000 mm (przy 90 st)
  pasek                      / waz_dolny                   3.000 mm (przy 0 st)
  korbka                     / pasek                       3.300 mm (przy 180 st)
  chlodnica                  / wentylator                  4.500 mm (przy 0 st)
  kolo_pompy                 / korbka                      4.800 mm (przy 180 st)
  miska                      / waz_dolny                  10.728 mm (przy 0 st)
  podest_silnika             / waz_dolny                  10.728 mm (przy 0 st)
  korbka                     / miska                      11.500 mm (przy 0 st)
  korbka                     / waz_dolny                  21.552 mm (przy 270 st)
  waz_dolny                  / wentylator                 22.713 mm (przy 0 st)
  blok_V_m3                  / waz_gorny                  27.970 mm (przy 0 st)
WYNIK: brak kolizji
```
