# Wyważenie wału V8 (wynik rachunku, 6.12.2026)

Dane z modelu **[założenia: masy z objętości STL, wypełnienie 15% daje masy z oceny, stal 7,85 g/cm³]**: skok korby R = 15 mm, moduły co 60 mm (x = -90, -30, +30, +90), czopy 0/90/270/180°.

- Sam policzek (półtarcza r=20 + ucho czopa) ma środek ciężkości 0,4 mm od osi, więc jest wyważony sam w sobie. Niewyważone są czop, korbowody i masy posuwiste.
- Masa zastępcza na korbę (V90, dwa cylindry na jednym czopie dają siłę 1. rzędu jak masa wirująca): czop stalowy 2,55 g + 2 × duża stopa korbowodu 1,73 g + tłok 8,4 g + sworzeń 2,35 g + mała stopa 0,87 g = **ok. 17,6 g**, czyli 264 g·mm na korbę.
- Suma sił (wektorów) czterech korb: **0** (0 + 90 + 270 + 180 się znoszą). Siła wypadkowa 1. rzędu jest więc zerowa, czego oczekuje się od wału krzyżowego.
- Niezrównoważony pozostaje **moment (para sił)**: 264 g·mm × 190 mm = ok. 5,0·10⁴ g·mm². Przy 120 obr/min (12,6 rad/s) to ok. **8 mN·m**, przy 600 obr/min ok. 0,2 N·m.
- Wniosek: przy napędzie korbką ręczną przeciwciężary nie są potrzebne, bo moment jest rzędu tarcia. Przy napędzie silnikiem (kilkaset obr/min) warto dodać: ok. 14 g na promieniu 15 mm na kole zamachowym (x = -135 mm) i po przeciwnej stronie przy korbce (x = +112 mm), obrócone w fazie ustalonej rachunkiem. **Nie dodaję ich teraz**, bo zmienia to koło zamachowe, które jest stałym interfejsem dla skrzyni biegów.
- Siły 2. rzędu i skrętne pominięte (**[założenie]**).
