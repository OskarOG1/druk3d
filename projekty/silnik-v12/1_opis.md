# Silnik v1.2 (V8 90°): sprzęgło kłowe i dzwon

Baza: `../silnik-v11`. Cel Og (6.12.2026): połączyć silnik ze skrzynią biegów. Dane skrzyni z wątku skrzyni (repo, gałąź `claude/project-thread-cc73jk`): oś wałów 70,0 mm nad stołem, gładki stalowy pręt wejściowy Ø8 kończący się 13 mm przed przednią ścianą, skrzynia obrócona o 180° wokół pionu (wejście ku silnikowi), podstawa skrzyni 155×100×8. **[dane z repo, nic nie wydrukowano]**

## Rozwiązanie
- Oś silnika podniesiona o 21,6 mm: `podest_silnika` pod miską (oś silnika 70,0 mm nad stołem, oś skrzyni identyczna).
- Sprzęgło kłowe: `tarcza_silnika` na 4 kołkach 4×16 do płaszczyzny koła zamachowego (koło dostało 4 otwory Ø4, 8 mm głębokości, interfejs wału i koła bez zmian) → 6 kłów, ruchomy `suwak_sprzegla` (kły + sześciokąt 8 mm AF, skok 12 mm) w sześciokątnym gnieździe `tuleja_wejsciowa` wciśniętej na pręt Ø8 skrzyni (zastępuje `tuleja_sprzegla` skrzyni: gniazdo 29 mm zamiast 16 mm, bo skok 12 mm).
- Przełączanie: `widelki_sprzegla` na osi między dwoma `slupek_widelek` (kołki 4×16 w nadlewach dzwonu, sworzeń Ø4×36), rączką do góry (wychylenie ±3,8°, suw suwaka 12 mm).
- `dzwon`: rura Ø78/72, długość 59 mm, płyta `plyta_dzwonu` 8 mm; oś sprzęgła na osi walu.
- Miska ma wnękę od strony skrzyni (ramię tarczy), koło zamachowe 4 otwory pod kołki.

## Kryteria zaliczenia
- [x] Brak kolizji w 720° co 90°, sprzęgło załączone i wyłączone (suwak −12 mm).
- [x] Luz kłów 0,4 mm, luz sześciokąta 0,1 mm, widełki w rowku 0,3 mm w obu stanach.
- [ ] Dopasowanie do skrzyni (kolizje całej skrzyni z dzwonem i płytą) i wydruk.

## Założenia
Pozycja skrzyni: koniec tulei przy ścianie skrzyni na x = −235,25 mm, skrzynia obrócona o 180°. Siła docisku sprzęgła: brak (sprzęgło kłowe, przełączać przy zatrzymanej korbce).
