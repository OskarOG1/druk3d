# Silnik do złożenia z druku 3D – opis projektu

Dec 5, 2026 · @Og

## Pomysł i cel

Pomysł: ruchomy model silnika samochodowego do samodzielnego złożenia, czyli mechaniczne puzzle dla dorosłych. Części są drukowane w 3D i sprzedawane jako fizyczny zestaw.

Cel: własny, prosty produkt, który da się drukować seryjnie na drukarkach Hexasphere i sprzedawać przez sklep oraz w środowisku fanów motoryzacji (np. Banzai w Łodzi). Model nie musi być w skali 1:1.

## Rynek i konkurencja

Rynek jest zajęty: są gotowe zestawy w różnych cenach oraz darmowe i płatne pliki do druku, także silników JDM (2JZ). Wyróżnikiem musi być jakość, prostota składania i lokalna sprzedaż, a nie sam pomysł.

| Produkt | Typ | Cena / dane |
| --- | --- | --- |
| [Mould King V8 552 el.](https://www.neonet.pl/p/1551524-zabawka-edukacyjno-interaktywna-mould-king-klocki-konstrukcyjne-silnik-v8-552-el-zestaw-10088s.html) | klocki | 109 zł |
| [Haynes boxer Porsche 911, 1:4](https://www.auto-swiat.pl/silnik-porsche-911-w-sam-raz-na-zimowe-wieczory/5j7386g) | działający model | 490 zł |
| [Ugears V8, 1:6](https://ugearsmodels.com/pl/products/engine-v8) | drewno, silniczek | 776 części, 15 x 12,1 x 16,1 cm |
| [Reobrix V6](https://www.empik.com/33013-v6-engine-reobrix,p1767486636,zabawki-p) | klocki | 1268 elementów |
| [Minibricks 2JZ](https://minibricks.com/products/2jz-engine) | klocki, działający mechanizm | składanie 2–3 h |
| Chińskie mini V8 (Walmart) | metal / plastik | ok. 17–25 USD |
| [Drukowany silnik 1:24 (inspiracja 2JZ)](https://acceptance.reach.dog/shop/les3dprinter/products/3d-printed-inline-mini-four-cylinder-engine-model-set-1-24-scale-35pcs-reference-toyota-2jz-engine) | gotowy wydruk | 36,99 USD |
| [Pliki R4 do druku (CGTrader)](https://www.cgtrader.com/3d-print-models/hobby-diy/automotive/3d-printable-inline-4-car-engine-model) | pliki STL | 25 USD |
| [Working 2JZ (Cults3D)](https://cults3d.com/:2947939) | pliki STL | całkowicie drukowany |

Cudzych projektów nie można drukować na sprzedaż bez licencji. Np. licencja [V8 z MakerWorld](https://makerworld.com/ja/models/715831-v8-engine-with-functioning-pistons-and-valves) zabrania sprzedaży wydruków, więc potrzebny jest własny projekt.

## Założenia produktu

- Fizyczny zestaw do złożenia, nie pliki STL.
- Model ruchomy, napędzany korbką (silniczek ewentualnie później).
- Prosty klasyk bez marki: docelowo rzędowy 4-cylindrowiec (R4). Bez nazw typu Toyota, VW czy 2JZ, żeby uniknąć ryzyka ze znakami towarowymi.
- Rozrząd na kołach zębatych zamiast drukowanego łańcucha, który jest kruchy.
- Składanie bez kleju i bez lutownicy. Wszystkie części mieszczą się na stole drukarki (poniżej ok. 30 cm).

## Prototyp v0.1 – jeden cylinder

Pierwszy krok to model z jednym cylindrem. R4 to ten sam mechanizm razy cztery, więc działające tolerancje przeniosą się bez zgadywania. Wymiary to założenia do weryfikacji na wydruku.

| Część | Założenie |
| --- | --- |
| Podstawa (stojak) | stabilna, całość ok. 15 cm wysokości |
| Blok z 1 cylindrem | otwarty z boku, żeby było widać ruch; średnica 30 mm |
| Wał korbowy, 1 wykorbienie | promień 15 mm (skok 30 mm); drukowany na płasko |
| Korbowód | ok. 55–60 mm (1,5–2 × skok) |
| Tłok | drukowany denkiem do stołu |
| Sworzeń tłokowy i korbowodu | do decyzji: drukowane albo stalowe kołki ok. 4 mm |
| Korbka | napęd ręczny |

Pasowania do przetestowania równolegle na kilku drukarkach: luz 0,2 / 0,3 / 0,4 mm dla tłoka w cylindrze i dla sworzni.

Kryteria zaliczenia v0.1:

- [ ] Drukuje się bez podpór albo z minimalnymi podporami
- [ ] Składa się bez kleju i lutownicy
- [ ] Kręci się płynnie przez kilkaset obrotów
- [ ] Zmierzony czas druku i gramatura

## Zasoby i podział ról

| Kto / co | Zakres |
| --- | --- |
| Znajomy (Hexasphere) | projekt w CAD, złożenie, tolerancje, druk; 8 drukarek, stół ok. 320 × 330 × 330 mm |
| Og | narzędzia AI: proste części parametryczne (koła zębate, sworznie), instrukcja składania, opis produktu, sklep, sprzedaż |

AI nie zastąpi CAD przy złożeniu z ruchomymi częściami. Według testów z 2026 r. większość narzędzi text-to-CAD daje siatki, a nie gotowe modele parametryczne ([Leo AI](https://www.getleo.ai/blog/text-to-cad-tools-2026-review)).

## Koszty, przepustowość i cena

Realny koszt i cenę policzymy po prototypie. Poniżej szacunki na podstawie modelu porównawczego.

- Punkt odniesienia: model silnika Bambu Lab to 20 h 33 min druku i 642 g filamentu ([Bambu Lab](https://asia.store.bambulab.com/en/products/engine-model-components-kit-005)).
- Filament PLA: ok. 40–70 zł/kg, np. Creality od 39 zł, Gembird 70,99 zł. Przy ok. 650 g to ok. 25–45 zł na zestaw.
- Do tego: śruby lub kołki, opakowanie, instrukcja, nieudane wydruki.
- Przepustowość: ok. 1 zestaw na drukarkę na dobę, czyli maks. ok. 8 dziennie przy 8 drukarkach. Realnie zależy od liczby drukarek wolnych od innych zleceń.
- Hipoteza ceny: 150–250 zł, między klockami Mould King (109 zł) a Haynes (490 zł). Do sprawdzenia na kupujących.

## Etapy i ryzyka

1. v0.1: jeden cylinder, korbka, test pasowań.
2. v0.2: zawory i prosty rozrząd na kołach zębatych.
3. v1.0: pełny R4, instrukcja, opakowanie, pierwsza sprzedaż testowa.

Ryzyka:

- Zużycie drukowanych sworzni i kruche cienkie elementy.
- Prawa: cudze pliki tylko z licencją komercyjną; nazwy marek tylko po sprawdzeniu (to nie jest porada prawna).
- Konkurencja cenowa tanich zestawów z Chin.

## Otwarte pytania

- [ ] Ile drukarek realnie można przeznaczyć na ten produkt?
- [ ] Sworznie drukowane czy stalowe?
- [ ] Korbka na stałe czy opcja z silniczkiem?
- [ ] Cena docelowa po zmierzeniu kosztów prototypu.
- [ ] Kanał sprzedaży: sklep hexasphere.pl, Allegro, wydarzenia motoryzacyjne?

## Źródła

- [MakerWorld – V8 z działającymi tłokami i zaworami](https://makerworld.com/ja/models/715831-v8-engine-with-functioning-pistons-and-valves)
- [Cults3D – drukowany V8](https://cults3d.com/:4537170)
- [Cults3D – Working 2JZ](https://cults3d.com/:2947939)
- [Bambu Lab – Engine Model Components Kit 005](https://asia.store.bambulab.com/en/products/engine-model-components-kit-005)
- [CGTrader – R4 do druku](https://www.cgtrader.com/3d-print-models/hobby-diy/automotive/3d-printable-inline-4-car-engine-model)
- [Ugears V8](https://ugearsmodels.com/pl/products/engine-v8)
- [Auto Świat – Haynes Porsche 911](https://www.auto-swiat.pl/silnik-porsche-911-w-sam-raz-na-zimowe-wieczory/5j7386g)
- [Neonet – Mould King V8](https://www.neonet.pl/p/1551524-zabawka-edukacyjno-interaktywna-mould-king-klocki-konstrukcyjne-silnik-v8-552-el-zestaw-10088s.html)
- [e-katalog – ceny filamentów](https://e-katalog.pl/list/1271/pr-43929/)
- [x-kom – Gembird PLA](https://www.x-kom.pl/p/485467-filament-do-drukarki-3d-gembird-filament-pla-green-1kg.html)
- [Leo AI – test narzędzi text-to-CAD 2026](https://www.getleo.ai/blog/text-to-cad-tools-2026-review)
