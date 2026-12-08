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
| test_sworznie_poziome_4mm | tak | tak | 72.0×12.0×12.0 | 9.5 | 196 | 0 h 42 min | 6.8 | 0.38 |
| test_tlok_w_cylindrze | tak | tak | 153.8×38.0×12.0 | 25.8 | 10 | 1 h 10 min | 15.6 | 0.86 |
| tlok | tak | tak | 29.7×29.7×24.0 | 12.4 | 179 | 0 h 49 min | 8.4 | 0.46 |
| wal_polowa_napedowa | tak | tak | 43.0×40.0×26.0 | 8.9 | 0 | 0 h 38 min | 5.9 | 0.32 |
| wal_polowa_wolna | tak | tak | 43.0×40.0×16.0 | 8.3 | 0 | 0 h 30 min | 5.2 | 0.28 |

**Razem czesci (bez probek):** 144.1 cm³ bryly, 99 g, 8 h 55 min druku (jedna po drugiej), filament 5.44 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- blok_cylindra: 90 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- test_sworznie_poziome_4mm: 196 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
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

## Wnioski

### Nawisy (położenie odczytane z STL, w orientacji do druku)
| Część | mm² | Gdzie | Ocena |
|---|---|---|---|
| tlok | 108 | dolne krawędzie 2 rowków pierścieni (z≈3 i 6), głębokość 0,6 mm | drukowalne, nawis 0,6 mm |
| tlok | 71 | górna połowa poziomego otworu sworznia Ø4 (z≈13–14) | drukowalne jako mały mostek; owalność sprawdzi próbka `test_sworznie_poziome_4mm` |
| blok_cylindra | 76 | mostek nad oknem cylindra, 18 mm (z≈50) | drukowalne jako mostek |
| blok_cylindra | 15 | drobne krawędzie przy przejściu pokład → cylinder (z≈64–65) | pomijalne |
| test_sworznie_poziome_4mm | 196 | górne połowy 5 poziomych otworów | celowe, to jest przedmiot testu |
| test_tlok_w_cylindrze | 10 | grawer „D30” na ściance | pomijalne |

Żadna część nie wymaga podpór.

### Kryteria z 1_opis.md
| Kryterium | Stan |
|---|---|
| Druk bez podpór | spełnione w modelu (tylko mostki ≤ 18 mm); niepotwierdzone wydrukiem |
| Składanie bez kleju i lutownicy | spełnione w projekcie (wcisk, tarcie, geometria); niepotwierdzone wydrukiem |
| Kręci się płynnie przez kilkaset obrotów | brak kolizji w pełnym obrocie co 15°; płynności nie da się sprawdzić bez wydruku |
| Zmierzony czas druku i gramatura | slicer (profil ogólny): 99 g, 8 h 55 min części po kolei; realny pomiar po wydruku |
| Luzy dobrane na próbkach | czeka na wydruk 4 próbek |

### Koszt i czas
- Filament na zestaw: 99 g, czyli 5,44 zł przy 55 zł/kg, a w zakresie 40–70 zł/kg od 3,96 do 6,93 zł.
- Próbki: 41 g, 4 h 3 min (jednorazowo).
- Kołki stalowe (6 szt.): brak danych o cenie. Do uzupełnienia po wycenie u dostawcy.
- Czas jest z profilu ogólnego PrusaSlicera, a nie z drukarek Hexasphere.

### Rekomendacja
Gotowe do wydania testowego **v0.1-test**: najpierw 4 próbki, potem 1 zestaw do złożenia. Po wydruku trzeba wpisać wyniki próbek do `3_polaczenia.md`. Jeśli luzy wyjdą inne niż 0,3, wrócić do kroku 3.
