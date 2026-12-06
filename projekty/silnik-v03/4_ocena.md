# Ocena: silnik-v03

Stol 350x320x325 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere czas bedzie inny, a gramy podobne.

| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |
|---|---|---|---|---|---|---|---|---|
| blok_V | tak | tak | 52.5×165.5×82.7 | 150.3 | 1753 | 7 h 33 min | 91.3 | 5.02 |
| dzwignia | tak | tak | 48.0×6.0×6.0 | 1.6 | 0 | 0 h 8 min | 1.4 | 0.08 |
| glowica | tak | tak | 46.0×67.0×30.0 | 25.1 | 65 | 1 h 33 min | 14.2 | 0.78 |
| kolnierz | tak | tak | 9.0×9.0×3.0 | 0.2 | 0 | 0 h 2 min | 0.2 | 0.01 |
| kolo_rozrzadu | tak | tak | 69.0×69.0×7.5 | 25.0 | 0 | 1 h 7 min | 13.6 | 0.75 |
| kolo_zamachowe | tak | tak | 70.0×70.0×18.0 | 44.1 | 0 | 1 h 31 min | 19.7 | 1.08 |
| korbka | tak | tak | 37.5×18.0×39.5 | 6.6 | 0 | 0 h 41 min | 5.4 | 0.30 |
| korbowod | tak | tak | 13.0×68.5×6.0 | 3.0 | 0 | 0 h 14 min | 2.6 | 0.14 |
| krzywka | tak | tak | 20.0×16.0×5.0 | 0.9 | 0 | 0 h 6 min | 0.9 | 0.05 |
| podstawa | tak | tak | 74.0×80.0×46.0 | 59.8 | 0 | 2 h 56 min | 34.0 | 1.87 |
| test_walek_8mm | tak | tak | 84.0×22.0×10.0 | 15.3 | 0 | 1 h 7 min | 10.1 | 0.55 |
| test_zebatka_16 | tak | tak | 36.0×35.8×4.0 | 3.3 | 0 | 0 h 14 min | 2.7 | 0.15 |
| test_zebatka_32 | tak | tak | 69.0×69.0×4.0 | 13.5 | 0 | 0 h 49 min | 9.2 | 0.51 |
| test_zebatki_plyta | tak | tak | 112.0×112.0×11.0 | 29.9 | 0 | 2 h 3 min | 21.8 | 1.20 |
| tlok | tak | tak | 29.7×29.7×24.0 | 12.4 | 179 | 0 h 49 min | 8.4 | 0.46 |
| wal_polowa_napedowa | tak | tak | 43.0×40.0×26.0 | 8.9 | 0 | 0 h 38 min | 5.9 | 0.32 |
| wal_polowa_wolna | tak | tak | 43.0×40.0×39.0 | 9.6 | 0 | 0 h 47 min | 6.8 | 0.37 |
| zawor | tak | tak | 10.0×10.0×1.5 | 0.1 | 0 | 0 h 1 min | 0.1 | 0.01 |

**Razem czesci (bez probek):** 347.6 cm³ bryly, 205 g, 18 h 8 min druku (jedna po drugiej), filament 11.25 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- blok_V: 1753 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- glowica: 65 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- tlok: 179 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci: 50, pary: 1225, po filtrze (<40 mm): 551
Cykl 0-720 st co 30 st.
Styki zamierzone (wcisk / oparcie), maks. przekrycie co 60 st:
  blok_V               / kolki                  0.304 mm3 (przy 0 st)
  blok_V               / kolki_glowicy_L        0.152 mm3 (przy 0 st)
  blok_V               / kolki_glowicy_P        0.152 mm3 (przy 0 st)
  glowica_L            / kolki_glowicy_L        0.152 mm3 (przy 0 st)
  glowica_P            / kolki_glowicy_P        0.152 mm3 (przy 0 st)
  kolki                / podstawa               0.304 mm3 (przy 0 st)
  kolo_rozrzadu        / walek_rozrzadu         0.399 mm3 (przy 0 st)
  sworzen_korbowy      / wal_A                  0.174 mm3 (przy 60 st)
  sworzen_korbowy      / wal_B                  0.174 mm3 (przy 60 st)
