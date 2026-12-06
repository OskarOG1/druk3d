# Skrzynia biegów (ręczna, 4 biegi + wsteczny): opis

Osobny projekt obok `projekty/silnik*`. Nie zmienia plików silnika (V4 v0.4 robi inny wątek). Z silnikiem łączy go `tuleja_sprzegla` (sześciokąt 8 mm wału silnika, jak w v0.2/v0.3 → pręt Ø8 wału wejściowego).

## Cel
Drukowana demonstracyjna skrzynia ręczna wzorowana na klasycznej 4-biegowej skrzyni z lat 60. (układ: wał wejściowy, wałek pośredni, wał główny współosiowy, 1. bieg i wsteczny przez koło pośrednie). Napęd korbką ręczną. Prototyp rozszerzalny, składany część po części. Bez nazw marek w plikach. Og nie ma drukarki: weryfikacja symulacją (zazębienie, kolizje we wszystkich biegach). **[dane: Og, koordynator 6.12]**

## Założenia
- Stół 350 × 320 × 325 mm; największa część 168 × 131 mm (płyta zmiany biegów). **[dane]**
- Moduł 1,5 mm, wszystkie pary kół o sumie zębów 48 (oś 36,0 + 0,3 luzu = 36,3 mm, jak w v0.2). **[założenie: luz potwierdzi próbka]**
- Stalowe pręty Ø8 (waly) i Ø4 (szyny, kołki). Koła i piasty na wcisk (otwór 8,0), koła wolne na obrót (otwór 8,3). **[założenie, jak v0.2]**
- Zmiana biegów: tuleje przesuwne z zębami czołowymi (bez synchronizatorów, przy zmianie trzeba zatrzymać korbkę) + płyta z rowkami krzywkowymi przesuwa 3 widełki. Jedna dźwignia, kolejność R N 1 2 3 4 (liniowa, nie „H”). **[założenie: uproszczenie, bez blokad mechanicznych]**
- Przełożenia (wejście/wyjście, z modelu): 1: 2,553, 2: 1,655, 3: 1,185, 4: 1,000, R: −1,976 (obroty przeciwne). **[dane: kinematyka modelu]**

## Części funkcjonalne

| Zespół | Skład |
|---|---|
| Obudowa | podstawa, ściana przednia, przegroda, ściana tylna (kołki 4×12 do podstawy), płyta zmiany biegów jako pokrywa |
| Wał wejściowy | pręt Ø8, koło 20 z (z zębami czołowymi 4. biegu), korbka z rączką |
| Wałek pośredni | pręt Ø8 + koła 28 / 26 / 22 / 17 / 17 (wciśnięte), 2 pierścienie oporowe |
| Wał główny | pręt Ø8, 2 piasty sześciokątne (wcisk), koła wolne 22 / 26 / 31 z zębami czołowymi, tuleja A (3/4), tuleja B (1/2 + koło wsteczne 24 z), pierścień + tarcza wyjściowa |
| Wsteczny | koło pośrednie 15 z na własnym waleczku, przesuwane widełkami |
| Zmiana biegów | 3 widełki (A, B, I) na 2 + 1 szynach, płyta z 3 rowkami, 2 kołki prowadzące, dźwignia z gałką |

## Kryteria zaliczenia
- [x] Brak kolizji we wszystkich 6 stanach (R N 1 2 3 4) i 3 kątach korbki (`model/sprawdz.py`).
- [x] Zazębienie: koła współpracujące mają luz > 0 mm, a przesunięcie koła pośredniego o pół zęba daje kolizję (test kontrolny).
- [x] Każda część szczelna (WT=ok), mieści się na stole, ułożona do druku.
- [ ] Wydruk próbek i zmierzone luzy (czeka na drukarkę Oga).
- [ ] Płynne przełączanie biegów na prawdziwym wydruku (zęby czołowe i rowki krzywkowe to największe ryzyko, patrz `3_polaczenia.md`).

## Poza zakresem tej wersji
Synchronizatory, układ „H” z dźwignią i blokadą, smarowanie, połączenie z silnikiem V2/V4 (tuleja sprzęgła jest gotowa, brak wspólnej podstawy), obudowa szczelna.
