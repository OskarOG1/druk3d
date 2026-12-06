---
name: druk3d-wydanie
description: Krok 5 procesu druk3d. Po gotowej ocenie składa wersję do druku: STL, 3MF z ułożonym stołem, listę części, instrukcję składania i podglądy w wydania/vX.Y. Prosi Oga o końcowe zatwierdzenie i oznacza wersję tagiem git. Użyj, gdy produkt ma iść do druku lub sprzedaży testowej.
---

# Krok 5: Wydanie

## Warunek
`python3 narzedzia/status.py sprawdz <projekt> wydanie` musi dać `OK`.

## Procedura
1. `status.py ustaw <projekt> wydanie "w pracy"`. Zapytaj o numer wersji, np. `v0.1`.
2. Wygeneruj części od nowa i sprawdź, że `4_ocena.md` dotyczy tych samych plików. Porównaj objętości. Jeśli są różnice, wróć do kroku 4.
3. Utwórz `projekty/<projekt>/wydania/<wersja>/` i włóż do niego:
   - `stl/`: części bez próbek;
   - `probki/`: `test_*.stl`;
   - `stol_czesci.3mf` i `stol_probki.3mf`: części ułożone na stole z `1_opis.md`, ze sprawdzeniem:
     ```
     python3 narzedzia/stol3mf.py --stol 350x320 -o stol_czesci.3mf stl/*.stl
     ```
     Narzędzie odczytuje gotowy 3MF i kończy się błędem, jeśli coś leży poza stołem albo na siebie nachodzi.
     **Nie używaj** samego `prusa-slicer --export-3mf --merge`. 5.12.2026 położył wszystkie części poza stołem.
   - `podglad/`: złożenie, animacja, stół;
   - `INSTRUKCJA.md`: lista części (drukowane i kupne, z normą i ilością), kolejność składania z `3_polaczenia.md`, ustawienia druku (materiał, wypełnienie, bez podpór), czas i gramy z `4_ocena.md`;
   - `ZMIANY.md`: co nowego względem poprzedniej wersji.
4. Spakuj do `<projekt>_<wersja>.zip` w tym samym katalogu.
5. `status.py ustaw <projekt> wydanie "do zatwierdzenia"`, commit. Wyślij ZIP i podglądy człowiekowi. To jest jedyna weryfikacja przez Oga, przed drukiem. Zapytaj: „Weryfikujesz wydanie <wersja> przed drukiem?”.
6. Po wyraźnym „zatwierdzam” od Oga:
   - `status.py zatwierdz <projekt> wydanie --kto Og`;
   - commit;
   - `git tag <projekt>-<wersja>`.

   Tag wypchnij tylko, jeśli człowiek o to poprosi.
