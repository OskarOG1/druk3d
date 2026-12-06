# Silnik v1.0 (V8 90° OHV): opis

Baza: `../silnik-v04` (V4). Cel Og (6.12.2026): klasyczny V8 90° OHV, bez nazw i znaków firmowych. Og nie ma drukarki, weryfikacja symulacją. Wymiary to **[założenia]**.

## Założenia
- 4 moduły V2 co 60 mm, wał krzyżowy: czopy 0°/90°/270°/180° (`PSI`), 8 cylindrów, 16 zaworów. **[założenie]**
- Kolejność zapłonu 1-5-4-2-6-3-7-8, równo co 90° (`wyjscie/zaplon.txt`). **[wyprowadzone, nie symulowane]**
- Sześciokąty na policzkach sąsiednich modułów obrócone o 30° (`_d30`), bo hex ma symetrię 60°. **[dane: model]**
- Wałek rozrządu stalowy Ø8 × 238 mm, koła 22/44. Interfejs wyjścia wału: sześciokąt 23 mm przy zamachu, koło zamachowe Ø70 z zębnikiem z=22, korbka po stronie +X. Bez zmian względem v0.4 (stabilny interfejs dla skrzyni biegów). **[dane: model]**
- Stół 350 × 320 × 325 mm. **[dane: Og]**

## Kryteria zaliczenia
- [x] Brak kolizji w cyklu 720° (krok 60°, 188 części, 2898 par w zasięgu 40 mm).
- [x] Każda część mieści się na stole.
- [ ] Okna zaworów i kolejność zapłonu potwierdzone symulacją (na razie analitycznie).

## Poza zakresem (kolejne wersje)
Podział bloku V, przeciwciężary, obudowy, sprzęgło, osprzęt wizualny.
