---
name: druk3d-ocena
description: Krok 4 procesu druk3d. Ocenia gotowe części: szczelność brył, zmieszczenie na stole, nawisy, kolizje w ruchu, a także czas druku, gramy i koszt filamentu w PrusaSlicerze. Zapisuje 4_ocena.md z rekomendacją i prosi Oga o zatwierdzenie. Użyj po zatwierdzeniu połączeń.
---

# Krok 4: Ocena (technika, koszt i czas)

## Warunek
`python3 narzedzia/status.py sprawdz <projekt> ocena` musi dać `OK`.

## Procedura
1. `status.py ustaw <projekt> ocena "w pracy"`.
2. Wygeneruj części od nowa: `python3 projekty/<projekt>/model/generuj.py`.
3. `python3 narzedzia/ocena.py <projekt> [--stol 320x330x330] [--cena 55] [--wypelnienie 15]`. Narzędzie zapisuje `4_ocena.md`.

   Parametry stołu i ceny bierz z `1_opis.md`. Jeśli ich tam nie ma, zapytaj.
4. Przeczytaj raport i dopisz na końcu `4_ocena.md` sekcję `## Wnioski`:
   - każdą uwagę z raportu wyjaśnij: np. 75 mm² nawisu to mostek nad oknem, do wydrukowania; albo realny problem i wtedy wróć do kroku 2 lub 3;
   - porównaj z kryteriami z `1_opis.md` (spełnione / niespełnione / niesprawdzalne bez wydruku);
   - podaj koszt filamentu na zestaw i czas druku. Zaznacz, że to profil ogólny PrusaSlicera, a nie drukarki Hexasphere;
   - rekomendacja: gotowe do wydania albo co poprawić.
5. Jeśli jest realny problem, nie zmieniaj modelu w tym kroku. Opisz go i zaproponuj powrót do kroku 2 lub 3. Decyduje człowiek.
6. `status.py ustaw <projekt> ocena "do zatwierdzenia"`, commit. Pokaż tabelę, uwagi i wnioski. Zapytaj: „Zatwierdzasz ocenę?”.
7. Po wyraźnym „zatwierdzam” od Oga: `status.py zatwierdz <projekt> ocena --kto Og`, a potem commit.

## Co mierzy ocena.py
- szczelność: każda krawędź w dokładnie 2 trójkątach;
- objętość i wymiary;
- czy część leży na z=0 i mieści się na stole;
- powierzchnia ścian opadających ponad 45° (bez spodu);
- czas, gramy i koszt z PrusaSlicera: wypełnienie 15%, 3 obrysy, warstwa 0,2, PLA 1,24 g/cm³;
- wynik `model/sprawdz.py`, jeśli istnieje.
