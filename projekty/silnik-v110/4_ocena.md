# Ocena: silnik-v110

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| kolek_walu | tak | tak | 5.6×5.6×7.6 | 0.2 | 0 | 0 h 3 min | 0.2 | 0.01 |
| kolnierz_walu | tak | tak | 44.0×44.0×14.5 | 7.8 | 1318 | 0 h 31 min | 6.2 | 0.34 |
| podpora_walu | tak | tak | 81.0×40.0×10.0 | 11.9 | 0 | 0 h 34 min | 7.8 | 0.43 |
| rura_walu | tak | tak | 14.0×14.0×150.0 | 11.3 | 0 | 2 h 28 min | 13.9 | 0.76 |

**Razem czesci (bez probek):** 31.2 cm³ bryly, 28 g, 3 h 36 min druku (jedna po drugiej), filament 1.54 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- kolnierz_walu: 1318 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci nowe w scenie: 7, kroki co 90 st. (0-630), caly zespol: silnik + skrzynia (bieg 5) + wydech.
Najmniejsze luzy (poza zamierzonymi stykami):
  kolek_walu_1               / sk_sciana_tyl               1.100 mm (przy 0 st)
  kolek_walu_2               / sk_sciana_tyl               1.100 mm (przy 0 st)
  rura_walu                  / sk_tarcza_wyjsciowa         3.500 mm (przy 0 st)
  rura_walu                  / sk_wal_glowny               3.639 mm (przy 0 st)
WYNIK: brak kolizji
```
