# Ocena: silnik-v11

Stol 320x330x330 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| miska_olejowa | tak | tak | 263.8×87.0×24.0 | 95.6 | 0 | 7 h 33 min | 93.1 | 5.12 |
| pokrywa_rozrzadu | tak | tak | 81.0×130.3×8.4 | 8.2 | 0 | 0 h 36 min | 9.2 | 0.51 |
| pokrywa_zaworow | tak | tak | 233.0×62.5×29.5 | 75.2 | 0 | 5 h 40 min | 77.3 | 4.25 |

**Razem czesci (bez probek):** 179.0 cm³ bryly, 180 g, 13 h 49 min druku (jedna po drugiej), filament 9.88 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- Brak.

## Ruch i kolizje (model/sprawdz.py)

```
styk ('miska', 'podstawa') min 0.0
styk ('pokrywa_zaworow_P', 'glowica_P_m1') min 0.0
styk ('pokrywa_zaworow_L', 'glowica_L_m1') min 0.0
styk ('pokrywa_zaworow_P', 'glowica_P_m2') min 0.0
styk ('pokrywa_zaworow_P', 'glowica_P_m3') min 0.0
styk ('pokrywa_zaworow_L', 'glowica_L_m3') min 0.0
styk ('pokrywa_zaworow_L', 'glowica_L_m2') min 0.0
styk ('pokrywa_rozrzadu', 'podstawa') min 0.0
styk ('pokrywa_zaworow_L', 'glowica_L_m0') min 0.0
styk ('pokrywa_zaworow_P', 'glowica_P_m0') min 0.0
Czesci: 192, pary: 753, kroki co 60 st.
Najmniejsze luzy:
  pokrywa_rozrzadu     / kolo_zamachowe        0.250 mm (przy 0 st)
  pokrywa_rozrzadu     / blok_V_m0             0.350 mm (przy 0 st)
  pokrywa_zaworow_L    / dzwignia_L1_m0        2.963 mm (przy 60 st)
  pokrywa_zaworow_L    / dzwignia_L2_m0        2.963 mm (przy 600 st)
  pokrywa_zaworow_L    / dzwignia_L1_m1        2.963 mm (przy 300 st)
  pokrywa_zaworow_L    / dzwignia_L2_m1        2.963 mm (przy 120 st)
  pokrywa_zaworow_L    / dzwignia_L1_m2        2.963 mm (przy 480 st)
  pokrywa_zaworow_L    / dzwignia_L2_m2        2.963 mm (przy 300 st)
  pokrywa_zaworow_L    / dzwignia_L1_m3        2.963 mm (przy 240 st)
  pokrywa_zaworow_L    / dzwignia_L2_m3        2.963 mm (przy 60 st)
  pokrywa_zaworow_P    / dzwignia_P1_m0        2.963 mm (przy 120 st)
  pokrywa_zaworow_P    / dzwignia_P2_m0        2.963 mm (przy 660 st)
WYNIK: brak kolizji
```

## Zestaw obudów z ilościami
Miska ×1, pokrywa rozrządu ×1, pokrywa zaworów ×2: razem ok. 257 g, ok. 19 h 29 min, filament ok. 14,1 zł. Z zestawem V8 (v1.0-test, ok. 824 g, 75,6 h) razem ok. 1081 g, ok. 95 h, ok. 59 zł.
