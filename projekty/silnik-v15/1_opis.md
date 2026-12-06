# Silnik v1.5 (V8 90°): napęd pompy, mocowanie pompy, wąż dolny

Baza: `../silnik-v14`. Cel Og (6.12.2026): mocowanie pompy do bloku, koło napędowe paska na wale, wąż dolny poza zasięgiem korbki. Wymiary **[założenia]**, nic nie wydrukowano.

| Zmiana | Opis |
|---|---|
| Wałek rozrzadu | pręt stalowy Ø8 dłuższy: koniec x=144 (było 112,5), ok. 270 mm zamiast 238 |
| plyta_pompy | 9×44×26, przykręcana (kołkami) do ściany czołowej bloku m3, otwór Ø9,2 na pręt |
| kolki_pompy | 2 kołki stalowe Ø4×16 (płyta ↔ blok), 2 otwory Ø4 w ścianie bloku m3 (blok_V_czolo) |
| pompa_wody | Ø38×10,5 (było Ø46), współosiowa z wałkiem rozrządu, z=95,8 |
| kolo_pompy | Ø37×9, na pręcie Ø8 (wcisk), napęd paska |
| pasek | między kołem pompy a kołem alternatora (alternator przesunięty na x 144-199,5, y=-60) |
| waz_dolny | króciec pompy → pion → poziomo do chłodnicy, y 45-55, z 6-18 (poza zasięgiem korbki: promień ok. 28,5 wokół y=0) |
| oslona_wentylatora | z wycięciem na wąż dolny |

## Odstępstwa (uczciwie)
- Koło napędowe jest na **wałku rozrządu**, nie na wale korbowym: koniec wału zajmuje korbka, a jej zasięg przecinałby pasek. Przełożenie 2:1 względem wału (wałek kręci się wolniej).
- Pompa zmniejszona do Ø38: Ø46 kolidowała z korbką (0 mm przy 180°).
- Jeden blok (m3) różni się od pozostałych (2 otwory).

## Kryteria zaliczenia
- [x] Brak kolizji z mechanizmem (720° co 90°). Min. luz korbka/pompa 2,3 mm, korbka/pasek 3,3 mm.
- [x] Części na stole 350×320.
- [ ] Wydruk i pasowania: brak drukarki.
