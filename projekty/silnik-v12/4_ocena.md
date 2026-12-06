# Ocena: silnik-v12

Stol 320x330x330 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| dzwon | tak | tak | 106.0×78.0×59.0 | 62.9 | 240 | 4 h 17 min | 62.7 | 3.45 |
| kolo_zamachowe | tak | tak | 70.0×70.0×18.0 | 43.6 | 50 | 1 h 42 min | 20.4 | 1.12 |
| miska_olejowa | tak | tak | 263.8×87.0×24.0 | 92.4 | 0 | 7 h 21 min | 89.5 | 4.92 |
| plyta_dzwonu | tak | tak | 89.2×90.0×8.0 | 64.1 | 0 | 2 h 1 min | 27.4 | 1.50 |
| podest_silnika | tak | tak | 263.8×87.0×21.6 | 129.1 | 0 | 9 h 19 min | 120.3 | 6.62 |
| slupek_widelek | tak | tak | 56.0×7.0×7.0 | 2.5 | 52 | 0 h 13 min | 2.3 | 0.13 |
| suwak_sprzegla | tak | tak | 60.0×60.0×68.6 | 33.3 | 2055 | 1 h 41 min | 18.0 | 0.99 |
| tarcza_silnika | tak | tak | 60.0×60.0×14.6 | 27.7 | 555 | 1 h 14 min | 14.5 | 0.80 |
| tuleja_wejsciowa | tak | tak | 20.0×20.0×43.0 | 11.1 | 50 | 0 h 50 min | 7.8 | 0.43 |
| widelki_sprzegla | tak | tak | 108.0×18.6×3.4 | 6.1 | 3 | 0 h 25 min | 4.8 | 0.26 |

**Razem czesci (bez probek):** 472.8 cm³ bryly, 368 g, 29 h 3 min druku (jedna po drugiej), filament 20.22 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- dzwon: 240 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- kolo_zamachowe: 50 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- slupek_widelek: 52 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- suwak_sprzegla: 2055 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- tarcza_silnika: 555 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- tuleja_wejsciowa: 50 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci nowe: 12, pary: 390, kroki co 90 st., stany sprzegla: zalaczone i wylaczone (suwak -12 mm)
Najmniejsze luzy poza stykami:
  kolki_tarczy         / suwak_sprzegla        0.400 mm (przy 0 st, eng=1)
  suwak_sprzegla       / tarcza_silnika        0.400 mm (przy 0 st, eng=1)
  tarcza_silnika       / wal_lewa_zamach_m0    0.750 mm (przy 0 st, eng=1)
  plyta_dzwonu         / podest_silnika        1.250 mm (przy 0 st, eng=1)
  dzwon                / widelki_sprzegla      1.700 mm (przy 0 st, eng=1)
  kolki_tarczy         / pokrywa_rozrzadu      2.250 mm (przy 0 st, eng=1)
  kolki_tarczy         / kolo_rozrzadu         2.506 mm (przy 0 st, eng=1)
  slupek_widelek_1     / widelki_sprzegla      3.200 mm (przy 0 st, eng=1)
  slupek_widelek_2     / widelki_sprzegla      3.200 mm (przy 0 st, eng=1)
  dzwon                / miska                 3.250 mm (przy 0 st, eng=1)
  dzwon                / podest_silnika        3.250 mm (przy 0 st, eng=1)
  kolki_slupkow        / widelki_sprzegla      4.769 mm (przy 0 st, eng=1)
  dzwon                / suwak_sprzegla        5.997 mm (przy 0 st, eng=1)
  dzwon                / tarcza_silnika        6.597 mm (przy 0 st, eng=1)
  dzwon                / podstawa              6.750 mm (przy 0 st, eng=1)
WYNIK: brak kolizji
```

## Zestaw z ilościami (słupki ×2, reszta po 1)
Razem ok. 371 g, ok. 29 h 16 min, filament ok. 20,4 zł. Zastępuje `kolo_zamachowe` (v1.0) i `miska_olejowa` (v1.1). Nawisy: suwak 2055 mm² i tarcza 555 mm² to mostki nad przerwami między kłami (do ok. 15 mm), dzwon 240 mm² (nadlewy), pozostałe małe. Sprawdzenie ruchu: `wyjscie/sprawdz_ruchu.txt`, 720° co 90°, stany sprzęgła: załączone i wyłączone, brak kolizji.
