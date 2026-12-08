# druk3d

Proces dla produktów z druku 3D (Hexasphere). Proces v2 ma 7 etapów (opis, architektura, materiał i fizyka, model, połączenia, weryfikacja, ocena i wydanie), zasady w `AGENTS.md`. Starsze projekty używają 5 kroków v1 (poniżej). Od 6.12.2026 jedyną bramką jest weryfikacja przez Og przed drukiem (wydanie); kroki pośrednie nie mają zatwierdzeń.

```
1 opis  ->  2 model 3D  ->  3 połączenia  ->  4 ocena  ->  5 wydanie
                                                              ^ Og
```

| Krok | Skill | Wynik |
|---|---|---|
| 1 | `druk3d-opis` | `1_opis.md`: cel, wymiary [dane]/[założenie], kryteria |
| 2 | `druk3d-model` | `model/generuj.py`, STL do druku, sprawdzenie ruchu, podglądy |
| 3 | `druk3d-polaczenia` | kołki, gwinty, zatrzaski, luzy, próbki `test_*`, `3_polaczenia.md` |
| 4 | `druk3d-ocena` | `4_ocena.md`: szczelność, stół, nawisy, kolizje, czas, gramy, koszt |
| 5 | `druk3d-wydanie` | `wydania/vX.Y/`: STL, 3MF, instrukcja, ZIP, tag git |

## Jak działają bramki (v1; v2 analogicznie, bramka `ocena_wydanie`)
- Stan każdego projektu jest w `projekty/<projekt>/status.md`. Pokazuje go `python3 narzedzia/status.py pokaz <projekt>`.
- Kroki 1-4 kończą się stanem `gotowy`, bez zatwierdzeń. Zatwierdza tylko wydanie.
- Zatwierdzenie zapisuje się dopiero po Twoim „zatwierdzam” w rozmowie, z datą i podpisem. Historia zostaje w pliku i w git.
- Zmiana albo odrzucenie wcześniejszego kroku cofa zatwierdzenia późniejszych.

To jest umowa w instrukcjach dla Claude oraz zapis w git, nie zabezpieczenie techniczne. Każdy, kto ma dostęp do repo, może ręcznie zmienić plik. Historia git pokaże, kto to zrobił.

## Start
```
bash narzedzia/przygotuj.sh                  # forma-3d 0.4.5 + sprawdzenie PrusaSlicera
python3 narzedzia/status.py pokaz silnik
```
Potem w Claude Code napisz np. „kontynuuj silnik”. Claude sprawdzi status i użyje skilla dla następnego kroku.

## Narzędzia
- **forma-3d 0.4.5** (GPL-3, github.com/wrong-nebula/forma): modelowanie skryptem, eksport STL/STEP/GLB, podglądy. Licencja dotyczy programu, nie wygenerowanych modeli.
- **PrusaSlicer**: czas druku, gramy, 3MF ze stołem. Profil ogólny, więc czasy na drukarkach Hexasphere będą inne.
- `narzedzia/ocena.py`: kontrola STL i koszt/czas.

## Projekty
| Projekt | Stan (8.12.2026) |
|---|---|
| `silnik` | v0.1-test (1 cylinder) zatwierdzone |
| `silnik-v02`..`silnik-v16`, `silnik-skrzynia`, `silnik-wydech` | wydania zatwierdzone przez Og (silnik v0.2-v1.6, skrzynia v0.2, wydech v1.4) |
| `silnik-v17`..`silnik-v113` | wydania v1.7-v1.13 zatwierdzone przez Og 8.12 |
| `wzorzec-korbka` | v2, zatwierdzone 8.12 |
| zespół V8 + skrzynia + wydech | `LISTA_CZESCI.md`: 98 poz. / 214 szt., ok. 2,79 kg, luzy do kalibracji (brak wydruków) |
