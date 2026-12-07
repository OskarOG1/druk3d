---
name: druk3d-ocena-wydanie
description: Etap 7 procesu druk3d v2 (jedyna bramka Oga przed drukiem). Generuje ocenę drukowalności i kosztów (ocena.py -> 4_ocena.md), zbiorczy BOM (LISTA_CZESCI.md), sprawdza kontraktem i układa stoły 3MF. Wymaga wyraźnego zatwierdzenia Oga przed wydaniem do druku.
---

# Etap 7: Ocena i wydanie (`ocena_wydanie`)

## Warunek
`python narzedzia/status.py sprawdz <projekt> ocena_wydanie` zwraca `OK`.

## Procedura
1. `python narzedzia/status.py ustaw <projekt> ocena_wydanie "w pracy"`
2. Wygeneruj model produkcyjny na czysto:
   `python projekty/<projekt>/model/generuj.py --tryb produkcyjny`
3. Uruchom ocenę drukowalności i kosztów (czytającą materiały i flagi `"kupna"` z `wyjscie/manifest.json`):
   `python narzedzia/ocena.py <projekt> --stol 350x320x325 --wypelnienie 15`
   - Sprawdź w `4_ocena.md` szczelność, `z_min == 0`, zmieszczenie na stole, 3 pasma nawisów (`0-1°`, `1-30°`, `30-44.9°`) oraz brak błędów PrusaSlicera (jeśli PrusaSlicer nie jest dostępny, narzędzie wpisuje jawną informację w `## Uwagi`).
   - Dopisz sekcję `## Wnioski`: ocena nawisów, spełnienie kryteriów z `1_opis.md`, podsumowanie kosztów i rekomendacja.
4. Przygotuj lub zaktualizuj `projekty/<projekt>/LISTA_CZESCI.md` ze wszystkimi częściami drukowanymi i kupnymi (kolumny zgodne z `narzedzia/kontrakt.py`: `Część | Szt. | Wersja | Moduł | Materiał | Wymiary mm | Uwagi`) i sprawdź całość:
   `python narzedzia/kontrakt.py sprawdz <projekt>`
5. Jeśli dostępny jest PrusaSlicer, złóż stoły `.3mf` do `projekty/<projekt>/wydania/<wersja>/`:
   `python narzedzia/stol3mf.py --stol 350x320 -o projekty/<projekt>/wydania/<wersja>/stol_czesci.3mf projekty/<projekt>/wyjscie/stl/*.stl`
   Dołącz `INSTRUKCJA.md`, `ZMIANY.md`, `LISTA_CZESCI.md`, `podglad/`, `step/` oraz spakuj paczkę wydania.
6. **Jedyna bramka zatwierdzenia (Og przed drukiem):**
   - `python narzedzia/status.py ustaw <projekt> ocena_wydanie "do zatwierdzenia"`
   - Zrób lokalny commit.
   - Pokaż Ogu: podglądy z `wyjscie/podglad/`, mapę FEA, `4_ocena.md`, `LISTA_CZESCI.md`, otwarte założenia/ryzyka i zapytaj wprost:
     **„Weryfikujesz wydanie `<wersja>` przed drukiem?”**
7. **Tylko** po wyraźnym „zatwierdzam” od Oga w tej rozmowie:
   - `python narzedzia/status.py zatwierdz <projekt> ocena_wydanie --kto Og`
   - lokalny commit i `git tag <projekt>-<wersja>` (bez `git push` bez zgody użytkownika).
