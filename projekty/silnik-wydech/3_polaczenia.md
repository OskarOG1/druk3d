# Układ wydechowy: połączenia

| # | Części | Rodzaj | Wymiar | Luz | Parametr | Status |
|---|---|---|---|---|---|---|
| 1 | zacisk V rury 45° ↔ kolektor wydechowy v1.3 | zacisk zaczepiony na zewnętrznej krawędzi 90° romba, obejmuje obie zewnętrzne ściany (ramię 9 mm, grubość 2,5 mm, długość 14 mm) | luz 0,3 | 0,3 (mierzone 0,295) | `GAP`, `vclip()` | [założenie]; trzyma w Y/Z, w X opiera się o sąsiednie zaciski i kolektor |
| 2 | czop tłumika O17,6 ↔ rura zbiorcza (otwór O18) | wsuwany, bez kleju | głębokość 11,7 mm | 0,2 na promień (mierzone 0,18 przy kołnierzu) | `SPIG_R` | [założenie] |
| 3 | rura zbiorcza O24 ↔ kołyska podpory | leży | kołyska O24,4 | 0,2 | `COL_R` | [założenie] |
| 4 | tłumik O60 ↔ kołyska podpory | leży | kołyska O60,4 | 0,2 | `MUF_R` | [założenie] |
| 5 | czop tłumika ↔ rura zbiorcza: kołek poprzeczny (pionowy) | kołek stalowy 4×28 przez ścianę gniazda i czop (otwory O4, kołek O3,8) | oś 6,5 mm od końca rury, 5,2 mm od końca czopa | 0,1 na promień (mierzone 0,0995) | `PINR` | [założenie]; blokuje zsuwanie czopa w X |

Części kupne: 2 × kołek stalowy 4×28 (cena do sprawdzenia). Kolejność składania: podpory na stole (x -60, 60 oraz pod środkiem tłumika), rura zbiorcza w kołyskach z kołnierzami przy kolektorze, tłumik czopem w rurę zbiorczą (zaczynaj od strony -X). Próbka: wydrukuj wycinek rury zbiorczej i czop tłumika (wystarczy połowa długości `kolektor_zbiorczy` i końcówka `tlumik`) i sprawdź, czy czop wchodzi bez oporu i nie wypada.
