# Ocena: silnik-v02

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| blok_cylindra | tak | tak | 46.0×46.0×94.0 | 72.5 | 189 | 3 h 39 min | 45.7 | 2.51 |
| dzwignia | tak | tak | 48.0×6.0×6.0 | 1.6 | 0 | 0 h 8 min | 1.4 | 0.08 |
| glowica | tak | tak | 46.0×46.0×30.0 | 19.4 | 65 | 1 h 17 min | 11.3 | 0.62 |
| kolnierz | tak | tak | 9.0×9.0×3.0 | 0.2 | 0 | 0 h 2 min | 0.2 | 0.01 |
| kolo_rozrzadu | tak | tak | 51.0×51.0×7.5 | 13.0 | 0 | 0 h 40 min | 7.9 | 0.44 |
| kolo_zamachowe | tak | tak | 60.0×60.0×18.0 | 30.7 | 0 | 1 h 14 min | 14.5 | 0.80 |
| korbka | tak | tak | 37.5×18.0×39.5 | 6.6 | 0 | 0 h 41 min | 5.4 | 0.30 |
| korbowod | tak | tak | 13.0×68.5×6.0 | 3.0 | 0 | 0 h 14 min | 2.6 | 0.14 |
| krzywka | tak | tak | 20.0×16.0×5.0 | 0.9 | 0 | 0 h 6 min | 0.9 | 0.05 |
| podstawa | tak | tak | 74.0×106.0×46.0 | 71.1 | 0 | 3 h 26 min | 39.7 | 2.18 |
| test_walek_8mm | tak | tak | 84.0×22.0×10.0 | 15.3 | 0 | 1 h 7 min | 10.1 | 0.55 |
| test_zebatka_16 | tak | tak | 27.0×27.0×4.0 | 1.7 | 0 | 0 h 11 min | 1.6 | 0.09 |
| test_zebatka_32 | tak | tak | 51.0×51.0×4.0 | 7.1 | 0 | 0 h 27 min | 5.2 | 0.29 |
| test_zebatki_plyta | tak | tak | 112.0×112.0×11.0 | 29.9 | 0 | 2 h 2 min | 21.8 | 1.20 |
| tlok | tak | tak | 29.7×29.7×24.0 | 12.4 | 179 | 0 h 49 min | 8.4 | 0.46 |
| wal_polowa_napedowa | tak | tak | 43.0×40.0×26.0 | 8.9 | 0 | 0 h 38 min | 5.9 | 0.32 |
| wal_polowa_wolna | tak | tak | 43.0×40.0×35.0 | 9.4 | 0 | 0 h 44 min | 6.5 | 0.36 |
| wspornik_rozrzadu | tak | tak | 34.0×16.0×148.0 | 35.1 | 745 | 5 h 28 min | 40.9 | 2.25 |
| zawor | tak | tak | 10.0×10.0×1.5 | 0.1 | 0 | 0 h 1 min | 0.1 | 0.01 |

**Razem czesci (bez probek):** 284.8 cm³ bryly, 192 g, 19 h 9 min druku (jedna po drugiej), filament 10.53 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- blok_cylindra: 189 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- glowica: 65 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- tlok: 179 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- wspornik_rozrzadu: 745 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Cykl 0-720 st co 10 st, 32 czesci, 496 par.
Styki zamierzone (wcisk / oparcie), maks. przekrycie co 60 st:
  blok_cylindra      / kolki                0.304 mm3 (przy 0 st)
  blok_cylindra      / kolki_glowicy        0.152 mm3 (przy 0 st)
  glowica            / kolki_glowicy        0.152 mm3 (przy 0 st)
  kolki              / podstawa             0.304 mm3 (przy 0 st)
  kolki_wspornika    / podstawa             0.209 mm3 (przy 0 st)
  kolki_wspornika    / wspornik_rozrzadu    0.247 mm3 (przy 0 st)
  kolo_rozrzadu      / walek_rozrzadu       0.302 mm3 (przy 0 st)
  sworzen_korbowy    / wal_A                0.174 mm3 (przy 60 st)
  sworzen_korbowy    / wal_B                0.174 mm3 (przy 60 st)
Najmniejsze luzy poza stykami (15 najmniejszych par):
  korbowod           / sworzen_korbowy     0.140 mm  (przy 20 st)
  korbowod           / sworzen_tlokowy     0.140 mm  (przy 20 st)
  dzwignia_1         / os_dzwigni          0.140 mm  (przy 10 st)
  dzwignia_2         / os_dzwigni          0.140 mm  (przy 550 st)
  podstawa           / wal_A               0.144 mm  (przy 10 st)
  podstawa           / wal_B               0.144 mm  (przy 10 st)
  blok_cylindra      / wal_A               0.144 mm  (przy 10 st)
  blok_cylindra      / wal_B               0.144 mm  (przy 10 st)
  blok_cylindra      / tlok                0.149 mm  (przy 0 st)
  pretow_1           / wspornik_rozrzadu   0.149 mm  (przy 0 st)
  pretow_2           / wspornik_rozrzadu   0.149 mm  (przy 0 st)
  glowica            / trzonek_1           0.149 mm  (przy 0 st)
  glowica            / trzonek_2           0.149 mm  (przy 0 st)
  glowica            / os_dzwigni          0.149 mm  (przy 0 st)
  podstawa           / sworzen_korbowy     0.500 mm  (przy 90 st)
WYNIK: brak kolizji
```

## Wnioski

- **Zmiany po pierwszym przebiegu oceny:** krzywka leżała pod stołem (min Z = −2,5), poprawiona w `generuj.py` (`align_z0`). Z koła zamachowego usunąłem rowek odciążający, który dawał 624 mm² nawisu i nic nie wnosił.
- **Nawisy:** blok cylindra (189 mm²) i tłok (179 mm²) to znane okna i otwory z v0.1. Głowica (65 mm²) to otwory poziome pod oś dźwigni. Wspornik rozrządu (745 mm²) to spody dwóch mostków prowadzących popychacze, każdy o rozpiętości 20 mm, czyli na granicy zasady „mostek do ok. 20 mm”. To jest jedyne realne ryzyko wydruku. Jeśli mostki się ugną, otwory popychaczy wyjdą owalne, więc sprawdź je pierwszy po wydruku.
- **Ilości:** w tabeli każda część jest raz. W zestawie są po 2 szt.: krzywka, dźwignia, zawór, kołnierz. Z nimi całość to ok. **195 g, ok. 19 h 26 min druku** (jedna część po drugiej, profil ogólny PrusaSlicera, nie drukarka Hexasphere) i **ok. 10,7 zł filamentu**. Próbki v0.2 (4 pliki): 38,7 g, ok. 3 h 47 min.
- **Kryteria z 1_opis.md:** bez podpór: spełnione w modelu, do potwierdzenia wydrukiem. Składanie bez kleju: spełnione. Pełny cykl zaworów 720°, brak kolizji: spełnione (`sprawdz.py`, krok 10°). Kręci się przez kilkaset obrotów, czas i gramatura z wydruku, luzy z próbek: niesprawdzalne bez wydruku.
- **Wysokość całości** ok. 170 mm (z zaworami i dźwigniami), co Og przyjął.
- **Rekomendacja:** gotowe do wydania jako v0.2-test. Najpierw wydrukować próbki (zwłaszcza `test_walek_8mm`, bo od tego zależy, czy krzywki i koło trzymają się na wałku na wcisk), potem zestaw.
