# Silnik v0.2-test: instrukcja

Wersja testowa: jeden cylinder z kołem zamachowym, głowicą z 2 zaworami i rozrządem napędzanym od wału (2 obroty wału = jeden cykl zaworów). Napęd korbką ręczną. Najpierw drukujesz próbki, potem jeden zestaw.

Stoły `.3mf` są ułożone pod stół **350 × 320 mm**. Na innej drukarce zaimportuj `.stl` do Bambu Studio i kliknij „Arrange”.

## 1. Druk próbek (`stol_probki.3mf` lub `probki/*.stl`)

| Próbka | Co sprawdzić |
|---|---|
| test_walek_8mm | pręt Ø8: w „0.0” i „0.1” ma wejść na wcisk (krzywki, koło z=32), w „0.2 / 0.3 / 0.4” (wiersz z prawej) obracać się bez luzu (łożyska) |
| test_zebatki_plyta + test_zebatka_16 + test_zebatka_32 | nałóż koło 16 na środkowy kołek, koło 32 na kolejne trzy (odległości 36,1 / 36,3 / 36,5): które kręci się lekko bez zacinania i bez dużego luzu |
| test_sworznie_4mm, test_sworznie_poziome_4mm | kołek Ø4 w otworach pionowych i poziomych |
| test_czop_i_szesciokat, test_tlok_w_cylindrze | jak w v0.1 |

Wyniki wpisz do `3_polaczenia.md`. Wartości w modelu: tłok 0,3; obrót 0,3; wcisk 0,0; czop 0,3; sześciokąt 0,2; luz międzyzębny 0,3.

## 2. Druk zestawu (`stol_czesci.3mf` lub `stl/*.stl`)

- Materiał: PLA. Wypełnienie 15%, 3 obrysy, warstwa 0,2 mm. **Bez podpór.** Części są obrócone do druku, nie obracaj ich.
- Ok. 195 g i ok. 19,5 h (PrusaSlicer, profil ogólny, jedna część po drugiej). Zapisz realny czas i wagę.
- Najpierw sprawdź wspornik rozrządu: dwa mostki o rozpiętości 20 mm i otwory poziome Ø8,3 w słupach.

| Część | Szt. |
|---|---|
| podstawa | 1 |
| blok_cylindra | 1 |
| wal_polowa_napedowa (z sześciokątem) | 1 |
| wal_polowa_wolna (z długim sześciokątem) | 1 |
| korbowod | 1 |
| tlok | 1 |
| korbka | 1 |
| kolo_zamachowe (z zębnikiem z=16) | 1 |
| kolo_rozrzadu (z=32) | 1 |
| krzywka | 2 |
| glowica | 1 |
| dzwignia | 2 |
| wspornik_rozrzadu | 1 |
| zawor (talerzyk) | 2 |
| kolnierz | 2 |

## 3. Części kupne

| Element | Norma / wymiar | Szt. |
|---|---|---|
| Kołek walcowy stalowy 4×12 | ISO 8734 / DIN 6325 | 4 |
| Kołek walcowy stalowy 4×16 | jak wyżej | 6 |
| Kołek walcowy stalowy 4×20 | jak wyżej | 1 |
| Kołek walcowy stalowy 4×24 (sworzeń tłokowy) | jak wyżej | 1 |
| Kołek walcowy stalowy 4×24 (trzonek zaworu) | jak wyżej | 2 |
| Pręt stalowy Ø4 × 108,5 (popychacz) | pręt ciągniony, cięty | 2 |
| Pręt stalowy Ø4 × 34 (oś dźwigni) | pręt ciągniony, cięty | 1 |
| Pręt stalowy Ø8 × 47 (wałek rozrządu) | pręt ciągniony, cięty | 1 |
| Sprężynka ściskana Ø7 × 11, drut 0,6 | do sprawdzenia u dostawcy | 2 |

Długości i średnice to wymiary z modelu. Sprawdź dostępność, zanim kupisz.

## 4. Składanie

Kolejność z `3_polaczenia.md`:

1. Wciśnij 4 kołki 4×16 w ściany podstawy i 4 kołki 4×12 w otwory pod wspornik.
2. Nasuń wspornik rozrządu na kołki 4×12 i przełóż wałek Ø8×47 przez słupy.
3. Wciśnij na wałek 2 krzywki i koło z=32 od strony zamachu. **Fazę krzywek ustaw przy pierwszym montażu tak, by przy wale w GMP (korba w górze) zawór ssący był na początku otwarcia**: krzywki są obrócone względem siebie o 90°. Kiedy rozrząd zostanie zmontowany, sprawdź ręką dwa obroty, że każdy zawór otwiera się raz.
4. Złóż wał, korbowód i tłok jak w v0.1 i połóż wał w podstawie.
5. Nałóż koło zamachowe z zębnikiem na długi sześciokąt połówki wolnej, zazębiając z kołem z=32.
6. Nasuń blok, włóż 2 kołki 4×16 w górną ściankę bloku.
7. Złóż głowicę osobno: talerzyk i kołnierz na trzonek 4×24 (wcisk), sprężynka na trzonek, trzonek w prowadnicę, oś dźwigni 4×34 z dwiema dźwigniami.
8. Nasuń głowicę na kołki, włóż popychacze w mostki wspornika, dźwignie siądą na popychaczach.
9. Wciśnij korbkę na sześciokąt. Obracaj korbką dwa obroty.

Znane ograniczenia: oś dźwigni i głowica nie mają zabezpieczenia przed wysunięciem. Krzywki i koło z=32 trzymają się tylko na wcisk, więc przy poślizgu trzeba ustawić fazę od nowa.
