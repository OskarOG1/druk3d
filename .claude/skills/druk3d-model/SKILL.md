---
name: druk3d-model
description: Krok 2 procesu druk3d. Buduje parametryczny model 3D w forma-3d na podstawie zatwierdzonego 1_opis.md, z częściami ustawionymi do druku bez podpór, sprawdzeniem ruchu i podglądami, a potem prosi Oga o zatwierdzenie. Użyj po zatwierdzeniu opisu albo gdy trzeba zmienić geometrię.
---

# Krok 2: Model 3D

## Warunek
`python3 narzedzia/status.py sprawdz <projekt> model` musi dać `OK`.

## Narzędzia
- `bash narzedzia/przygotuj.sh` (forma-3d 0.4.5 w `.narzedzia/forma`).
- Język: `.narzedzia/forma/package/SKILL.md` oraz `node .narzedzia/forma/package/bin/forma.mjs spec`.
- Wzór generatora: `projekty/silnik/model/generuj.py`.

## Procedura
1. `status.py ustaw <projekt> model "w pracy"`.
2. Napisz `model/generuj.py`:
   - parametry na górze;
   - każda część jako funkcja zwracająca skrypt Forma-Pipe;
   - `units("mm")`;
   - eksport STL do `wyjscie/stl/`.
3. Każda część leży na stole (z=0) w orientacji do druku. Zasady:
   - bez podpór: nawisy do 45°, mostki do ok. 20 mm;
   - otwory precyzyjne pionowo;
   - wszystko mieści się na stole z `1_opis.md`.
4. Wszystkie bryły muszą mieć `WT=ok NM=0`. Uruchamiaj z `--strict`.
5. Jeśli części się ruszają, napisz `model/sprawdz.py`: pełny cykl ruchu i `clearance()` dla każdej pary, która nie powinna się stykać. Wynik nie może mieć `INTERSECTING`.
6. Połączenia w tym kroku są tylko miejscami na otwory. Szczegóły to krok 3.
7. Podglądy w `wyjscie/podglad/`:
   - złożenie (`--view iso` i `quad`);
   - przy ruchu animacja GIF;
   - stół z częściami.

   Obejrzyj je (Read) przed pokazaniem.
8. `status.py ustaw <projekt> model "do zatwierdzenia"`, commit.
9. Pokaż:
   - podglądy;
   - tabelę części (wymiary, objętość);
   - wynik sprawdzenia ruchu;
   - co odbiega od opisu i dlaczego.

   Zapytaj: „Zatwierdzasz model?”.
10. Po wyraźnym „zatwierdzam” od Oga: `status.py zatwierdz <projekt> model --kto Og`, a potem commit.

## Pułapki forma-3d (sprawdzone)
- Sumy brył ze wspólnymi lub pokrywającymi się ścianami (np. dwa walce R19) dają `NM>0`. Lepiej użyć jednego `loft` albo nakładki 0,02.
- `cut()` kończący się wewnątrz ścianki zostawia półkę. Przy druku do góry nogami ta półka wisi w powietrzu. Lepiej dać fazę (`cone`).
- `load()` jest wyłączone. Stół składa się ze skryptów części.
- `rot()` obraca wokół początku układu, prawoskrętnie, w stopniach.
