# Ocena: silnik-v10

Stol 320x330x330 mm, PLA 1,24 g/cm³, wypelnienie 15%, 3 obrysy, warstwa 0,2 mm, filament 55 zł/kg.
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
| lacznik | tak | tak | 14.0×14.0×15.0 | 1.4 | 58 | 0 h 20 min | 1.9 | 0.10 |
| podstawa | tak | tak | 256.8×80.0×46.0 | 221.1 | 0 | 10 h 47 min | 123.6 | 6.80 |
| test_walek_8mm | tak | tak | 84.0×22.0×10.0 | 15.3 | 0 | 1 h 7 min | 10.1 | 0.55 |
| test_zebatka_16 | tak | tak | 36.0×35.8×4.0 | 3.3 | 0 | 0 h 14 min | 2.7 | 0.15 |
| test_zebatka_32 | tak | tak | 69.0×69.0×4.0 | 13.5 | 0 | 0 h 49 min | 9.2 | 0.51 |
| test_zebatki_plyta | tak | tak | 112.0×112.0×11.0 | 29.9 | 0 | 2 h 3 min | 21.8 | 1.20 |
| tlok | tak | tak | 29.7×29.7×24.0 | 12.4 | 179 | 0 h 49 min | 8.4 | 0.46 |
| wal_lewa_lacz | tak | tak | 43.0×40.0×23.0 | 8.7 | 0 | 0 h 36 min | 5.7 | 0.31 |
| wal_lewa_lacz_d30 | tak | tak | 43.0×40.0×23.0 | 8.7 | 0 | 0 h 36 min | 5.7 | 0.31 |
| wal_lewa_zamach | tak | tak | 43.0×40.0×39.0 | 9.6 | 0 | 0 h 47 min | 6.8 | 0.37 |
| wal_prawa_korbka | tak | tak | 43.0×40.0×26.0 | 8.9 | 0 | 0 h 38 min | 5.9 | 0.32 |
| wal_prawa_lacz | tak | tak | 43.0×40.0×23.0 | 8.7 | 0 | 0 h 36 min | 5.7 | 0.31 |
| wal_prawa_lacz_d30 | tak | tak | 43.0×40.0×23.0 | 8.7 | 0 | 0 h 36 min | 5.7 | 0.31 |
| zawor | tak | tak | 10.0×10.0×1.5 | 0.1 | 0 | 0 h 1 min | 0.1 | 0.01 |

**Razem czesci (bez probek):** 545.1 cm³ bryly, 319 g, 28 h 41 min druku (jedna po drugiej), filament 17.53 zł.

Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.

## Uwagi

- blok_V: 1753 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- glowica: 65 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- lacznik: 58 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.
- tlok: 179 mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.

## Ruch i kolizje (model/sprawdz.py)

