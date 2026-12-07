---
name: druk3d-material-fizyka
description: Etap 3 procesu druk3d v2. Dobiera materiały i orientację druku z uwzględnieniem anizotropii FDM (XY vs Z), liczy zginanie, skręcanie, kompozyty z wkładką stalową, docisk kołków i pełzanie za pomocą narzedzia/fizyka.py. Zapisuje obciazenia.json i 2_materialy_fizyka.md.
---

# Etap 3: Materiał i fizyka (`material_fizyka`)

## Warunek
`python narzedzia/status.py sprawdz <projekt> material_fizyka` zwraca `OK`.

## Procedura
1. `python narzedzia/status.py ustaw <projekt> material_fizyka "w pracy"`
2. Przygotuj `projekty/<projekt>/obciazenia.json` opisujący:
   - przypadki obciążeń roboczych (siły `sila_N`, ramiona `L_mm`, momenty `moment_Nmm`, przekroje, temperatura `temperatura_C`, obciążenie stałe/zmienne);
   - warianty porównawcze materiałów i orientacji (np. `PLA` pionowo `Z`, `PLA` poziomo `XY`, `PETG` poziomo `XY`, kompozyt `PETG + STAL_KOLKI`);
   - warunki brzegowe do późniejszej weryfikacji 3D FEA (`utwierdzenie`, `obciazenie`, `os_druku`).
3. Uruchom analizę fizyki:
   `python narzedzia/fizyka.py analizuj projekty/<projekt>/obciazenia.json --out projekty/<projekt>/wyjscie/raporty/raport_fizyka.json`
   oraz sprawdź wyzwalacze:
   - `pułapka osi Z`: gdy orientacja druku to `Z`, spada dopuszczalne naprężenie do `sigma_z_MPa` (`PLA`: 22 MPa, `PETG`: 30 MPa);
   - `wymaga_wkladki_stalowej`: czy wymagany jest kołek stalowy (`zginanie_kompozyt()`);
   - `wymaga_fea`: czy wymagana jest pełna analiza MES 3D w etapie 6.
4. Zapisz `projekty/<projekt>/2_materialy_fizyka.md` z tabelą porównawczą (`SF_XY`, `SF_Z`, ugięcie, pełzanie, rekomendacja materiału i orientacji druku, wymagane obrysy/wypełnienie).
   Cel minimalny dla konfiguracji rekomendowanej: **$SF_{XY} \ge 2.0$** oraz **$SF_Z \ge 2.0$**.
5. `python narzedzia/status.py ustaw <projekt> material_fizyka "gotowy"`, lokalny commit. Przejdź do etapu 4 (`druk3d-model`).
