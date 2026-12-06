# Silnik v1.12 (V8 90°): dłuższy trzpień korbki + stalowy kołek

Baza: `../silnik-v111`. Powód: dostęp ręką do kulki korbki (pytanie Oga 6.12). Zmienia się tylko część `korbka`. Wymiary **[założenia]**, nic nie wydrukowano.

| Zmiana | v1.6 | v1.12 |
|---|---|---|
| Trzpień | 40 mm, Ø9 | **65 mm**, Ø9 |
| Kulka (środek) | x = 162,5 | **x = 187,5** (25 mm przed osłoną wentylatora x = 213) |
| Wzmocnienie | brak | otwór Ø4,2 od strony silnika, **kołek stalowy Ø4×70 (kupny)**, kończy się 1 mm od tylnej płaszczyzny |

## Wytrzymałość (obliczenie, nie pomiar)
Siła 10 N na kulce, ramię 65 mm: moment 650 N·mm. Sam PLA Ø9: naprężenie ok. 9 MPa przy wytrzymałości międzywarstwowej druku pionowego trzpienia rzędu 15–25 MPa, czyli zapas ok. 2 (za mały na szarpnięcie). Z kołkiem stalowym Ø4: ok. 100 MPa w stali przy granicy plastyczności >250 MPa, a PLA tylko go osłania. Dlatego kołek jest w zestawie. Wartości wytrzymałości PLA to **[założenia]** z literatury ogólnej, nie z próbki.

## Dostęp ręką (symulacja, ARM = 22 mm, kąty co 30°)
Wolny promień wokół środka kulki (najmniejszy po wszystkich częściach): v1.11/v1.6: **22,0 mm** (180°, koło pompy); v1.12: **22,9 mm** (90°, podstawka alternatora), poza tym ≥ 25,4 mm. Ograniczenia z boku (alternator, podstawka alternatora) zostają. Zysk to kulka poza kołem pompy i paskiem, dłuższy chwytny trzpień (x 152…183). Korytarze Ø18: wolne z boku +Y i od góry jak w v1.11, zob. 4_ocena.md.

## Kryteria zaliczenia
- [x] Brak kolizji z całym zespołem, 720° co 90° (najmniejsze: korbka–pompa wody 2,3 mm).
- [x] Część na stole 350×320.
- [ ] Wydruk, pasowanie kołka Ø4 w otworze Ø4,2: brak drukarki.
