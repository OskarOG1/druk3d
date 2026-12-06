# Silnik v0.4 (V4 90°): opis

Baza: `../silnik-v03` (V2 90°). Cel Og (6.12.2026): rozbudowa w stronę klasycznego V8 OHV, bez drukarki, weryfikacja symulacją. Bez nazw i znaków firmowych w produkcie.

## Założenia produktu
- V4 90° = 2 moduły V2 z v0.3 ustawione wzdłuż wału, czopy co 180° (klasyczny V4 na dwóch czopach). **[założenie]**
- Jeden wałek rozrządu Ø8 przez oba moduły, 8 krzywek, koła 22/44 jak v0.3. **[dane: v0.3]**
- Wał składa się z 4 policzków połączonych tulejami sześciokątnymi między modułami, bez kleju. **[założenie]**
- Napęd korbką ręczną, bez szczelności, bez kleju i marek, stół 350 × 320 × 325 mm. **[dane: Og]**
- Konfiguracja `N`, `PSI`, `PITCH` w generatorze obsługuje też V8: `N=4`, `PSI=[0,90,270,180]`. **[założenie, v1.0]**

## Części (zmiany względem v0.3)

| Część | Zmiana | Status |
|---|---|---|
| Podstawa | dłuższa (obejmuje oba moduły i koło zamachowe) | [założenie] |
| Blok V ×2 | jak v0.3, rozstaw modułów 60 mm | [założenie] |
| Policzki wału ×4 | z sześciokątami 7 mm w środku, 10 mm przy korbce, 23 mm przy zamachu | [założenie] |
| Tuleja sześciokątna | łączy czopy modułów, luka 15 mm | [założenie] |
| Korbowody, tłoki ×4 | jak v0.3 | [założenie] |
| Głowice ×4, dźwignie ×8, zawory ×8, kołnierze ×8, krzywki ×8 | jak v0.3 | [założenie] |
| Wałek rozrządu | stal Ø8, dłuższy | [założenie] |

## Kryteria zaliczenia
- [ ] Brak kolizji w cyklu 720° (wszystkie pary w obrębie modułu i sąsiednich).
- [ ] Zawory każdego cylindra otwierają się raz na 2 obroty w oknie zgodnym z ruchem tłoka.
- [ ] Każda część mieści się na stole, podstawa ≤ 350 × 320 mm.
- [ ] Czas i gramatura ze slicera (profil ogólny).

## Poza zakresem
V8 (v1.0), przeciwciężar (każdy policzek ma półtarczę przeciwciężaru r=20, równoważenie 90° V4 do policzenia w v1.0), drukowane próbki (brak drukarki), podział bloku V na skrzynię i bloki cylindrów (nawisy z v0.3).

## Otwarte pytania
- Brak blokujących. Rozstaw 60 mm i długość tulei wynikają z geometrii v0.3 (luka 15 mm).
