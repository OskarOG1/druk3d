---
name: druk3d-polaczenia
description: Etap 5 procesu druk3d v2. Projektuje połączenia, retencję osiową (eliminującą samoczynne zsuwanie), pasowania wciskowe i obrotowe oraz szybkie próbki test_*.stl, zapisując dokumentację w 3_polaczenia.md.
---

# Etap 5: Połączenia i próbki (`polaczenia`)

## Warunek
`python narzedzia/status.py sprawdz <projekt> polaczenia` zwraca `OK`.

## Procedura
1. `python narzedzia/status.py ustaw <projekt> polaczenia "w pracy"`
2. Wypisz każde połączenie z `interfejsy.json` oraz połączenia wewnętrzne (np. kołek wzmacniający w korbce): części, rodzaj, rozbieralność, przenoszone obciążenia.
3. Dobierz wartości startowe pasowań (z uwzględnieniem korekty materiału z `narzedzia/materialy.json`) i oznacz je jako **[założenie]**, dopóki nie zostaną zmierzone na próbkach:
   - kołek stalowy obrotowy: `Ø + 0.2 / 0.3 / 0.4` mm;
   - kołek stalowy na wcisk: `Ø - 0.1 / 0.0` mm (uwaga: w kruchym PLA wcisk wymaga ostrożności, sprawdź `fizyka.gniazdo_kolka()`);
   - czop drukowany w łożysku: `Ø + 0.2 / 0.3 / 0.4` mm;
   - sześciokąt przenoszący moment: `rozstaw + 0.1 / 0.2 / 0.3` mm.
4. **Retencja osiowa:** każde połączenie ślizgowe lub sześciokątne pracujące pod obciążeniem musi mieć mechaniczne zabezpieczenie przed zsunięciem (kołnierz, śruba poprzeczna M3, zawleczka lub kołek ustalający) — nigdy samo tarcie bez ogranicznika.
5. Dodaj do `model/generuj.py` generowanie próbek w `wyjscie/probki/test_*.stl` (wygrawerowane wartości luzów/wcisków, testujące zarówno otwory pionowe, jak i poziome).
6. Napisz `projekty/<projekt>/3_polaczenia.md` zawierający:
   - tabelę połączeń z kolumną `[dane]/[założenie]`;
   - tabelę retencji osiowej;
   - opis próbek i tabelę wyników pomiarowych (do wypełnienia po wydruku jako **[dane]**);
   - listę części kupnych z normą i ilością;
   - kolejność składania.
7. Przegeneruj model (`--tryb produkcyjny`) i potwierdź brak błędów kontraktu:
   `python narzedzia/kontrakt.py sprawdz <projekt>`
8. `python narzedzia/status.py ustaw <projekt> polaczenia "gotowy"`, lokalny commit. Przejdź do etapu 6 (`druk3d-weryfikacja`).
