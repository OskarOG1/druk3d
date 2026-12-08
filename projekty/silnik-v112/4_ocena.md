# Ocena: silnik-v112

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| korbka | tak | tak | 37.5×18.0×79.5 | 8.1 | 14 | 1 h 13 min | 7.6 | 0.42 |

**Razem czesci (bez probek):** 8.1 cm³ bryly, 8 g, 1 h 13 min druku (jedna po drugiej), filament 0.42 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- korbka: 14 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci nowe w scenie: 1, kroki co 90 st. (0-630), caly zespol: silnik + skrzynia (bieg 5) + wydech.
Najmniejsze luzy (poza zamierzonymi stykami):
  korbka                     / podstawa                    1.000 mm (przy 0 st)
  blok_V_m3                  / korbka                      1.005 mm (przy 0 st)
  korbka                     / pompa_wody                  2.300 mm (przy 180 st)
  kolki_m3                   / korbka                      3.000 mm (przy 90 st)
  korbka                     / pasek                       3.300 mm (przy 180 st)
  kolo_pompy                 / korbka                      4.800 mm (przy 180 st)
  korbka                     / miska                      11.500 mm (przy 0 st)
  korbka                     / waz_dolny                  16.568 mm (przy 270 st)
WYNIK: brak kolizji
```

## Dostęp ręką do kulki korbki (narzedzia/dostep_korbki.py, ARM 22 mm)
```
v1.11 (kulka x=162,5):
0 wolny promien 39.9 plyta_stojaka | {'plus_y': (0.0, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (9.5, 'walek_rozrzadu'), 'minus_z': (0.0, 'plyta_stojaka')}
30 wolny promien 33.9 podstawka_alternatora | {'plus_y': (0.0, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (10.8, 'walek_rozrzadu'), 'minus_z': (0.0, 'plyta_stojaka')}
60 wolny promien 25.8 podstawka_alternatora | {'plus_y': (8.0, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (2.9, 'alternator'), 'minus_z': (0.0, 'plyta_stojaka')}
90 wolny promien 22.9 podstawka_alternatora | {'plus_y': (13.5, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (0.0, 'alternator'), 'minus_z': (0.0, 'plyta_stojaka')}
120 wolny promien 25.8 podstawka_alternatora | {'plus_y': (13.5, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (2.9, 'alternator'), 'minus_z': (0.0, 'plyta_stojaka')}
150 wolny promien 24.0 pasek | {'plus_y': (13.5, 'waz_dolny'), 'minus_y': (0.0, 'alternator'), 'plus_z': (5.4, 'waz_gorny'), 'minus_z': (6.6, 'plyta_stojaka')}
180 wolny promien 22.0 kolo_pompy | {'plus_y': (13.5, 'waz_dolny'), 'minus_y': (0.0, 'alternator'), 'plus_z': (2.5, 'waz_gorny'), 'minus_z': (9.5, 'plyta_stojaka')}
210 wolny promien 24.4 kolo_pompy | {'plus_y': (13.5, 'waz_dolny'), 'minus_y': (0.0, 'alternator'), 'plus_z': (5.4, 'waz_gorny'), 'minus_z': (6.6, 'plyta_stojaka')}
240 wolny promien 31.6 pasek | {'plus_y': (13.5, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (13.7, 'waz_gorny'), 'minus_z': (0.0, 'plyta_stojaka')}
270 wolny promien 32.1 waz_dolny | {'plus_y': (13.5, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (16.8, 'walek_rozrzadu'), 'minus_z': (0.0, 'plyta_stojaka')}
300 wolny promien 30.9 waz_dolny | {'plus_y': (8.0, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (14.9, 'walek_rozrzadu'), 'minus_z': (0.0, 'plyta_stojaka')}
330 wolny promien 35.1 waz_dolny | {'plus_y': (0.0, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (10.8, 'walek_rozrzadu'), 'minus_z': (0.0, 'plyta_stojaka')}

v1.12 (kulka x=187,5):
0 wolny promien 26.1 oslona_wentylatora | {'plus_y': (0.0, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (16.5, 'kolek_wentylatora'), 'minus_z': (0.0, 'plyta_stojaka')}
30 wolny promien 25.4 oslona_wentylatora | {'plus_y': (0.0, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (11.0, 'alternator'), 'minus_z': (0.0, 'plyta_stojaka')}
60 wolny promien 25.8 podstawka_alternatora | {'plus_y': (8.0, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (2.9, 'alternator'), 'minus_z': (0.0, 'plyta_stojaka')}
90 wolny promien 22.9 podstawka_alternatora | {'plus_y': (16.5, 'oslona_wentylatora'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (0.0, 'alternator'), 'minus_z': (0.0, 'plyta_stojaka')}
120 wolny promien 25.8 podstawka_alternatora | {'plus_y': (16.5, 'oslona_wentylatora'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (2.9, 'alternator'), 'minus_z': (0.0, 'plyta_stojaka')}
150 wolny promien 26.6 oslona_wentylatora | {'plus_y': (16.5, 'oslona_wentylatora'), 'minus_y': (0.0, 'alternator'), 'plus_z': (5.4, 'waz_gorny'), 'minus_z': (6.6, 'plyta_stojaka')}
180 wolny promien 25.4 oslona_wentylatora | {'plus_y': (16.5, 'oslona_wentylatora'), 'minus_y': (0.0, 'alternator'), 'plus_z': (2.5, 'waz_gorny'), 'minus_z': (9.5, 'plyta_stojaka')}
210 wolny promien 26.6 oslona_wentylatora | {'plus_y': (16.5, 'oslona_wentylatora'), 'minus_y': (0.0, 'alternator'), 'plus_z': (5.4, 'waz_gorny'), 'minus_z': (6.6, 'plyta_stojaka')}
240 wolny promien 28.9 wentylator | {'plus_y': (16.5, 'oslona_wentylatora'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (13.7, 'waz_gorny'), 'minus_z': (0.0, 'plyta_stojaka')}
270 wolny promien 29.0 wentylator | {'plus_y': (16.5, 'oslona_wentylatora'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (16.5, 'oslona_wentylatora'), 'minus_z': (0.0, 'plyta_stojaka')}
300 wolny promien 25.8 oslona_wentylatora | {'plus_y': (8.0, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (16.5, 'oslona_wentylatora'), 'minus_z': (0.0, 'plyta_stojaka')}
330 wolny promien 25.4 oslona_wentylatora | {'plus_y': (0.0, 'waz_dolny'), 'minus_y': (0.0, 'podstawka_alternatora'), 'plus_z': (16.5, 'oslona_wentylatora'), 'minus_z': (0.0, 'plyta_stojaka')}
```
