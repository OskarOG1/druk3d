# Wzorzec-korbka v0.1: opis

Źródło wymagań: `c:\Dev\silnik-obsidian\Ryzyka i otwarte sprawy.md` (ryzyko pękania pionowej korbki PLA `v1.6`–`v1.13`) oraz `projekty/silnik/model/generuj.py` (interfejs wału `AX_Z = 46.0 mm`, `HEX = 8.0 mm`, `J = 10.0 mm`, `PIN = 4.0 mm`).

## Cel
Kompletny podzespół napędu ręcznego (**korbka + łącznik wału + łożyskowana podpora + kołek stalowy Ø4×60**) kompatybilny z wyjściem wału projektu `silnik`. Rozwiązuje udokumentowane ryzyko delaminacji międzywarstwowej Z długiej rączki korbki oraz ryzyko zsuwania się korbki z sześciokąta.

## Założenia produktu
- Zestaw bez kleju i bez lutownicy, z mechaniczną retencją osiową (śruba/kołek poprzeczny M3). **[dane]**
- Pełna zgodność interfejsu z wałem silnika (`AX_Z = 46.0 mm`, sześciokąt `8.0 mm`, czop `Ø10.0 mm`). **[dane: `silnik/model/generuj.py`]**
- Stół drukarki `350 × 320 × 325 mm` (Bambu). **[dane]**
- Druk bez podpór: nawisy `< 30°` równe `0 mm²` (lub pomijalne `< 5 mm²`), dzięki poziomemu drukowi korbki, podcięciom `45°` pod rączką i profilom kroplowym `45°` w otworach poziomych. **[dane]**
- Elementy stalowe kupne: kołek walcowy `Ø4 × 60 mm` (ISO 8734) wklejony/wciśnięty w oś rączki korbki oraz śruba dociskowa `M3 × 10` / nakrętka do retencji osiowej. **[dane / założenie pasowania]**
- Obciążenie robocze przy kręceniu ręcznym: siła na końcu rączki `F = 40 N`, ramię `L = 45 mm` (`M = 1800 Nmm`), temperatura pracy `25 °C` (maks. `45 °C` w pomieszczeniu). **[założenie]**

## Części i wymiary

| Część | Wymiar główny | Materiał / Orientacja | Status |
|---|---|---|---|
| `korbka` | piasta `15.0 mm` (sześciokąt `8.2 mm`), ramię `ARM = 45.0 mm`, rączka `Ø10.0 × 45.0 mm` (łącznie `60.0 mm`), otwór osiowy `Ø4.0 mm` | `PETG` / poziomo (`z=0`) | [dane] |
| `lacznik_walu` | długość `48.5 mm`, gniazdo `8.2 mm`, czop `Ø10.0 × 20.0 mm`, trzpień `8.0 × 10.0 mm`, otwór `M3` | `PETG` / pionowo (`z=0`) | [dane] |
| `podpora_lozyskowa` | podstawa `26.5 × 64.0 × 6.0 mm`, oś łożyska `Z = 46.0 mm`, otwór `Ø10.3 mm` | `PETG` / płasko (`z=0`) | [dane] |
| `kolek_stalowy` | `Ø4.0 × 60.0 mm` (ISO 8734), `kupna: true` | `STAL_KOLKI` | [dane] |
| `test_szesciokat_i_kolek` | próbka pasowań `8.1 / 8.2 / 8.3` oraz `Ø3.9 / 4.0 / 4.2 / 4.3` | `PETG` / płasko (`z=0`) | [założenie] |

## Ruch, obciążenia i funkcja
1. `lacznik_walu` odbiera moment obrotowy z wyjścia sześciokątnego `8.0 mm` silnika (`silnik_hex_out`) i przenosi go przez łożysko ślizgowe w `podpora_lozyskowa` (`Ø10.3 mm`, luz `0.3 mm`) na napędzający sześciokąt `8.0 mm` (`lacznik_korbka_hex_out`).
2. `korbka` jest nasunięta na sześciokąt łącznika i zabezpieczona osiowo poprzeczną śrubą `M3`.
3. Podczas kręcenia siłą `40 N` na końcu rączki (`L = 45 mm`, `M = 1800 Nmm`), korbka drukowana poziomo przenosi zginanie wzdłuż włókien XY (`PETG`), a wkładka `Ø4 × 60 mm` usztywnia rączkę i zwiększa zapas bezpieczeństwa kompozytowego.

## Kryteria zaliczenia
- [ ] Wszystkie części drukowane są szczelne, leżą na `z_min == 0.0`, mieszczą się na stole `350 × 320 × 325 mm` i mają nawisy `< 30°` poniżej `5 mm²`.
- [ ] Kontrakt `interfejsy.json` i `LISTA_CZESCI.md` przechodzi `kontrakt.py sprawdz wzorzec-korbka` bez błędów.
- [ ] Brak kolizji w pełnym obrocie `0–360°` pomiędzy `korbka`, `lacznik_walu` i `podpora_lozyskowa`.
- [ ] Analityka `fizyka.py` i analiza 3D `fea.py` na `korbka.step` potwierdzają **$SF_{XY} \ge 2.0$** i **$SF_Z \ge 2.0$** oraz wyraźną przewagę orientacji poziomej PETG + wkładki stalowej nad drukiem pionowym w PLA.
- [ ] Wygenerowane oba tryby (`--tryb lekki` i `--tryb produkcyjny`) wraz z wizualizacjami `wizualizuj.py`.

## Poza zakresem tej wersji
- Zabezpieczenie anty-rewersyjne (zapadka), łożysko kulkowe toczne (w v0.1 łożysko ślizgowe PETG/PETG lub smarowane), rzeczywisty wydruk próbek (do wpisania w `3_polaczenia.md` po teście na drukarce).

## Otwarte pytania
- Jakie rzeczywiste luzy wyjdą na drukarce docelowej (Bambu) dla materiału `PETG` na próbce `test_szesciokat_i_kolek.stl`?
