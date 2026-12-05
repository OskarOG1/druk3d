---
name: druk3d-polaczenia
description: Krok 3 procesu druk3d. Projektuje połączenia w modelu (gwinty, kołki stalowe, zatrzaski, sześciokąty, pasowania) i próbki luzów do wydruku, opisuje je w 3_polaczenia.md, a potem prosi Oga o zatwierdzenie. Użyj po zatwierdzeniu modelu albo po wydruku próbek, gdy trzeba wpisać zmierzone luzy.
---

# Krok 3: Połączenia i pasowania

## Warunek
`python3 narzedzia/status.py sprawdz <projekt> polaczenia` musi dać `OK`.

## Procedura
1. `status.py ustaw <projekt> polaczenia "w pracy"`.
2. Wypisz każde połączenie: części, rodzaj, czy rozbieralne, co przenosi (obrót, docisk, ustalenie).
3. Dobierz rozwiązanie z tabeli. Wartości to **[założenie]**, dopóki próbka ich nie potwierdzi.

| Rodzaj | Kiedy | Wartości startowe (PLA, dysza 0,4) |
|---|---|---|
| Kołek stalowy obrotowy | sworznie, osie | otwór = Ø + 0,2 / 0,3 / 0,4 |
| Kołek stalowy na wcisk | ustalenie, sworzeń w części | otwór = Ø − 0,1 / 0,0 |
| Czop drukowany w łożysku | wały | otwór = Ø + 0,2 / 0,3 / 0,4 |
| Sześciokąt (przeniesienie momentu) | korbka, koła | gniazdo = rozstaw + 0,1 / 0,2 / 0,3 |
| Gwint drukowany | rozbieralne, rzadko | `thread()` w forma, skok ≥ 1,5 mm, luz 0,3–0,4 na promieniu, pionowo |
| Wkładka gwintowana / śruba | często rozbierane | otwór pod wkładkę wg producenta |
| Zatrzask | szybki montaż | wysięgnik ≥ 10× grubość, podcięcie 0,5–1 mm, PETG > PLA |

4. Wprowadź połączenia do `model/generuj.py` jako parametry (np. `CLR_PIN`, `PRESS`).
5. Do każdego nowego pasowania dodaj próbkę `test_*`: mała, szybka, z wygrawerowaną wartością luzu.
6. Napisz `3_polaczenia.md` z dwiema tabelami:
   - połączenia: część | rodzaj | wymiar | luz | [dane]/[założenie];
   - lista części kupnych: element | norma | ilość.

   Dodaj kolejność składania.
7. Ponownie uruchom `generuj.py` i `sprawdz.py`. Wszystko musi mieć `WT=ok` i nie może być kolizji.
8. Gdy człowiek wydrukuje próbki, wpisz zmierzone wyniki do `3_polaczenia.md` jako **[dane]**, z datą i drukarką, i zaktualizuj parametry.
9. `status.py ustaw <projekt> polaczenia "do zatwierdzenia"`, commit. Pokaż obie tabele i próbki. Zapytaj: „Zatwierdzasz połączenia?”.
10. Po wyraźnym „zatwierdzam” od Oga: `status.py zatwierdz <projekt> polaczenia --kto Og`, a potem commit.
