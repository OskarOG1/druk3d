# Układ wydechowy v1.0-test: instrukcja

Dwa równoległe układy wydechowe (L i P) do silnika V8 v1.3, wizualne. Stół `stol_wydech.3mf` (10 obiektów) jest ułożony pod stół **350 × 320 mm**.

| Część | Szt. | Uwagi |
|---|---|---|
| kolektor_zbiorczy_L, kolektor_zbiorczy_P | po 1 | rura zbiorcza + 4 rury 45° z kołnierzami (druk leży, rury w górę, nawis 45°) |
| tlumik | 2 | druk pionowo, wylot na stole, stożki 45° |
| podpora_rury | 4 | stoją na stopie |
| podpora_tlumika | 2 | stoją na stopie |

PLA, wypełnienie 15%, 3 obrysy, warstwa 0,2 mm. Ok. 210 g i ok. 16,5 h (profil ogólny PrusaSlicera, jedna część po drugiej). Zapisz realne wartości.

## Składanie
1. Ustaw podpory na stole: pod rurą zbiorczą na x = -60 i x = 60, pod tłumikiem na środku jego korpusu, y = ±117,4 (stąd: oś rury z = 61,6, czyli 85,6 mm nad stołem).
2. Połóż rurę zbiorczą w kołyskach, kołnierze rur 45° dosuń do dolnej zewnętrznej ściany kolektora wydechowego (luz 0,3 mm).
3. Wsuń czop tłumika w koniec rury zbiorczej od strony -X.

## Ryzyka
- Brak mocowań: odwrócenie zestawu rozłączy rury. Czop tłumika (luz 0,2 na promień) może się zsuwać, wydrukuj najpierw końcówkę jako próbkę.
- Wnętrze rury zbiorczej (O18) ma 18 mm stropu bez podpór, może się lekko obwisnąć; wizualnie bez znaczenia.
