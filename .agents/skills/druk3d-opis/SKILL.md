---
name: druk3d-opis
description: Etap 1 procesu druk3d v2. Zamienia pomysł na produkt z druku 3D w specyfikację (1_opis.md) oraz zestaw parametrów liczbowych (spec.json) z oznaczeniem [dane] i [założenie]. Użyj przy starcie nowego projektu lub zmianie wymagań.
---

# Etap 1: Opis (`opis`)

## Wejście
Pomysł, dokument od człowieka (np. `projekty/<projekt>/zrodlo_*.md`) lub wymagania integracji z istniejącym projektem.

## Procedura
1. Utwórz katalog `projekty/<projekt>/` i ustaw stan etapu:
   `python narzedzia/status.py ustaw <projekt> opis "w pracy"`
2. Jeśli cel, odbiorca lub kluczowy wymiar są niejasne, zadaj krótkie pytania przed napisaniem specyfikacji. Ustal:
   - cel produktu i sposób użycia;
   - stół roboczy drukarki (domyślnie `350 × 320 × 325 mm`) i materiały;
   - części ruchome oraz oczekiwane obciążenia robocze (siły, momenty, temperatura);
   - ograniczenia: bez kleju, bez podpór, bez zastrzeżonych marek.
3. Napisz `1_opis.md` (z oznaczeniem każdego faktu jako **[dane]** lub **[założenie]**) oraz `spec.json` z parametrami liczbowymi (wymiary stołu, osi, gabarytów, obciążeń).
4. Zakończ etap:
   `python narzedzia/status.py ustaw <projekt> opis "gotowy"`
   i zrób lokalny commit.
5. Pokaż zwięzłe streszczenie: cel, kluczowe wymiary, mierzalne kryteria zaliczenia i otwarte pytania. Nie czekaj na zatwierdzenie — przejdź do etapu 2 (`druk3d-architektura`).

## Wzór `1_opis.md`
```markdown
# <Produkt> vX.Y: opis
## Cel
## Założenia produktu        (lista; co wolno, czego nie; [dane]/[założenie])
## Części i wymiary           (tabela: część | wymiar | [dane]/[założenie])
## Ruch, obciążenia i funkcja
## Kryteria zaliczenia        (mierzalna checklista, m.in. SF_XY >= 2.0, SF_Z >= 2.0)
## Poza zakresem tej wersji
## Otwarte pytania
```

## Nie rób
Nie generuj modeli 3D w tym etapie.
