# Silnik v0.2: połączenia i pasowania

Połączenia 1–8 jak w `../silnik/3_polaczenia.md` (v0.1), z jedną zmianą: połówka wolna wału ma sześciokąt 19 mm. Wartości **[założenie]** potwierdzą dopiero wydrukowane próbki (wyniki próbek v0.1 też jeszcze nie są wpisane).

## Nowe połączenia v0.2

| # | Części | Rodzaj | Wymiar | Luz / wcisk | Parametr | Status |
|---|---|---|---|---|---|---|
| 9 | wał (połówka wolna) ↔ koło zamachowe z zębnikiem | sześciokąt, przenosi moment | gniazdo 8,2 | 0,2 | `CLR_HEX` | [założenie] |
| 10 | wałek rozrządu Ø8 ↔ koło z=32 | wcisk | otwór Ø8,0 | 0,0 | `PRESS` | [założenie] |
| 11 | wałek Ø8 ↔ 2 krzywki | wcisk, faza ustawiana przy montażu wg znaków | otwór Ø8,0 | 0,0 | `PRESS` | [założenie] |
| 12 | wałek Ø8 ↔ słupy wspornika (2 łożyska) | obrót | otwór Ø8,3 | 0,3 | `CLR_J` | [założenie] |
| 13 | koło zamachowe z=16 ↔ koło rozrządu z=32 | zazębienie, 2:1 | oś 36,3 mm | luz międzyzębny ok. 0,3 | `BACKLASH` | [założenie] |
| 14 | wspornik ↔ podstawa | 4 kołki 4×12, wcisk | otwory Ø4,0 pionowe | 0,0 | `PRESS` | [założenie] |
| 15 | głowica ↔ blok | 2 kołki 4×16, wcisk | otwory Ø4,0 pionowe, gł. 8 | 0,0 | `PRESS` | [założenie] |
| 16 | trzonek zaworu 4×24 ↔ talerzyk i kołnierz | wcisk | otwory Ø4,0 | 0,0 | `PRESS` | [założenie] |
| 17 | trzonek ↔ prowadnica w głowicy | ślizg | otwór Ø4,3 pionowy | 0,3 | `CLR_PIN` | [założenie] |
| 18 | popychacz Ø4 ↔ mostki wspornika | ślizg | otwory Ø4,3 pionowe | 0,3 | `CLR_PIN` | [założenie] |
| 19 | oś dźwigni 4×34 ↔ słupki głowicy i dźwignie | obrót, otwór **poziomy** | otwory Ø4,3 | 0,3 | `CLR_PIN` | [założenie] |
| 20 | sprężynka ↔ trzonek | luźno wokół trzonka | Ø wewn. ok. 5,8 | – | – | [założenie] |

## Zabezpieczenie przed wypadnięciem

| Element | Co go trzyma | Status |
|---|---|---|
| oś dźwigni | tylko dopasowanie, bez ogranicznika | [założenie], ryzyko: może się wysunąć. Do v0.3: zatrzask albo kołek poprzeczny |
| popychacze | sprężyna zaworu dociska dźwignię do popychacza, ten leży na krzywce | [dane: geometria], nie wypadają przy pracy |
| głowica | 2 kołki 4×16 i ciężar | [założenie], brak ogranicznika odrywania |
| wałek rozrządu | koło z=32 i krzywki na wcisk, osiowo trzyma tylko tarcie | [założenie] |

## Próbki

| Próbka | Sprawdza | Warianty | Połączenia |
|---|---|---|---|
| test_walek_8mm | otwór pod wałek Ø8 | wcisk 0,0 / 0,1 / 0,2 oraz obrót +0,2 / +0,3 / +0,4 | 10, 11, 12 |
| test_zebatki_plyta + test_zebatka_16 + test_zebatka_32 | luz międzyzębny | 3 kołki dla koła z=32 w odległościach 36,1 / 36,3 / 36,5 mm od kołka koła z=16 | 13 |
| test_sworznie_4mm, test_sworznie_poziome_4mm (z v0.1) | otwory Ø4 pionowe i poziome | −0,1 / 0 / +0,2 / +0,3 / +0,4 | 14–19 |
| test_czop_i_szesciokat, test_tlok_w_cylindrze (z v0.1) | łożysko Ø10, sześciokąt, tłok | jak w v0.1 | 6, 7, 9 |

Pliki: `wyjscie/stl/test_*.stl` (nowe) oraz `../silnik/wyjscie/stl/test_*.stl` (v0.1). Do otworów wkładaj kołek Ø4 lub pręt Ø8 i zapisz: za luźno / pasuje / nie wchodzi.

### Wyniki próbek

| Data | Drukarka / filament | Próbka | Wynik | Przyjęty parametr |
|---|---|---|---|---|
| – | – | – | czeka na wydruk (Og nie ma drukarki, próbki za kilka dni) | – |

## Części kupne (nowe w v0.2)

| Element | Norma / wymiar | Ilość |
|---|---|---|
| Kołek walcowy stalowy 4×12 | ISO 8734 / DIN 6325 | 4 |
| Kołek walcowy stalowy 4×16 | jak v0.1 + 2 szt. na głowicę | 4 + 2 |
| Trzonek zaworu: kołek stalowy 4×24 | ISO 8734 / DIN 6325 | 2 |
| Popychacz: pręt stalowy Ø4 × 108,5 | pręt ciągniony, cięty | 2 |
| Oś dźwigni: pręt stalowy Ø4 × 34 | pręt ciągniony, cięty | 1 |
| Wałek rozrządu: pręt stalowy Ø8 × 47 | pręt ciągniony, cięty | 1 |
| Sprężynka ściskana Ø7 × 11, drut 0,6 | wartości z modelu, **do sprawdzenia u dostawcy** | 2 |

Do tego części kupne v0.1: kołki 4×20 (1), 4×24 (1), 4×16 (4). Wszystkie długości to wymiary przyjęte w modelu i muszą być sprawdzone u dostawcy.

## Kolejność składania (v0.2 na bazie v0.1)

1. Wciśnij 4 kołki 4×16 w ściany podstawy i 4 kołki 4×12 w otwory pod wspornik.
2. Nasuń wspornik rozrządu na kołki 4×12. Wałek Ø8×47 przełóż przez słupy.
3. Na wałek wciśnij 2 krzywki (znaki fazy wg instrukcji) i koło z=32 od strony zamachu.
4. Złóż wał, korbowód i tłok jak w v0.1, połóż wał w podstawie.
5. Nałóż koło zamachowe z zębnikiem na sześciokąt połówki wolnej, zazębiając z kołem z=32 (znak na zębie).
6. Nasuń blok, włóż 2 kołki 4×16 w górną ściankę bloku.
7. Złóż głowicę poza modelem: talerzyk i kołnierz na trzonek 4×24, sprężynka, trzonek w prowadnicę, oś dźwigni z dźwigniami.
8. Nasuń głowicę na kołki, włóż popychacze w mostki, dźwignie siądą na popychaczach.
9. Wciśnij korbkę. Obracaj ręką dwa pełne obroty: każdy zawór otwiera się raz.
