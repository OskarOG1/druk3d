# Wzorzec-korbka v0.1: dobór materiałów i fizyka

## Problem wyjściowy (pułapka osi Z w `silnik` v1.6–v1.13)
W poprzednich wersjach korbka była drukowana **pionowo** (oś rączki równoległa do osi druku `Z`) z materiału `PLA`. Przy zginaniu rączki siłą ręki (`F = 40 N`, `L = 45 mm`, `M = 1800 Nmm`), maksymalne naprężenia rozciągające działają **prostopadle do warstw** (`sigma_z_MPa`), gdzie `PLA` osiąga tylko `22.0 MPa` i pęka krucho (`wydluzenie_zer_pct = 3%`, `kruchy = true`).

## Przekrój rączki i dane wejściowe
- Średnica zewnętrzna rączki: `d_zew = 10.0 mm`, otwór pod kołek stalowy: `d_wew = 4.0 mm`. **[dane]**
- Wskaźnik wytrzymałości na zginanie przekroju pierścieniowego:
  $$W = \frac{\pi (10^4 - 4^4)}{32 \cdot 10} = 95.66\text{ mm}^3, \quad I = 478.31\text{ mm}^4$$
- Obciążenie robocze: `F = 40 N` na końcu rączki (`L = 45 mm`, `M = 1800 Nmm`). **[założenie]**
- Naprężenie nominalne jednorodnej rączki z otworem `Ø4`:
  $$\sigma_{\text{nom}} = \frac{1800}{95.66} = 18.82\text{ MPa}$$

## Porównanie wariantów (analityka `narzedzia/fizyka.py`)

| Konfiguracja | Orientacja druku | `sigma_dop` [MPa] | `sigma_max` [MPa] | `SF_XY` | `SF_Z` | Ugięcie [mm] | Ocena |
|---|---|---|---|---|---|---|---|
| `PLA` pionowo (`Z`) | oś rączki = `Z` | `22.0` (`sigma_z`) | `18.82` | `2.92` | **`1.17`** | `1.06` | **ODRZUCENIE** (`SF_Z < 2.0`, pułapka osi Z) |
| `PLA` poziomo (`XY`) | oś rączki = `X` | `55.0` (`sigma_xy`) | `18.82` | `2.92` | bezpieczne* | `0.79` | Warunkowo OK, ale `PLA` kruche (`pelzanie=4`, `HDT=52°C`, ryzyko pęknięcia przy wcisku) |
| `PETG` poziomo (`XY`) | oś rączki = `X` | `48.0` (`sigma_xy`) | `18.82` | **`2.55`** | bezpieczne* | `1.21` | **SPEŁNIA** (`SF >= 2.0`, ciągłe `15%`, niekruche) |
| **`PETG` poziomo + kołek stalowy `Ø4×60`** (`STAL_KOLKI`) | oś rączki = `X` | `48.0` (PETG) / `500.0` (stal) | **`5.19`** (PETG) / **`207.5`** (stal) | **`9.25`** | **`2.41`** (stal) | **`0.33`** | **REKOMENDOWANE** (`zginanie_kompozyt`, 3.6× mniejsze ugięcie) |

*\* Wyniki 3D FEA (`narzedzia/fea.py`, `gmsh` + `scikit-fem`, 2254 węzłów / 7761 Tet4 na `korbka.step`):*
- **`PETG` poziomo (`os_druku = Z`):** `max_von_mises = 21.92 MPa` (`p99 = 16.10 MPa`), `max_sigma_zz = 10.32 MPa`, `ugiecie = 1.609 mm`, **$SF_{XY} = 2.19 \ge 2.0$**, **$SF_Z = 2.91 \ge 2.0$**, `zaliczony = true`. **[dane]**
- **`PLA` pionowo (`os_druku = X` dla porównania):** `max_von_mises = 22.14 MPa`, `max_sigma_zz = 26.69 MPa` (2.6× większe naprężenie międzywarstwowe), **$SF_Z = 0.82 < 2.0$**, `zaliczony = false`. **[dane]**

## Pozostałe węzły obciążone
1. **Skręcanie czopa `lacznik_walu` (`Ø10.0 mm`, `M_t = 1800 Nmm`, druk pionowy `Z`):**
   - $W_o = \frac{\pi \cdot 10^3}{16} = 196.35\text{ mm}^3 \Rightarrow \tau = \frac{1800}{196.35} = 9.17\text{ MPa}$.
   - Dla `PETG` w osi `Z` (`tau_z_MPa = 21.0 MPa`): **$SF_{\text{skr}} = 21.0 / 9.17 = 2.29 \ge 2.0$**. **[dane]**
2. **Docisk w gnieździe kołka / otworze retencyjnym i łożysku `podpora_lozyskowa` (`Ø10.3 × 16 mm`):**
   - Powierzchnia rzutowana łożyska: `10.0 × 16.0 = 160 mm²`, nacisk $p = 40 / 160 = 0.25\text{ MPa}$ (`SF >> 10`). **[dane]**
3. **Pełzanie i temperatura (`25 °C`, obciążenie chwilowe przy kręceniu):**
   - Dla `PETG` (`HDT = 70 °C`, `pelzanie = 2`): `ok_termicznie = true`, ryzyko pełzania `"niskie"`. **[dane]**

## Wyzwalacze dla kolejnych etapów
- `wymaga_wkladki_stalowej = true`: kołek `Ø4 × 60 mm` (`STAL_KOLKI`) pozostaje obowiązkowy w specyfikacji jako wzmocnienie i redukcja ugięcia. **[dane]**
- `wymaga_fea = true`: korbka `korbka.step` (bez uwzględniania wkładki w jednorodnej siatce, czyli przypadek bardziej konserwatywny) podlega pełnej weryfikacji MES 3D (`fea.py`) w etapie 6, aby potwierdzić `SF_XY >= 2.0` i `SF_Z >= 2.0` w samej strukturze drukowanej. **[dane]**
- **Zalecane parametry druku (`PETG`):** orientacja pozioma dla `korbka`, min. **4 obrysy** (perimeters) i **25% wypełnienia** (gyroid), warstwa `0.2 mm`. **[dane]**