```
Czesci: 188, pary: 11322, po filtrze (<40 mm): 2898
Cykl 0-720 st co 60 st.
Styki zamierzone (wcisk / oparcie), maks. przekrycie co 60 st:
  blok_V_m0            / kolki_glowicy_L_m0     0.152 mm3 (przy 0 st)
  blok_V_m0            / kolki_glowicy_P_m0     0.152 mm3 (przy 0 st)
  blok_V_m0            / kolki_m0               0.304 mm3 (przy 0 st)
  blok_V_m1            / kolki_glowicy_L_m1     0.152 mm3 (przy 0 st)
  blok_V_m1            / kolki_glowicy_P_m1     0.152 mm3 (przy 0 st)
  blok_V_m1            / kolki_m1               0.304 mm3 (przy 0 st)
  blok_V_m2            / kolki_glowicy_L_m2     0.152 mm3 (przy 0 st)
  blok_V_m2            / kolki_glowicy_P_m2     0.152 mm3 (przy 0 st)
  blok_V_m2            / kolki_m2               0.304 mm3 (przy 0 st)
  blok_V_m3            / kolki_glowicy_L_m3     0.152 mm3 (przy 0 st)
  blok_V_m3            / kolki_glowicy_P_m3     0.152 mm3 (przy 0 st)
  blok_V_m3            / kolki_m3               0.304 mm3 (przy 0 st)
  glowica_L_m0         / kolki_glowicy_L_m0     0.152 mm3 (przy 0 st)
  glowica_L_m1         / kolki_glowicy_L_m1     0.152 mm3 (przy 0 st)
  glowica_L_m2         / kolki_glowicy_L_m2     0.152 mm3 (przy 0 st)
  glowica_L_m3         / kolki_glowicy_L_m3     0.152 mm3 (przy 0 st)
  glowica_P_m0         / kolki_glowicy_P_m0     0.152 mm3 (przy 0 st)
  glowica_P_m1         / kolki_glowicy_P_m1     0.152 mm3 (przy 0 st)
  glowica_P_m2         / kolki_glowicy_P_m2     0.152 mm3 (przy 0 st)
  glowica_P_m3         / kolki_glowicy_P_m3     0.152 mm3 (przy 0 st)
  kolki_m0             / podstawa               0.304 mm3 (przy 0 st)
  kolki_m1             / podstawa               0.304 mm3 (przy 0 st)
  kolki_m2             / podstawa               0.304 mm3 (przy 0 st)
  kolki_m3             / podstawa               0.304 mm3 (przy 0 st)
  kolo_rozrzadu        / walek_rozrzadu         0.399 mm3 (przy 0 st)
  sworzen_korbowy_m0   / wal_lewa_zamach_m0     0.174 mm3 (przy 60 st)
  sworzen_korbowy_m0   / wal_prawa_lacz_m0      0.174 mm3 (przy 60 st)
  sworzen_korbowy_m1   / wal_lewa_lacz_d30_m1   0.174 mm3 (przy 60 st)
  sworzen_korbowy_m1   / wal_prawa_lacz_d30_m1   0.174 mm3 (przy 60 st)
  sworzen_korbowy_m2   / wal_lewa_lacz_d30_m2   0.174 mm3 (przy 60 st)
  sworzen_korbowy_m2   / wal_prawa_lacz_d30_m2   0.174 mm3 (przy 60 st)
  sworzen_korbowy_m3   / wal_lewa_lacz_m3       0.174 mm3 (przy 60 st)
  sworzen_korbowy_m3   / wal_prawa_korbka_m3    0.174 mm3 (przy 60 st)
Najmniejsze luzy poza stykami (15 najmniejszych par):
  dzwignia_L1_m0       / os_dzwigni_L_m0       0.140 mm  (przy 120 st)
  dzwignia_L1_m1       / os_dzwigni_L_m1       0.140 mm  (przy 240 st)
  dzwignia_L1_m2       / os_dzwigni_L_m2       0.140 mm  (przy 420 st)
  dzwignia_L1_m3       / os_dzwigni_L_m3       0.140 mm  (przy 300 st)
  dzwignia_L2_m0       / os_dzwigni_L_m0       0.140 mm  (przy 660 st)
  dzwignia_L2_m1       / os_dzwigni_L_m1       0.140 mm  (przy 60 st)
  dzwignia_L2_m2       / os_dzwigni_L_m2       0.140 mm  (przy 240 st)
  dzwignia_L2_m3       / os_dzwigni_L_m3       0.140 mm  (przy 120 st)
  dzwignia_P1_m0       / os_dzwigni_P_m0       0.140 mm  (przy 60 st)
  dzwignia_P1_m1       / os_dzwigni_P_m1       0.140 mm  (przy 480 st)
  dzwignia_P1_m2       / os_dzwigni_P_m2       0.140 mm  (przy 660 st)
  dzwignia_P1_m3       / os_dzwigni_P_m3       0.140 mm  (przy 600 st)
  dzwignia_P2_m0       / os_dzwigni_P_m0       0.140 mm  (przy 600 st)
  dzwignia_P2_m1       / os_dzwigni_P_m1       0.140 mm  (przy 300 st)
  dzwignia_P2_m2       / os_dzwigni_P_m2       0.140 mm  (przy 480 st)
WYNIK: brak kolizji
```

## Zestaw V8 z ilościami (bez próbek)
107 części drukowanych (blok_V ×4). Razem ok. 824 g, ok. 75 h 39 min (jedna po drugiej, profil ogólny), filament ok. 45,3 zł. Sprawdzenie ruchu: `wyjscie/sprawdz_ruchu.txt` (brak kolizji). Stół w tej ocenie to stary profil 320×330, stoły 3MF w wydaniu są pod 350×320 i sprawdzone.

## Nawisy bloku V: korekta i decyzja (6.12.2026)
- `ocena.py` liczy ścianki skierowane w dół z normalną z < -cos45° (progiem 0,7071). Ścianki o dokładnie 45° (tuby banków pod 45°) wpadają tu przez błąd zaokrąglenia: z 3205 mm² (analiza float32 na STL) ok. 2412 mm² to ścianki 45,0°, czyli drukowalne.
- Ścianki naprawdę stromsze niż 45° od pionu (próg z < -0,72): **ok. 724-793 mm²** na blok (przy progu 0,75: 724 mm²). Rozkład: ok. 508 mm² to ścianki 50-70° od pionu (nachylone 20-40° od poziomu), ok. 97 mm² to 70-85° od pionu, ok. 82 mm² to prawie płaskie sufity (0-5° od poziomu, np. wierzchy otworów, do mostkowania). Obszar: z 4-55 mm, y ±45 mm (dolne łuki tub, okno popychaczy, żebro).
- Wartość `ocena.py` (1753 mm²) jest więc zawyżona o ścianki 45°; wartość miarodajna to ok. 724 mm² na blok (jeden blok na moduł, 4 sztuki).
- Obrót bloku wokół X, Y, Z co 15° nie zmniejsza nawisów (min. ok. 2496 mm² wg progu 0,7071), więc orientacja druku zostaje.
- **Decyzja:** podział bloku na skrzynię i bloki cylindrów nie jest potrzebny. Zysk to co najwyżej ok. 724 mm² nawisów, z czego większość 50-70° od pionu; sufity płaskie to ok. 82 mm² mostków. Czy PLA to wytrzyma bez podpór, to **[założenie]**, brak drukarki. Podział do rozważenia dopiero, gdy wydruk bloku wykaże defekty.
