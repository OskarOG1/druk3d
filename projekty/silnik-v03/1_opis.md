# Silnik v0.3 (V2 90°): opis

Baza: `projekty/silnik-v02` (cylinder + głowica + rozrząd OHV). Cel Og (6.12.2026): ścieżka do modelu inspirowanego klasycznym amerykańskim V8 OHV z lat 60. (rozmiar jak 302 cu in). **Bez nazw i znaków firmowych** w produkcie i plikach (zasada repo): produkt to „klasyczny V8 90°”.

Ścieżka wersji: **v0.3 V2 90°** (jeden czop, 2 cylindry, 1 wałek w „V”) → v0.4 V4 (wał krzyżowy 2 czopy) → v1.0 V8 (wał krzyżowy, 4 czopy). Brak drukarki, więc weryfikacja tylko symulacją (forma-3d, `sprawdz.py`) i założeniami.

## Założenia produktu
- Napęd korbką ręczną, zawory od korbki, bez szczelności. **[dane: Og]**
- Bez kleju, lutownicy i marek. Sworznie i kołki stalowe Ø4. Stół 350 × 320 × 325 mm, bez podpór. **[dane]**
- Układ V 90°, oba cylindry na jednym czopie korbowym, dwa korbowody obok siebie (przesunięcie cylindrów w osi X o szerokość korbowodu + luz). **[założenie]**
- Jeden wałek rozrządu w „V” nad wałem, popychacze i dźwignie jak v0.2 (rozwiązanie OHV klasycznego V8). **[dane: Og, „kultowy silnik”]**
- Każdy bank = bank z v0.2 obrócony o ±45° wokół osi wału. **[założenie]**

## Fizyka (obliczenia z modelu v0.2)
- Oś wałka na dwusiecznej V, na wysokości h nad wałem. Popychacz jest równoległy do osi cylindra i przechodzi przez oś wałka, gdy jego odsunięcie od osi cylindra równa się h·sin45°. [dane: geometria]
- Rozstaw osi koła wału i koła rozrządu przy przełożeniu 1:2: z1 = 22, z2 = 44, moduł 1,5, czyli 49,5 mm + 0,3 luzu = **h = 49,8 mm**. Odsunięcie popychacza 35,2 mm, ramiona dźwigni po 17,6 mm. Oś wałka leży 35,2 mm nad osią wału wzdłuż osi cylindra, więc popychacz ma 72,2 mm. [dane: obliczenie; pierwsza wersja opisu podawała błędnie 51,3 mm]
- V 90° z jednym czopem: pierwotna siła bezwładności ma stałą wartość i obraca się z wałem, więc równoważy ją przeciwciężar na wale bez sił poprzecznych. Interwał zapłonu 270°/450°. [dane: teoria silników tłokowych, do weryfikacji w symulacji masowej]
- Kolejność zapłonu docelowego V8 (do v1.0): 1-5-4-2-6-3-7-8, wał krzyżowy (czopy co 90°). [założenie, do potwierdzenia przy v1.0]

## Części (v0.3)

| Część | Zmiana względem v0.2 | Status |
|---|---|---|
| Blok V | jeden blok z 2 cylindrami ±45°, łożyska wału w ściankach | [założenie] |
| Wał | jeden czop, dłuższy (2 korbowody), przeciwciężar | [założenie] |
| Korbowody ×2, tłoki ×2 | jak v0.2 | [założenie] |
| Głowice ×2 | v0.2 obrócone ±45° | [założenie] |
| Wałek rozrządu | stal Ø8, 4 krzywki, na dwusiecznej V | [założenie] |
| Koło wału z=22, koło rozrządu z=44 | moduł 1,5, 1:2, oś 49,8 mm | [dane: obliczenie] |
| Popychacze ×4, dźwignie ×4, zawory ×4 | jak v0.2 | [założenie] |
| Prowadnice popychaczy (gniazda w V) | wspornik w V | [założenie] |
| Koło zamachowe | Ø70 | [założenie] |

## Kryteria zaliczenia
- [ ] Brak kolizji w cyklu 720° (oba banki), `sprawdz.py`.
- [ ] Zawory każdego banku otwierają się raz na 2 obroty, przy właściwych kątach względem tłoka danego cylindra.
- [ ] Wszystko mieści się na stole, bez podpór (mostki ≤ 20 mm).
- [ ] Zajęte miejsce na stole policzone, czas i gramatura ze slicera.
- [ ] Brak nazw marek w nazwach plików i tekstach.

## Poza zakresem
V4, V8, silniczek, szczelność, wydruki próbne (brak drukarki).

## Otwarte pytania
- Nic blokującego. Wymiary to założenia. Wysokość i szerokość całości policzę po modelu.
