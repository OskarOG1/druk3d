# Ocena: silnik

Stol 320x330x330 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| blok_cylindra | tak | tak | 38.0×40.0×90.0 | 45.0 | 90 | 3 h 8 min | 37.7 | 2.07 |
| korbka | tak | tak | 37.5×18.0×39.5 | 6.6 | 0 | 0 h 41 min | 5.4 | 0.30 |
| korbowod | tak | tak | 13.0×68.5×6.0 | 3.0 | 0 | 0 h 14 min | 2.6 | 0.14 |
| podstawa | tak | tak | 74.0×80.0×46.0 | 59.8 | 0 | 2 h 54 min | 33.7 | 1.85 |
| test_czop_i_szesciokat | tak | tak | 84.0×46.0×25.0 | 15.9 | 0 | 1 h 33 min | 12.2 | 0.67 |
| test_sworznie_4mm | tak | tak | 72.0×18.0×8.0 | 9.8 | 0 | 0 h 38 min | 6.3 | 0.35 |
| test_tlok_w_cylindrze | tak | tak | 153.8×38.0×12.0 | 25.8 | 10 | 1 h 10 min | 15.6 | 0.86 |
| tlok | tak | tak | 29.7×29.7×24.0 | 12.4 | 179 | 0 h 49 min | 8.4 | 0.46 |
| wal_polowa_napedowa | tak | tak | 43.0×40.0×26.0 | 8.9 | 0 | 0 h 38 min | 5.9 | 0.32 |
| wal_polowa_wolna | tak | tak | 43.0×40.0×16.0 | 8.3 | 0 | 0 h 30 min | 5.2 | 0.28 |

**Razem czesci (bez probek):** 144.1 cm³ bryly, 99 g, 8 h 55 min druku (jedna po drugiej), filament 5.44 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- blok_cylindra: 90 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- test_tlok_w_cylindrze: 10 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- tlok: 179 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
wal_A            vs podstawa       min   0.144 mm  (przy 0 st)
wal_A            vs blok_cylindra  min   0.144 mm  (przy 0 st)
wal_B            vs podstawa       min   0.144 mm  (przy 0 st)
wal_B            vs blok_cylindra  min   0.144 mm  (przy 0 st)
korbowod         vs wal_A          min   0.500 mm  (przy 0 st)
korbowod         vs wal_B          min   0.500 mm  (przy 0 st)
korbowod         vs blok_cylindra  min   1.970 mm  (przy 75 st)
korbowod         vs podstawa       min   7.500 mm  (przy 75 st)
tlok             vs blok_cylindra  min   0.150 mm  (przy 0 st)
tlok             vs korbowod       min   0.500 mm  (przy 0 st)
tlok             vs wal_A          min  10.000 mm  (przy 180 st)
tlok             vs wal_B          min  10.000 mm  (przy 180 st)
korbka           vs podstawa       min   1.000 mm  (przy 0 st)
korbka           vs blok_cylindra  min   1.000 mm  (przy 0 st)
sworzen_korbowy  vs blok_cylindra  min   0.500 mm  (przy 0 st)
sworzen_korbowy  vs podstawa       min   0.500 mm  (przy 90 st)
```
