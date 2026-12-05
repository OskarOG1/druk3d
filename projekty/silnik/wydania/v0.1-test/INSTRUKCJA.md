# Moduł tłokowy v0.1-test: instrukcja

Wersja testowa: jeden cylinder z napędem korbką. Najpierw drukujesz próbki, potem jeden zestaw.

Stoły `.3mf` są ułożone pod stół **350 × 320 mm** (drukarka Bambu znajomego). Na innej drukarce zaimportuj pliki `.stl` do Bambu Studio i kliknij „Arrange”.

## 1. Druk próbek (`stol_probki.3mf` lub `probki/*.stl`)

| Próbka | Co sprawdzić |
|---|---|
| test_tlok_w_cylindrze | który tłoczek (0.2 / 0.3 / 0.4) przesuwa się w pierścieniu lekko i bez bicia |
| test_sworznie_4mm | kołek Ø4: w „-.1” i „0” ma wejść na wcisk, a w „.2” / „.3” / „.4” obracać się bez luzu |
| test_sworznie_poziome_4mm | to samo dla otworów poziomych, bo tak siedzi sworzeń w tłoku |
| test_czop_i_szesciokat | trzpień Ø10 obraca się w otworach 0.2 / 0.3 / 0.4; sześciokąt wchodzi ciasno w 0.1 / 0.2 / 0.3 |

Wyniki wpisz do `3_polaczenia.md` (tabela „Wyniki próbek”). Jeśli pasuje inna wartość niż w modelu, zmieniamy parametr i robimy części od nowa.

Wartości w modelu: tłok 0,3; obrót 0,3; wcisk 0,0; czop 0,3; sześciokąt 0,2.

## 2. Druk zestawu (`stol_czesci.3mf` lub `stl/*.stl`)

- Materiał: PLA. Wypełnienie 15%, 3 obrysy, warstwa 0,2 mm.
- **Bez podpór.** Części są już obrócone do druku, nie obracaj ich.
- Blok cylindra drukuje się głowicą do stołu, a tłok denkiem do stołu.
- PrusaSlicer z profilem ogólnym: 98,8 g, ok. 9 h (cały stół). Próbki: 40,9 g, ok. 4 h. Bambu Studio pokaże czas dla Twojej drukarki. Zapisz realny czas i wagę.

| Część | Szt. |
|---|---|
| podstawa | 1 |
| blok_cylindra | 1 |
| wal_polowa_napedowa (z sześciokątem) | 1 |
| wal_polowa_wolna | 1 |
| korbowod | 1 |
| tlok | 1 |
| korbka | 1 |

## 3. Części kupne

| Element | Norma | Szt. |
|---|---|---|
| Kołek walcowy stalowy 4×20 | ISO 8734 / DIN 6325 | 1 |
| Kołek walcowy stalowy 4×24 | ISO 8734 / DIN 6325 | 1 |
| Kołek walcowy stalowy 4×16 | ISO 8734 / DIN 6325 | 4 |

## 4. Składanie (bez kleju)

1. Wciśnij 4 kołki 4×16 w ścianki podstawy.
2. Wciśnij kołek 4×20 w ramię połówki napędowej. Nałóż korbowód dużym oczkiem i dociśnij połówkę wolną.
3. Włóż małe oczko korbowodu w szczelinę tłoka i przeciśnij kołek 4×24 przez tłok.
4. Połóż czopy wału w półkolistych gniazdach podstawy.
5. Nasuń blok cylindra od góry. Tłok wchodzi w cylinder od spodu, a blok siada na kołkach.
6. Wciśnij korbkę na sześciokąt.

## 5. Test (kryteria v0.1)

- [ ] Wydrukowało się bez podpór.
- [ ] Złożyło się bez kleju i lutownicy.
- [ ] Kręci się płynnie przez kilkaset obrotów. Sprawdź, czy blok i korbka nie zsuwają się, bo trzymają się tylko na tarcie.
- [ ] Zapisany realny czas druku i waga.
- [ ] Wpisane wyniki próbek.
