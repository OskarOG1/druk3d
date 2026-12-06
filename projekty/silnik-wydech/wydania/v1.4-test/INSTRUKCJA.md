# Układ wydechowy v1.4-test: instrukcja

Dwa równoległe układy wydechowe (L i P) do silnika V8 v1.3, wizualne. Stół `stol_wydech.3mf` (14 obiektów) jest ułożony pod stół **350 × 320 mm**.

| Część | Szt. | Uwagi |
|---|---|---|
| kolektor_zbiorczy_L, kolektor_zbiorczy_P | po 1 | rura zbiorcza + 4 rury 45° z kołnierzami (druk leży na płaskiej stopie, rury w górę pod 45°, rura zbiorcza jest pełna z gniazdem 14 mm na czop tłumika) |
| tlumik | 2 | druk pionowo, wylot na stole, stożki 45° |
| podpora_rury | 4 | stoją na stopie |
| podpora_tlumika | 2 | stoją na stopie |
| podpora_stozek | 4 | kołyska o profilu stożka tłumika (luz 0,3), pod przednim i tylnym stożkiem: blokuje tłumik w osi X (1,4 h / 15,9 g szt.) |
| kołek stalowy 4×28 (kupny) | 2 | blokuje czop tłumika w rurze zbiorczej |

PLA, wypełnienie 15%, 3 obrysy, warstwa 0,2 mm. Pełny zestaw 14 sztuk: ok. 411 g i ok. 32,1 h (PrusaSlicer, profil ogólny, jedna część po drugiej; z ocena.py: kolektory 2 × 59,0 g / 5 h 6 min, tłumiki 2 × 73,3 g / 4 h 14 min, podpory rury 4 × 12,2 g / 1 h 10 min, podpory tłumika 2 × 16,8 g / 1 h 37 min). Zapisz realne wartości.

## Składanie
1. Ustaw podpory na stole: pod rurą zbiorczą na x = -60 i x = 60, pod tłumikiem na środku jego korpusu, y = ±117,4 (stąd: oś rury z = 61,6, czyli 85,6 mm nad stołem).
2. Połóż rurę zbiorczą w kołyskach, zaciski V rur 45° nasuń na zewnętrzne krawędzie kolektora wydechowego (luz 0,3 mm; zacisk obejmuje obie zewnętrzne ściany).
3. Wsuń czop tłumika w koniec rury zbiorczej od strony -X, wsuń kołek 4×28 pionowo przez otwór w rurze i czopie (luz 0,1 mm).

## Ryzyka
- Zaciski V i kołki mocują rury; mocowanie do bloku nadal brak (zestaw trzyma się na kolektorach i podporach). Wydrukuj najpierw próbkę końcówki rury i czopa z otworem O4 (czy kołek wchodzi).
- Nawisy: od v1.3 kolektory zbiorcze drukują się w pozycji montażowej: rura na płaskiej stopie, rury 45° do góry. Według rozbicia z STL zostaje 119 mm² poniżej 30° (dach gniazda Ø18 i otworu kołka), 66 mm² 30–44° i 728 mm² dokładnie 45° (rury i zaciski V; wcześniej 2134 mm² poniżej 30° pod rurą zbiorczą). Zweryfikuj w slicerze, czy gniazdo Ø18 wymaga podpory.
## Opaski na cylindry bloku (nowość v1.4)
Do rur zbiorczych przy rurach 2 i 3 (osie cylindrów bloku, x = ±26,75/33,25) dodano po jednej opasce: pół-pierścień Ø52,6 × 12 mm (grubość 3 mm, luz 0,3 mm) pod cylindrem bloku V oraz ramię 9 mm do rury zbiorczej. Opaska wiąże rurę z blokiem w osiach X, Y i Z. Ramię ma żebro do stopy rury, więc w druku nie wisi. Opaskę zakłada się od dołu przy montażu rury (po osadzeniu tłumika kołkiem). Nawisy kolektora: 119 mm² poniżej 30°, 66 mm² 30–44° i 1227 mm² dokładnie 45°.
