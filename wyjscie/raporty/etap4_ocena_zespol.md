# Etap 4 — Zbiorcza ocena zespołu V8 + skrzynia biegów + układ wydechowy

- **Projekt:** `v8-skrzynia-wydech` (stół `350 × 320 × 325 mm`)
- **Części drukowane:** **98 pozycji (214 szt.)**, wszystkie szczelne: **98/98**
- **Części kupne (`STAL_KOLKI`):** **19 pozycji (142 szt.)** (kołki, pręty, sprężynki, wkręty M3)
- **Metoda wyliczenia masy i kosztu:** szybka estymacja: cache `4_ocena.md` (87 części, przeskalowane gęstością docelowego materiału) + objętość×gęstość×0.55 (11 części zmodyfikowanych w Etapie 2–3)
- **Status kalibracji luzów:** `CLR_P=do_kalibracji`, `CLR_PIN=do_kalibracji`, `PRESS=do_kalibracji`, `CLR_J=do_kalibracji`, `CLR_HEX=do_kalibracji`, `BACKLASH=do_kalibracji`

## Podsumowanie per materiał

| Materiał | Gęstość [g/cm³] | Cena [zł/kg] | Pozycje | Sztuki | Objętość bryły [cm³] | Szac. masa [g] | Szac. koszt [zł] | Szczelne | Z uwagami nawisów (>5 mm²) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `PLA` | 1.24 | 55 | 34 | 54 | 3597.4 | 1917.5 | 105.46 | 34/34 | 13 |
| `PETG` | 1.27 | 65 | 40 | 114 | 1301.5 | 753.0 | 48.94 | 40/40 | 18 |
| `PA12` | 1.02 | 180 | 18 | 35 | 179.9 | 100.5 | 18.09 | 18/18 | 2 |
| `TPU-95A` | 1.21 | 130 | 6 | 11 | 16.7 | 19.3 | 2.51 | 6/6 | 1 |
| **RAZEM (drukowane)** | – | – | **98** | **214** | **5095.5** | **2790.3** | **175.00** | **98/98** | **34** |
| `STAL_KOLKI` (kupne) | 7.85 | – | 19 | 142 | – | – | – | kupne | – |

> Koszt obejmuje wyłącznie filament dla 214 drukowanych części. Nie obejmuje stalowych kołków/prętów, wkrętów M3, energii ani wydruków próbnych.

## Podsumowanie per podzespół

| Podzespół | Pozycje | Sztuki | Objętość bryły [cm³] | Szac. masa [g] | Szac. koszt [zł] |
|---|---:|---:|---:|---:|---:|
| Silnik core | 49 | 139 | 3401.1 | 1964.7 | 118.06 |
| Osprzęt | 18 | 34 | 202.4 | 127.9 | 8.71 |
| Skrzynia biegów | 25 | 27 | 545.2 | 287.2 | 25.65 |
| Układ wydechowy | 6 | 14 | 946.8 | 410.5 | 22.58 |

## Diagnostyka nawisów (<45°, 3 pasma: 0–1° / 1–30° / 30–44.9°)

Łącznie **34** z 98 pozycji drukowanych ma sumaryczną powierzchnię nawisów `<45°` powyżej `5 mm²` (w tym **19** pozycji z płaskim sufitem `0–1° > 5 mm²`). Poniżej największe pozycje:

| Część | Wersja | Materiał | Nawisy <45° [mm²] | Pasmo 0–1° | Pasmo 1–30° | Pasmo 30–44.9° |
|---|---|---|---:|---:|---:|---:|
| `waz_dolny` | v1.13 | `PLA` | 252.0 | 252.0 | 0.0 | 0.0 |
| `sk_kolo_posrednie` | skrzynia v0.2 | `PA12` | 226.0 | 226.0 | 0.0 | 0.0 |
| `dzwon` | v1.2 | `PLA` | 239.5 | 186.2 | 40.0 | 13.3 |
| `rozrusznik` | v1.9 | `PLA` | 146.3 | 146.3 | 0.0 | 0.0 |
| `chlodnica` | v1.4 | `PLA` | 130.7 | 130.7 | 0.0 | 0.0 |
| `kolektor_wydechowy` | v1.3 | `PLA` | 130.3 | 130.3 | 0.0 | 0.0 |
| `tlok` | v1.0 | `PETG` | 178.9 | 107.9 | 53.3 | 17.7 |
| `tlumik` | wydech v1.4 | `PLA` | 132.9 | 78.0 | 41.3 | 13.6 |
| `tuleja_wejsciowa` | v1.5 | `PETG` | 63.4 | 63.4 | 0.0 | 0.0 |
| `lacznik` | v1.0 | `PETG` | 58.2 | 58.2 | 0.0 | 0.0 |
| `blok_V_czolo` | v1.5 | `PLA` | 833.7 | 49.9 | 192.3 | 591.5 |
| `blok_V` | v1.0 | `PLA` | 792.9 | 49.9 | 161.7 | 581.3 |
| `kolo_zamachowe` | v1.2 | `PA12` | 49.9 | 49.9 | 0.0 | 0.0 |
| `odpowietrzenie` | v1.8 | `PLA` | 47.0 | 47.0 | 0.0 | 0.0 |
| `swieca` | v1.7 | `PLA` | 25.7 | 25.7 | 0.0 | 0.0 |

## Instrukcja 1-komendowej kalibracji po wydruku próbek

Po wydrukowaniu zestawu próbek z sekcji `## Próbki jednorazowe` w `LISTA_CZESCI.md` i wyborze najlepiej pasujących luzów na docelowej drukarce:

1. Sprawdź aktualne wartości robocze i zakresy próbek:
   ```bash
   python narzedzia/kalibruj.py pokaz
   ```
2. Podgląd zmian na sucho (`--dry-run`, bez zapisu do `interfejsy.json`):
   ```bash
   python narzedzia/kalibruj.py ustaw --clr-p 0.30 --clr-pin 0.30 --press 0.00 --clr-j 0.30 --clr-hex 0.20 --clr-hex-skrzynia 0.40 --backlash 0.30 --drukarka "TwojaDrukarka" --status skalibrowany --dry-run
   ```
3. Zapis skalibrowanych luzów do `interfejsy.json` (jedna komenda — automatycznie synchronizuje `tolerancje_bazowe_mm`, `przekladnie` oraz wszystkie `porty[]` i waliduje kontrakt):
   ```bash
   python narzedzia/kalibruj.py ustaw --clr-p <CLR_P> --clr-pin <CLR_PIN> --press <PRESS> --clr-j <CLR_J> --clr-hex <CLR_HEX> --clr-hex-skrzynia <AF13> --backlash <BACKLASH> --drukarka "<DRUKARKA>" --status skalibrowany
   ```
4. Regeneracja zbiorczego manifestu i oceny (z opcjonalnym dokładnym cięciem `--z-slicerem`) oraz weryfikacja kontraktu i testów:
   ```bash
   python narzedzia/kalibruj.py buduj && python narzedzia/kontrakt.py sprawdz . && pytest tests -v
   ```

Wizualizacja podsumowania materiałów: `wyjscie/podglad/etap4_podsumowanie_materialow.png`.
