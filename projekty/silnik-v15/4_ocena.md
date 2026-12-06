# Ocena: silnik-v15

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| blok_V_czolo | tak | tak | 52.5×165.5×82.7 | 150.2 | 834 | 7 h 37 min | 91.6 | 5.04 |
| kolo_pompy | tak | tak | 37.0×37.0×9.0 | 9.2 | 0 | 0 h 25 min | 4.9 | 0.27 |
| oslona_wentylatora | tak | tak | 100.0×100.0×14.0 | 17.3 | 0 | 1 h 15 min | 17.9 | 0.98 |
| pasek | tak | tak | 99.0×40.0×6.0 | 3.5 | 0 | 0 h 16 min | 4.3 | 0.24 |
| plyta_pompy | tak | tak | 26.0×44.0×9.0 | 9.1 | 164 | 0 h 31 min | 5.4 | 0.29 |
| podstawka_alternatora | tak | tak | 40.0×30.0×82.8 | 99.4 | 0 | 2 h 4 min | 35.3 | 1.94 |
| pompa_wody | tak | tak | 38.0×38.0×10.5 | 11.2 | 0 | 0 h 29 min | 5.8 | 0.32 |
| tuleja_wejsciowa | tak | tak | 20.0×20.0×47.0 | 12.1 | 63 | 0 h 55 min | 8.6 | 0.47 |
| waz_dolny | tak | tak | 103.0×36.5×97.8 | 29.5 | 212 | 1 h 20 min | 17.4 | 0.96 |

**Razem czesci (bez probek):** 341.4 cm³ bryly, 191 g, 14 h 53 min druku (jedna po drugiej), filament 10.51 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- blok_V_czolo: 834 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- plyta_pompy: 164 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- tuleja_wejsciowa: 63 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- waz_dolny: 212 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci nowe: 11, pary: 2420, kroki co 90 st.
Najmniejsze luzy:
  obudowa_termostatu     / waz_gorny               0.500 mm (przy 0 st)
  plyta_pompy            / walek_rozrzadu          0.599 mm (przy 0 st)
  oslona_wentylatora     / waz_dolny               1.000 mm (przy 0 st)
  blok_V_m0              / walek_rozrzadu          1.144 mm (przy 0 st)
  blok_V_m1              / walek_rozrzadu          1.144 mm (przy 0 st)
  blok_V_m2              / walek_rozrzadu          1.144 mm (przy 0 st)
  kolki_pompy            / pompa_wody              1.250 mm (przy 0 st)
  kolo_pompy             / waz_dolny               1.500 mm (przy 0 st)
  pasek                  / pompa_wody              2.000 mm (przy 0 st)
  plyta_pompy            / waz_dolny               2.069 mm (przy 0 st)
  korbka                 / pompa_wody              2.300 mm (przy 180 st)
  kolki_pompy            / krzywka_P1_m3           2.500 mm (przy 270 st)
  alternator             / pasek                   3.000 mm (przy 0 st)
  pasek                  / waz_dolny               3.000 mm (przy 0 st)
  korbka                 / pasek                   3.300 mm (przy 180 st)
WYNIK: brak kolizji
```
