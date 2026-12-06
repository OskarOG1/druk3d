# Układ wydechowy V8 (v1.3): opis

Osobny projekt, nie zmienia plików silnika ani skrzyni. Cel Og (6.12.2026): wątek silnika robi mocowania i chłodzenie, ten wątek rury wydechowe. Wątek silnika: kolektory wydechowe są w v1.3, rury podłączamy do ich wylotów. **[dane z repo, nic nie wydrukowano]**

## Rozwiązanie (dwa równoległe układy, jak „dual exhaust” w klasycznym V8)
- 2 × `kolektor_zbiorczy` (L, P): rura zbiorcza O24/O18 równoległa do wału + 4 rury O16/O10 pod 45° z kołnierzami O24, które opierają się o dolną zewnętrzną ścianę kolektora wydechowego z luzem 0,3 mm (kolektory v1.3 są pełne, więc rury są tylko wizualne, bez przepływu).
- 2 × `tlumik` O60 × 124 (stożki 45°, rura wylotowa O24, czop O17,6 wchodzi 11,7 mm w rurę zbiorczą). Wylot w stronę -X (dzwon i skrzynia), ujście na x ≈ -215 (L) i -209 (P), poza płytą skrzyni (x < -223, z 78 do 83).
- 4 × `podpora_rury` (2 na stronę) i 2 × `podpora_tlumika`: stopa 46 mm na stole i kołyska, rura zbiorcza i tłumik leżą w kołyskach (luz 0,2 mm).
- Rury leżą na |y| ≈ 117, poza strefami z wątku silnika: stojak z chłodnicą (x 155–255), alternator, podest/miska, dzwon, sprzęgło i płyta (x -229…-144, y ±45).

## Założenia
- Wylot wydechu wizualny, bez przepływu. Bez mocowań do silnika: kołnierze rur tylko opierają się o kolektor, całość trzyma ciężar i podpory. Odwrócenie zestawu rozłączy rury. **[założenie, jak osprzęt v1.3]**
- Wymiary kolektora wydechowego z bbox sceny v1.3: romb 22,63 mm, środek |y| = 90,51, z = 88,43. **[dane z repo]**
- Luzy pasowań jak w skrzyni i v0.2. **[założenie]**

## Kryteria zaliczenia
- [x] Brak kolizji z całym zespołem (silnik v1.3 + skrzynia 4. bieg, 264 części, 8 kątów korby w 720°).
- [x] Części szczelne, bez dużych nawisów (patrz uwaga o nawisach w `wydania/v1.0-test/INSTRUKCJA.md`), mieszczą się na stole 350 × 320.
- [ ] Wydruk próbek, sprawdzenie luzu czopa tłumika w rurze zbiorczej.

## Poza zakresem
Przepływ spalin, mocowanie kołnierzy do silnika (wymagałoby otworów w kolektorze wydechowym v1.3, którego nie zmieniam), rura wylotowa za tłumikiem do końca podstawy.


## v1.1 (mocowania)
- Zacisk V na zewnętrznej krawędzi kolektora wydechowego (każda rura 45° ma własny), luz 0,3 mm.
- Czop tłumika zabezpieczony kołkiem poprzecznym 4×28 (2 szt., stal), otwory O4 w rurze zbiorczej i w czopie.
