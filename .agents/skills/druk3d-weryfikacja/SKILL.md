---
name: druk3d-weryfikacja
description: Etap 6 procesu druk3d v2. Uruchamia analizę 3D FEA (fea.py), generuje kompletną wizualizację inżynierską (wizualizuj.py: mapa nawisów, przekroje, złożenie/rozstrzelony, wykresy SF/kinematyki, GLB i offline HTML), weryfikuje kontrakt i odpala testy pytest.
---

# Etap 6: Weryfikacja inżynierska i wizualizacja (`weryfikacja`)

## Warunek
`python narzedzia/status.py sprawdz <projekt> weryfikacja` zwraca `OK`.

## Procedura
1. `python narzedzia/status.py ustaw <projekt> weryfikacja "w pracy"`
2. **Kontrakt interfejsów:**
   `python narzedzia/kontrakt.py sprawdz <projekt>`
3. **Analiza 3D FEA** (dla części krytycznych wskazanych w `obciazenia.json` / `2_materialy_fizyka.md`):
   `python narzedzia/fea.py --konfig projekty/<projekt>/obciazenia.json --czesc korbka --out projekty/<projekt>/wyjscie/raporty/wynik_fea.json --out-png projekty/<projekt>/wyjscie/raporty/fea_korbka.png`
   Sprawdź:
   - `wynik_fea.json` ma `"zaliczony": true`, `SF_XY >= 2.0`, `SF_Z >= 2.0` dla rekomendowanej orientacji;
   - jeśli `ccx` nie jest zainstalowany, `fea.py` używa wbudowanego solvera `scikit-fem` i zapisuje czytelny komunikat w `komunikat`.
4. **Wizualizacja inżynierska:**
   `python narzedzia/wizualizuj.py <projekt> --co wszystko`
   Obejrzyj wygenerowane pliki w `wyjscie/podglad/`:
   - `mapa_nawisow_*.png` (3 pasma: `0-1°`, `1-30°`, `30-44.9°`);
   - `przekroj_*.png` (przekrój wewnętrznych otworów, sześciokątów i wkładki stalowej);
   - `zlozenie.png` oraz `rozstrzelony.png`;
   - `wykres_sf.png` oraz `wykres_kinematyka.png`;
   - `podglad_3d.glb` oraz standalone `podglad_3d.html`.
5. **Piramida testów `pytest`:**
   - `python -m pytest -m unit`
   - `python -m pytest -m geom`
   - `python -m pytest -m integration`
   - `python -m pytest -m fea`
6. Jeśli któryś warunek nie przechodzi (np. nawis `<30°`, kolizja lub `SF < 2.0`), wróć do etapu 3, 4 lub 5.
7. `python narzedzia/status.py ustaw <projekt> weryfikacja "gotowy"`, lokalny commit. Przejdź do etapu 7 (`druk3d-ocena-wydanie`).
