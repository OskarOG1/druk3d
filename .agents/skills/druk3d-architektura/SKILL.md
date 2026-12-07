---
name: druk3d-architektura
description: Etap 2 procesu druk3d v2. Definiuje moduły, układ współrzędnych, porty połączeń i globalne tolerancje w interfejsy.json oraz architektura.md, a następnie weryfikuje je przez narzedzia/kontrakt.py. Użyj po etapie opis lub przy zmianie styków między modułami.
---

# Etap 2: Architektura i interfejsy (`architektura`)

## Warunek
`python narzedzia/status.py sprawdz <projekt> architektura` zwraca `OK`.

## Procedura
1. `python narzedzia/status.py ustaw <projekt> architektura "w pracy"`
2. Zaprojektuj podział na moduły i globalny układ współrzędnych (oś wału, oś pionowa `Z`, poziom stołu `Z = 0.0`, wymiary stołu `stol_mm`).
3. Zapisz `projekty/<projekt>/interfejsy.json` zgodnie ze schematem `narzedzia/kontrakt.py`:
   - `wersja`, `projekt`, `globalne` (`stol_mm`, `uklad_wspolrzednych`, `tolerancje_bazowe_mm`);
   - `moduly`: lista modułów z wersjami;
   - `porty`: dla każdego styku zdefiniuj `id`, `para_z`, `typ` (`wal_szesciokat`, `kolki_ustalajace`, `flansza`, `styk_osiowy`), `rola` (`dawca`/`biorca`), `modul`, `pozycja` `[x, y, z]`, `os` `[ux, uy, uz]`, `srednica`, `pasowanie` (`wcisk`/`luz`/`obrot`/`szesciokat`), `luz_nominalny`, `luz_osiowy`.
4. Zapisz `projekty/<projekt>/architektura.md`: opis modułów, tabelę portów, budżet luzów osiowych i analizę ryzyk kolizji/styków.
5. Zweryfikuj kontrakt:
   `python narzedzia/kontrakt.py sprawdz <projekt>`
   Wszystkie pary portów muszą być współosiowe, zgodne średnicą i bez niekontrolowanego przesunięcia osiowego.
6. `python narzedzia/status.py ustaw <projekt> architektura "gotowy"`, lokalny commit. Przejdź do etapu 3 (`druk3d-material-fizyka`) bez pytania o zatwierdzenie.
