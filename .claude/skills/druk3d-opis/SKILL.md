---
name: druk3d-opis
description: Krok 1 procesu druk3d. Zamienia pomysł na produkt z druku 3D w specyfikację (1_opis.md) z wymiarami, założeniami i kryteriami zaliczenia. Użyj, gdy zaczyna się nowy produkt lub trzeba zmienić założenia istniejącego.
---

# Krok 1: Opis

## Wejście
Pomysł albo dokument od człowieka, np. `projekty/<projekt>/zrodlo_*.md`.

## Procedura
1. Projekt: `projekty/<projekt>/`. Jeśli nowy, utwórz katalog i `python3 narzedzia/status.py ustaw <projekt> opis "w pracy"`.
2. Zadaj pytania, zanim napiszesz specyfikację. Zwykle trzeba ustalić:
   - cel produktu i odbiorcę;
   - gabaryty i stół drukarki;
   - materiał;
   - co ma się ruszać;
   - czego nie wolno: klej, podpory, marki;
   - budżet kosztu i czasu.
3. Napisz `1_opis.md` według wzoru poniżej. Każdy wymiar oznacz: **[dane]** (zmierzone lub podane przez człowieka) albo **[założenie]** (do sprawdzenia na wydruku).
4. `python3 narzedzia/status.py ustaw <projekt> opis "gotowy"`, commit.
5. Pokaż streszczenie: cel, kluczowe wymiary, kryteria, otwarte pytania. Nie czekaj na zatwierdzenie, idź do następnego kroku (zasada Oga z 6.12.2026).

## Wzór 1_opis.md
```
# <Produkt> vX.Y: opis
## Cel
## Założenia produktu        (lista; co wolno, czego nie)
## Części i wymiary           (tabela: część | wymiar | [dane]/[założenie])
## Ruch / funkcja             (co z czym współpracuje)
## Kryteria zaliczenia        (checklista, mierzalna)
## Poza zakresem tej wersji
## Otwarte pytania
```

## Nie rób
Nie modeluj w tym kroku.
