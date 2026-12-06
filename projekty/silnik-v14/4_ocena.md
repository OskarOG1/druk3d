# Ocena: silnik-v14

Stol 320x330x330 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| chlodnica | tak | tak | 24.0×110.0×120.0 | 257.0 | 131 | 7 h 23 min | 111.2 | 6.11 |
| obudowa_termostatu | tak | tak | 30.0×30.0×20.8 | 14.7 | 0 | 0 h 26 min | 6.3 | 0.35 |
| oslona_wentylatora | tak | tak | 100.0×100.0×14.0 | 17.4 | 0 | 1 h 16 min | 17.9 | 0.99 |
| plyta_stojaka | tak | tak | 100.0×140.0×8.0 | 111.7 | 0 | 3 h 26 min | 46.4 | 2.55 |
| podstawka_alternatora | tak | tak | 35.0×30.0×87.0 | 91.3 | 0 | 2 h 0 min | 33.4 | 1.84 |
| waz_gorny | tak | tak | 126.2×57.0×16.0 | 42.8 | 0 | 1 h 17 min | 19.5 | 1.07 |
| wentylator | tak | tak | 88.0×83.4×6.0 | 6.8 | 0 | 0 h 38 min | 6.8 | 0.38 |
| wspornik_pompy | tak | tak | 21.7×20.0×3.0 | 1.3 | 0 | 0 h 6 min | 1.1 | 0.06 |

**Razem czesci (bez probek):** 543.1 cm³ bryly, 243 g, 16 h 32 min druku (jedna po drugiej), filament 13.34 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- chlodnica: 131 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci nowe: 9, pary: 1971, kroki co 90 st.
Najmniejsze luzy:
  pompa_wody             / wspornik_pompy          0.300 mm (przy 0 st)
  kolektor_ssacy         / obudowa_termostatu      0.500 mm (przy 0 st)
  obudowa_termostatu     / pompa_wody              0.500 mm (przy 0 st)
  obudowa_termostatu     / waz_gorny               0.500 mm (przy 0 st)
  waz_gorny              / wspornik_pompy          0.700 mm (przy 0 st)
  chlodnica              / kolek_wentylatora       2.000 mm (przy 0 st)
  oslona_wentylatora     / plyta_stojaka           3.000 mm (przy 0 st)
  kolo_pompy             / wspornik_pompy          3.448 mm (przy 0 st)
  aparat_zaplonowy       / obudowa_termostatu      3.500 mm (przy 0 st)
  pasek                  / wspornik_pompy          3.501 mm (przy 0 st)
  pompa_wody             / waz_gorny               4.000 mm (przy 0 st)
  chlodnica              / wentylator              4.500 mm (przy 0 st)
  pasek                  / waz_gorny               5.505 mm (przy 0 st)
  kolo_pompy             / waz_gorny               7.000 mm (przy 0 st)
  plyta_stojaka          / wentylator             11.295 mm (przy 0 st)
WYNIK: brak kolizji
```

## Zestaw z ilościami (po 1 sztuce, 8 części + stalowy kołek Ø4×12)
Razem ok. 243 g, ok. 16 h 30 min, filament ok. 13,3 zł. Sprawdzenie: `wyjscie/sprawdz_ruchu.txt` (720° co 90°, brak kolizji; najmniejszy luz węża do pompy 4,0 mm, paska do wspornika 3,5 mm). Nawis chłodnicy 131 mm² (rowki żeber), reszta 0.