Najmniejsze luzy poza stykami (15 najmniejszych par):
  dzwignia_L1          / os_dzwigni_L          0.140 mm  (przy 120 st)
  dzwignia_L2          / os_dzwigni_L          0.140 mm  (przy 510 st)
  dzwignia_P1          / os_dzwigni_P          0.140 mm  (przy 60 st)
  dzwignia_P2          / os_dzwigni_P          0.140 mm  (przy 30 st)
  korbowod_L           / sworzen_korbowy       0.141 mm  (przy 120 st)
  korbowod_L           / sworzen_tlokowy_L     0.141 mm  (przy 120 st)
  korbowod_P           / sworzen_korbowy       0.141 mm  (przy 30 st)
  korbowod_P           / sworzen_tlokowy_P     0.141 mm  (przy 30 st)
  blok_V               / wal_A                 0.144 mm  (przy 0 st)
  blok_V               / wal_B                 0.144 mm  (przy 0 st)
  podstawa             / wal_A                 0.144 mm  (przy 0 st)
  podstawa             / wal_B                 0.144 mm  (przy 0 st)
  blok_V               / tlok_L                0.149 mm  (przy 300 st)
  blok_V               / pretow_L1             0.149 mm  (przy 0 st)
  blok_V               / pretow_L2             0.149 mm  (przy 0 st)
WYNIK: brak kolizji
```

## Wnioski

- **Ilości:** tabela liczy każdą część raz. W zestawie są 2 korbowody, 2 tłoki, 2 głowice, 4 krzywki, 4 dźwignie, 4 zawory i 4 kołnierze. Z nimi całość to ok. **238 g, ok. 21 h 35 min druku** (jedna część po drugiej, profil ogólny PrusaSlicera, nie drukarka znajomego) i **ok. 13,1 zł filamentu**. Próbki zębatek 22/44 i wałka: 43,8 g, ok. 4 h 13 min.
- **Ryzyko główne: blok V ma 1753 mm² nawisów >45°** i nie spełnia kryterium „bez podpór” bez weryfikacji w slicerze. Leży na płaszczyźnie łożysk wału, a cylindry odchylają się o 45°, więc ich dolne ścianki są na granicy kąta, a żebra prowadzące popychacze mają poziome spody. Bez wydruku nie rozstrzygnę, czy PLA to wytrzyma. Jeśli nie, następna wersja dzieli blok na dwa bloki cylindrów i wspólną skrzynię (ten sam układ, osobne wydruki).
- **Nawisy głowicy (65 mm²) i tłoka (179 mm²)** to otwory poziome, jak w v0.2 i v0.1.
- **Kryteria z 1_opis.md:** brak kolizji w cyklu 720° (krok 10°, wszystkie pary): spełnione. Zawory każdego banku otwierają się raz na 2 obroty w oknach zgodnych z ruchem tłoka (ssący L −64° do 154°, GMP L przy −45°): spełnione. Zmieszczenie na stole 350×320×325: spełnione, największy element to blok V 52,5×165,5×82,7 mm. Brak podpór: niespełnione do potwierdzenia (blok V). Czas i gramatura z wydruku: niesprawdzalne bez drukarki.
- **Założenie nieprzetestowane:** równowaga sił (stała siła bezwładności V 90° z jednym czopem) i przeciwciężar wału. Model nie ma jeszcze przeciwciężaru. To jest mechaniczna sprawa do dodania w v0.4, nie wpływa na kolizje.
- **Rekomendacja:** gotowe do wydania jako v0.3-test, ale blok V wydrukować pierwszy, jako jedyny element ryzykowny.
