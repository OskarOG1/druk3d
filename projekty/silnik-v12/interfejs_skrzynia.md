# Interfejs silnik V8 ↔ skrzynia biegów (stan 6.12.2026, silnik-v12, wydanie v1.2-test)

Źródło: `projekty/silnik-v12/model/generuj.py` (stałe na górze), gałąź `claude/project-thread-rqyujb`. Wszystko **[założenia, bez wydruku]**.

## Układ współrzędnych silnika
Oś walu = X, oś walu na z = 46 (z = 0 to spód płyty podstawy silnika). **Stół jest na z = −24** (podest 21,6 + dno miski 2,4). Przeliczenie na wysokość nad stołem: z_stół = z + 24, więc oś walu jest **70,0 mm nad stołem**, jak oś wałów skrzyni. Koło zamachowe i koniec wału są po stronie −X, korbka po +X.

## Co robi silnik po stronie skrzyni
| Element | Pozycja (x, mm) | Uwagi |
|---|---|---|
| Płaszczyzna zewnętrzna koła zamachowego Ø70 | −135,25 | w kole 4 otwory Ø4×8 na kołki tarczy, r = 25, kąty 45°+90°k |
| `tarcza_silnika` Ø60 (kły 6×27°, wys. 7) | −150,25 … −135,25 | na 4 kołkach 4×16, oś x |
| `suwak_sprzegla` (kły na +X, rowek widełek, sześciokąt 8,0 AF L=40) | tył tarczy −158,25 (załączone), suw 12 mm w −X | koniec sześciokąta −208,25 (załączone) |
| `tuleja_wejsciowa` Ø20×43 (gniazdo 6-kąt 8,2 AF 29 mm, wcisk Ø8,0 13 mm) | otwór −192,25, tył (strona ściany skrzyni) −235,25 | zastępuje `tuleja_sprzegla` |
| `dzwon` rura Ø78/72 | −205 … −146, oś x, z=46 | stoi na `plyta_dzwonu` 8 mm, x −229,25 … −144, y ±45 |
| Widełki, słupki | pivot x = −171,25, z = 136 | rączka do góry |

## Założenia o skrzyni (z jej repo)
Oś wałów 70,0 mm nad stołem. Gładki pręt wejściowy Ø8, koniec 13 mm przed przednią ścianą (x_skrzyni od −21 do −8), skrzynia obrócona o 180° wokół pionu: x_silnika = X_GB0 − x_skrzyni, **X_GB0 = −243,25**, y = −y_skrzyni. Wtedy ściana zewnętrzna skrzyni (x_skrzyni = −8) leży na x = −235,25, a podstawa skrzyni 155×100×8 obejmuje x od −384,25 do −229,25, y ±50 (koliduje z `plyta_dzwonu` w x −229,25 … −219,25? Nie: płyta kończy się na x = −229,25, skrzynia zaczyna od −229,25, styk).

## Do sprawdzenia przez wątek skrzyni
1. Czy bryła skrzyni (ściany do z_stół = 102, płyta do 107, dźwignia do 150) nie koliduje z płytą, dzwonem i tuleją w tych pozycjach (kolizje całej skrzyni nie były sprawdzane).
2. Czy pręt wejściowy Ø8 ma wystawać 13 mm (tuleja wciśnięta na 13 mm) i czy skok 12 mm suwaka (tuleja z gniazdem 29 mm) jest do przyjęcia.
3. Czy zmienić `tuleja_sprzegla` w skrzyni na `tuleja_wejsciowa`.
4. Sprzęgło przełączać przy zatrzymanej korbce (kły czołowe, bez synchronizacji).
5. Całkowita długość układu silnik+skrzynia ok. 505 mm poza stołem 350×320: montaż na większej podstawie lub rozłączny.
