# Układ wydechowy v1.0-test: instrukcja

Dwa równoległe układy wydechowe (L i P) do silnika V8 v1.3, wizualne. Stół `stol_wydech.3mf` (10 obiektów) jest ułożony pod stół **350 × 320 mm**.

| Część | Szt. | Uwagi |
|---|---|---|
| kolektor_zbiorczy_L, kolektor_zbiorczy_P | po 1 | rura zbiorcza + 4 rury 45° z kołnierzami (druk leży na płaskiej stopie, rury w górę pod 45°, rura zbiorcza jest pełna z gniazdem 14 mm na czop tłumika) |
| tlumik | 2 | druk pionowo, wylot na stole, stożki 45° |
| podpora_rury | 4 | stoją na stopie |
| podpora_tlumika | 2 | stoją na stopie |

PLA, wypełnienie 15%, 3 obrysy, warstwa 0,2 mm. Pełny zestaw 10 sztuk: ok. 322 g i ok. 23,3 h (PrusaSlicer, profil ogólny, jedna część po drugiej; z ocena.py: kolektory 2 × 47,0 g / 3 h 36 min, tłumiki 2 × 72,7 g / 4 h 7 min, podpory rury 4 × 12,2 g / 1 h 10 min, podpory tłumika 2 × 16,8 g / 1 h 37 min). Zapisz realne wartości.

## Składanie
1. Ustaw podpory na stole: pod rurą zbiorczą na x = -60 i x = 60, pod tłumikiem na środku jego korpusu, y = ±117,4 (stąd: oś rury z = 61,6, czyli 85,6 mm nad stołem).
2. Połóż rurę zbiorczą w kołyskach, kołnierze rur 45° dosuń do dolnej zewnętrznej ściany kolektora wydechowego (luz 0,3 mm).
3. Wsuń czop tłumika w koniec rury zbiorczej od strony -X.

## Ryzyka
- Brak mocowań: odwrócenie zestawu rozłączy rury. Czop tłumika (luz 0,2 na promień) może się zsuwać, wydrukuj najpierw końcówkę jako próbkę.
- Nawisy: ocena.py liczy ok. 4250 mm² na kolektor, z tego ok. 700 mm² to ścianki dokładnie 45° (artefakt progu, jak przy bloku V), a ok. 3100–3500 mm² to ścianki pochylone o ≥ 41° od poziomu (rury i kołnierze 45°). Rury zbiorcze są pełne (bez kanału), więc nie ma mostkowania stropu. Zweryfikuj w slicerze, czy trzeba podpór pod rurami 45°.
