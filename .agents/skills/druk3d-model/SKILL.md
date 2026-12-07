---
name: druk3d-model
description: Etap 4 procesu druk3d v2. Buduje parametryczny model 3D w build123d (OCCT) z obsługą trybów --tryb lekki (szybki STL+GLB) oraz --tryb produkcyjny (STEP+gęsty STL+GLB) i generuje wyjscie/manifest.json. Starsze projekty forma-3d pozostają kompatybilne.
---

# Etap 4: Model 3D (`model`)

## Warunek
`python narzedzia/status.py sprawdz <projekt> model` zwraca `OK`.

## Zasady modelowania (`build123d`)
- Jedno źródło prawdy: `projekty/<projekt>/model/generuj.py` z parametrami na górze pliku (zgodnymi ze `spec.json` i `interfejsy.json`).
- Obsługa dwóch trybów CLI:
  - `--tryb lekki`: zgrubne STL + GLB do szybkiej iteracji;
  - `--tryb produkcyjny`: gęste STL + STEP (BREP do dokładnego FEA) + GLB + złożenie STEP/GLB.
- Każda część drukowana (`"kupna": false`) leży w orientacji druku na `z_min == 0.0`, mieści się na stole z `interfejsy.json` i jest szczelna (watertight).
- Unikaj nawisów `< 30°` od poziomu:
  - otwory poziome z profilem kroplowym `45°` (teardrop apex);
  - poziome wałki z płaską/sfazowaną pod kątem `45°` dolną krawędzią;
  - przejścia średnic z fazami `45°` zamiast półek `0°`;
  - zaokrąglenia (`fillet`) u nasady obciążonych ramion przeciw spiętrzeniom naprężeń.
- Części kupne (np. `kolek_stalowy`) modeluj w złożeniu/STEP/GLB i oznaczaj `"kupna": true` w `wyjscie/manifest.json`.
- Generator musi zapisywać `projekty/<projekt>/wyjscie/manifest.json` zgodny z kontraktem systemu v2 (`backend: "build123d"`, `tryb`, `stol_mm`, `czesci[]`).

## Procedura
1. `python narzedzia/status.py ustaw <projekt> model "w pracy"`
2. Napisz `projekty/<projekt>/model/generuj.py` i uruchom:
   `python projekty/<projekt>/model/generuj.py --tryb produkcyjny`
3. Sprawdź, czy wygenerowały się `wyjscie/manifest.json`, `wyjscie/stl/*.stl`, `wyjscie/step/*.step`, `wyjscie/glb/*.glb` oraz `wyjscie/zlozenie/*`.
4. `python narzedzia/status.py ustaw <projekt> model "gotowy"`, lokalny commit. Przejdź do etapu 5 (`druk3d-polaczenia`).
