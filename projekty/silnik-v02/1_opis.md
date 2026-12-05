# Silnik v0.2: opis

Baza: `projekty/silnik` (v0.1-test, 1 cylinder). v0.1 zostaje bez zmian. Decyzje Oga 5.12.2026: korbka ręczna, zawory tylko ruchome (bez szczelności), koła zębate drukowane OK, projekt równolegle z próbkami (luz 0,3 mm jako założenie), "podstawowe elementy", prototyp ma się rozszerzać do R4.

## Cel
Moduł 1 cylindra z kompletnym układem: koło zamachowe, głowica z 2 zaworami i rozrząd napędzany od wału korbowego. Mechanizm ma być powielalny x4 w R4 (v1.0) bez zmiany pasowań.

## Założenia produktu
- Napęd korbką ręczną; zawory ruchome od korbki, bez szczelności i bez sprężonego powietrza. **[dane: Og]**
- Rozrząd na kołach zębatych, bez łańcucha. **[dane: opis projektu]**
- Bez kleju, lutownicy i marek. **[dane]**
- Sworznie i kołki stalowe Ø4. **[dane]**
- Każda część mieści się na stole 350 × 320 × 325 mm; druk bez podpór lub minimalne. **[dane]**
- Luzy takie jak v0.1 (0,3 mm), potwierdzą je próbki, które Og wydrukuje za kilka dni. **[założenie]**
- Moduł: v0.2 dokłada części do v0.1 na tych samych kołkach Ø4×16. Wał korbowy, korbowód, tłok, blok bez zmian poza ewentualnym otworem na koło zębate. **[założenie]**

## Części i wymiary

| Część | Wymiar | Status |
|---|---|---|
| Koło zamachowe | Ø60, grubość 12, na sześciokącie 8 mm wału po stronie przeciwnej niż korbka | [założenie] |
| Głowica | na wierzchu bloku, na kołkach 4×16 z v0.1, otwarta z boku (widać zawory) | [założenie] |
| Zawory x2 (ssący, wydechowy) | trzonek Ø4 w prowadnicy, talerzyk Ø10, skok 4 mm | [założenie] |
| Powrót zaworu | drukowana sprężyna płaska lub gumka (do wyboru w kroku 2) | [założenie] |
| Koło zębate wału | moduł 1,5, z1 = 16 (Ø podziałowa 24) | [założenie] |
| Koło zębate rozrządu | moduł 1,5, z2 = 32 (Ø podziałowa 48), przełożenie 2:1 | [założenie: fizyka 4-suwu] |
| Wałek rozrządu | stal Ø8, 2 krzywki (przesunięcie ok. 90° wałka = 180° wału) | [dane: Og 5.12, "stalowe"] |
| Krzywka | wzniosu 4 mm, kąt otwarcia ok. 110° wałka | [założenie] |
| Dźwignie zaworów (2) | oś stalowa Ø4, przełożenie 1:1 | [założenie] |
| Obudowa rozrządu / ścianka łożyskowa | podpiera wałek rozrządu, osłania koła | [założenie] |
| Rozstaw osi kół | (16+32)/2 × 1,5 = 36 mm | [dane: obliczenie] |

## Ruch / funkcja
Korbka obraca wał korbowy (z flywheel). Koło z1 napędza z2 (2:1), wałek rozrządu z dwiema krzywkami przez dźwignie otwiera zawór ssący i wydechowy raz na 2 obroty wału. Tłok porusza się jak w v0.1.

## Kryteria zaliczenia
- [ ] Drukuje się bez podpór lub z minimalnymi podporami.
- [ ] Składa się bez kleju i lutownicy, każda część dodawana osobno, ruch sprawdzany po każdym kroku.
- [ ] Obrót wału o 720° = jeden pełny cykl zaworów (zawór ssący otwiera się raz, wydechowy raz, nie nakładają się tak, by kolidować z tłokiem w modelu).
- [ ] Brak kolizji w pełnym obrocie (sprawdzenie `sprawdz.py`, krok 2°).
- [ ] Kręci się płynnie kilkaset obrotów; zmierzony czas i gramatura.
- [ ] Luzy zaktualizowane po próbkach v0.1 (wyniki w `3_polaczenia.md`).

## Poza zakresem tej wersji
Szczelność, sprężone powietrze, silniczek, R4 (v1.0), opakowanie.

## Otwarte pytania
- Czy nowy projekt `silnik-v02` (v0.1 nietknięty) jest OK? (Og odpowiedziała „tak”, potwierdzam przy zatwierdzaniu.)
- Czy wysokość całości rośnie? Głowica podnosi bryłę z 136 mm o ok. 30 mm, do ok. 166 mm. Akceptowalne?
- Wałek rozrządu: stalowy Ø8, rozstrzygnięte przez Oga.
- Wysokość ok. 166 mm: Og odpowiedział "ok" (do potwierdzenia przy zatwierdzeniu).
