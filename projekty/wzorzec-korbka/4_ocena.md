# Ocena: wzorzec-korbka

Stol 350x320x325 mm, PETG 1.27 g/cm³, filament 65 zł/kg, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy <45° mm² | Czas | Gramy | Koszt zł | Material | Pasma 0-1/1-30/30-44.9° |
|---|---|---|---|---|---|---|---|---|---|---|
| kolek_stalowy | tak | kupna | 60.0×4.0×4.0 | 0.8 | – | – | – | – | STAL_KOLKI | – |
| korbka | tak | tak | 60.0×61.0×16.0 | 15.4 | 7 | 0 h 48 min | 10.5 | 0.69 | PETG | 0/2/5 |
| lacznik_walu | tak | tak | 16.0×16.0×48.5 | 4.8 | 1 | 0 h 53 min | 5.9 | 0.38 | PETG | 1/0/0 |
| podpora_lozyskowa | tak | tak | 22.0×64.0×57.5 | 28.4 | 0 | 1 h 12 min | 15.3 | 1.00 | PETG | 0/0/0 |
| test_szesciokat_i_kolek | tak | tak | 88.0×34.0×12.0 | 33.2 | 0 | 1 h 31 min | 16.7 | 1.09 | PETG | 0/0/0 |

**Razem czesci (bez probek i kupnych):** 48.5 cm³ bryly, 32 g, 2 h 53 min druku (jedna po drugiej), filament 2.06 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- korbka: 7 mm2 nawisow < 45 st (pasma 0-1/1-30/30-44.9: 0/2/5). Sprawdz w slicerze, czy to tylko male otwory/mostki.
- Czesci kupne pominiete w druku i sumach filamentu: kolek_stalowy (STAL_KOLKI).

## Wnioski

### Nawisy i drukowalność
- `podpora_lozyskowa` i próbka `test_szesciokat_i_kolek`: `0 mm²` nawisów (`0/0/0`). **[dane]**
- `lacznik_walu`: `1 mm²` w paśmie `0-1°` (wierzchołek stożkowego zakończenia gniazda `0.4 mm`), pomijalne, bez podpór. **[dane]**
- `korbka`: `7 mm²` łącznie (`0 mm²` w `0-1°`, `2 mm²` w `1-30°`, `5 mm²` w `30-44.9°`) w przejściu otworu retencyjnego/kropli — bez podpór. **[dane]**
- Wszystkie części drukowane leżą na `z_min = 0.00 mm`, są szczelne (`szczelny = tak`) i mieszczą się na stole `350×320×325 mm`. **[dane]**

### Fizyka i FEA 3D
- `fizyka.py`: `PLA pionowo (Z)` ma `SF_Z = 1.17 < 2.0` (ryzyko delaminacji); `PETG poziomo (XY)` osiąga `SF_XY = 2.55`; układ rekomendowany `PETG poziomo + kołek stalowy Ø4×60` osiąga `SF_zew = 9.25`, `SF_wew = 2.41` oraz redukuje ugięcie z `1.21 mm` do `0.33 mm`. **[dane]**
- `fea.py` (`korbka.step`, `PETG`, `os_druku = Z`): `max_von_mises = 21.92 MPa` (`p99 = 16.10 MPa`), `max_sigma_zz = 10.32 MPa`, `SF_XY = 2.19 >= 2.0`, `SF_Z = 2.91 >= 2.0`, `zaliczony = true`. **[dane]**

### Koszt i czas
- Zestaw drukowany (`PETG`, `3` części): `48.5 cm³`, `32 g`, `2 h 53 min` (profil ogólny PrusaSlicera), koszt filamentu `2.06 zł`. Część kupna `kolek_stalowy` (`STAL_KOLKI`) pominięta w sumach druku. **[dane]**
- Próbka jednorazowa `test_szesciokat_i_kolek` (`PETG`): `16.7 g`, `1 h 31 min`, `1.09 zł`. **[dane]**

### Rekomendacja
Gotowe do weryfikacji przed drukiem przez Og (`ocena_wydanie: do zatwierdzenia`). Po wydruku próbki `test_szesciokat_i_kolek.stl` należy wpisać zmierzone luzy do `3_polaczenia.md`.
