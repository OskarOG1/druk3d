# Przegląd silnika V8 + skrzynia + wydech (6.12.2026)

Zakres: main (PR #2, #3) + gałęzie rqyujb (v1.5-test, 8908959) i cc73jk (skrzynia v0.2, wydech v1.2; ac5be15). Nic w tych gałęziach nie zmieniano.
Metoda: forma-3d (clearance/bbox), PrusaSlicer 2.7.2 (ten sam profil co `ocena.py`), numpy na STL. Skrypty w `przeglad/`. Brak drukarki, więc to symulacja.

## Co jest w porządku (zweryfikowane)
- **Kolizje, pełny zespół** (v1.4 + skrzynia + wydech v1.2, 281 części, `sprawdz_pelny.py`): 15 konfiguracji (6 stanów skrzyni R/N/1-4 przy 0°, bieg 4 przy 90-630° co 90°, sprzęgło wył.) bez kolizji spoza listy styków. Zbiór przecinających się par jest identyczny we wszystkich stanach skrzyni. Dla v1.5 (4 kąty, bieg 4): nowe styki tylko zamierzone (waz_dolny–chłodnica/pompa, kołki pompy, koło pompy–wałek).
- **Zapłon:** z kodu (`cam_lift` + PSI + CAM_SHIFT) kolejność 1-5-4-2-6-3-7-8, odstępy równe 90°; okna ssania i wydechu dają ten sam moment zapłonu (spójne fazy) dla wszystkich 8 cylindrów (`okna_zaworow.py`). Okno zaworu ok. 221° wału (lift > 0,05 mm), nakładanie ok. 40° przy TDC wydechu.
- **Tłok–zawór:** 40 kątów wokół każdego TDC, 16 par: najmniejszy luz 6,7 mm (`tlok_zawor.py`).
- **Oś 70 mm:** TABLE_Z = −24, oś wału z = 46, AZ skrzyni = 70, zgodne. Zespół ma zero kolizji.
- **Stoły 3MF:** 27 stołów, wszystkie w 350×320 (maks. x 340, y 308), z ≤ 148, bez nakładania obiektów (`stoly.py`).
- **Czas i gramy:** powtórzone slicerem: blok_V 7 h 33 min / 91,3 g, kolektor 3 h 40 min / 45,8 g, zgodne z oceną. Sumy zestawów (np. wydech 384 g / 29,2 h) zgadzają się z tabelami.

## Problemy wg wagi
**1. WYSOKIE: nawisy kolektorów zbiorczych (wydech) niepoliczone rzetelnie.** `ocena.py` podaje 4019/4082 mm². Z rozbicia na STL (`nawisy.py`): 2253 mm² to ścianki <30° od poziomu, 1261 mm² 30-45°, 1253 mm² dokładnie 45°. Ok. 3500 mm² wymaga podpór albo zmiany orientacji. Ocena tylko mówi „sprawdź w slicerze". Wpływ: 2 kolektory (3 h 40 min każdy) mogą zawieść. Propozycja: sprawdzić w PrusaSlicer podgląd nawisów i podział kolektora na dwa pół-rury leżące płasko, albo próbka 1 kolektora.
**2. WYSOKIE: blok V (×4, 7,5 h każdy).** Potwierdzam rozbicie z `wywazenie`/oceny v10: 2711 mm² to ścianki dokładnie 45° (artefakt progu w `ocena.py`, do poprawy: próg 44,9° zamiast 45°), ale realnie <45° jest 793 mm²: 50 mm² płaskie sufity (0-1°), 162 mm² 1-30° (mostki/zwis), 581 mm² 30-45° (blok_V_czolo z v1.5: 49,9 / 192 / 592). Decyzja „bez podziału bloku" to nadal [założenie], bez próbki. `ocena.py` w v1.5 dalej wypisuje 1794 mm², więc narzędzie nie jest poprawione.
**3. ŚREDNIE: „wcisk" nie jest modelowany.** Styki pręt–tuleja, koło–wał i inne mają przekrycie 0 mm³ (intersect pusty; `PRESS = 0`). Prawdziwy wcisk zależy tylko od tolerancji druku (**[założenie]**). Skrzynia v0.2 dodaje zapas 4 mm osiowo, ale nie luz radialny. Przed pełnym drukiem potrzebne wyniki 4 próbek.
**4. ŚREDNIE: poprawka tulei tylko „w pamięci".** `skrzynia/model/mocowanie.py` łata silnik v1.2 w pamięci (TUL_L 47, X_GB0 −251,25). Pliki silnika i wydanie v1.2-test nadal mają tuleję 43 mm bez kieszeni i X_GB0 −247,25. Kto zbierze paczkę z samych wydań, dostanie niezgodne części. Do przeniesienia przez wątek silnika (jak sam wątek skrzyni zaznacza). Dodatkowo tuleja (obracana) styka się płasko ze ścianą skrzyni (0,0 mm luzu): tarcie przy kręceniu korbką, dać 0,5-1 mm.
**5. ŚREDNIE: wydech nie sprawdzany z v1.4/v1.5.** `silnik-wydech/model/sprawdz.py` używa v1.3 (270 części), bieg 4, 8 kątów. Mój pełny test z v1.4 i v1.5 nic nie znalazł, ale oficjalnego testu na pełnym zestawie brak. Zalecenie: podmienić `m13` na `m15`.
**6. ŚREDNIE: zestaw części nakłada się między wydaniami.** v1.0 zawiera stare koło zamachowe, v1.1 starą miskę, v1.4 osłonę wentylatora (zmienioną w v1.5), v1.0 blok_V ×4 (jeden zastąpiony przez blok_V_czolo w v1.5). Nie ma zbiorczej listy „co drukować". Moja suma bieżącego zestawu: ok. 2,7 kg i ok. 220 h na jednej drukarce, ok. 55 h na 4 FDM idealnie (profil ogólny PrusaSlicer, nie Bambu). Warto dodać `LISTA_CZESCI.md`.
**7. NISKIE: małe luzy w druku.** 0,1 mm (kołek tłumika–kolektor/tłumik, tuleja–suwak), 0,3 mm (kolektor wydechowy–kolektor zbiorczy, pompa–wspornik), 0,5 mm (kolektor ssący–termostat, termostat–pompa). Przy FDM ±0,2 mm te pary mogą się zlać. Wydruk próbek luzów jest jedyną weryfikacją.
**8. NISKIE: nagłówki ocen mają stary stół** (320×330×330 w v10, v12 i innych) mimo wydań na 350×320. Objętość kolektora w ocenie 100,7 cm³ a STL 102,0 cm³ (g i czas zgodne).
**9. NISKIE: gabaryt całości nieudokumentowany.** Dokumenty mówią „ok. 505 mm" (interfejs v1.2). Z bbox pełnego zespołu: ok. 643 × 305 × 240 mm (x −388…255, y ±152 przez wydech, bez v1.5). Wymaga podstawy większej niż stół 350×320.

## Co poprawić najpierw
1. Nawisy kolektorów (pkt 1) i bloku (pkt 2): podgląd w PrusaSlicer + próbka (po 1 szt.), poprawka progu w `ocena.py`.
2. Przenieść poprawkę tulei do plików silnika i dodać luz osiowy 0,5-1 mm (pkt 4); odświeżyć wydania.
3. Test wydechu na v1.5 i lista części do druku (pkt 5, 6).
4. Próbki luzów i wcisków (pkt 3, 7) jako jedyny sposób zamknięcia założeń.
