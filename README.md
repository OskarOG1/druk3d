# druk3d

Proces dla produktów z druku 3D (Hexasphere). Ma 5 kroków, a każdy kończy się zatwierdzeniem przez człowieka.

```
1 opis  ->  2 model 3D  ->  3 połączenia  ->  4 ocena  ->  5 wydanie
   ^ Og       ^ Og              ^ Og              ^ Og        ^ Og
```

| Krok | Skill | Wynik |
|---|---|---|
| 1 | `druk3d-opis` | `1_opis.md`: cel, wymiary [dane]/[założenie], kryteria |
| 2 | `druk3d-model` | `model/generuj.py`, STL do druku, sprawdzenie ruchu, podglądy |
| 3 | `druk3d-polaczenia` | kołki, gwinty, zatrzaski, luzy, próbki `test_*`, `3_polaczenia.md` |
| 4 | `druk3d-ocena` | `4_ocena.md`: szczelność, stół, nawisy, kolizje, czas, gramy, koszt |
| 5 | `druk3d-wydanie` | `wydania/vX.Y/`: STL, 3MF, instrukcja, ZIP, tag git |

## Jak działają bramki
- Stan każdego projektu jest w `projekty/<projekt>/status.md`. Pokazuje go `python3 narzedzia/status.py pokaz <projekt>`.
- Krok nie wystartuje, jeśli poprzednie nie są zatwierdzone (`status.py sprawdz`).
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

## Struktura repo
```
projekty/            aktywny łańcuch wersji: silnik-v10 (V8) ... v113, silnik-skrzynia, silnik-wydech, wzorzec-korbka
archiwum/projekty/   stare prototypy zastąpione przez V8: silnik (v0.1), silnik-v02 (głowica), silnik-v03 (V2), silnik-v04 (V4)
narzedzia/           status.py, kalibruj.py, ocena.py, fea.py, ...
tests/               pytest (`python3 -m pytest -q`)
przeglad/            skrypty i raport przeglądu całości
wyjscie/             zbiorczy manifest i raporty zespołu
interfejsy.json, LISTA_CZESCI.md, obciazenia_zespol.json   dane zespołu
```
Archiwum nie jest usunięte: generatory V8 (silnik-v10, v11) importują `archiwum/projekty/silnik-v04`, a skrzynia `archiwum/projekty/silnik`. `status.py` szuka projektu w obu katalogach.

## Projekty
Aktualny zespół: silnik V8 v1.13 + skrzynia v0.2 + wydech v1.4 (patrz `LISTA_CZESCI.md`). Próbki luzów v0.1–v0.3 leżą w `archiwum/projekty/`.
