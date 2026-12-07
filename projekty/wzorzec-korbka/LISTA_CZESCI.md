# Zbiorcza lista części: wzorzec-korbka v0.1

Wszystkie części drukowane w `PETG`, orientacja bez podpór (nawisy `< 30° = 0 mm²`), stół `350 × 320 × 325 mm`.

| Część | Szt. | Wersja | Moduł | Materiał | Wymiary mm | Uwagi |
|---|---|---|---|---|---|---|
| korbka | 1 | v0.1 | korbka | PETG | 60.0×61.0×16.0 | druk poziomo (`z=0`), otwór Ø4×60 + gniazdo 8.2 z kroplą >45° |
| lacznik_walu | 1 | v0.1 | lacznik_walu | PETG | 16.0×16.0×48.5 | druk pionowo (`z=0`), fazy >45°, otwór retencyjny M3 |
| podpora_lozyskowa | 1 | v0.1 | podpora_lozyskowa | PETG | 22.0×64.0×57.5 | druk płasko (`z=0`), łożysko Ø10.3 na Z=46.0 mm |
| kolek_stalowy | 1 | v0.1 | kolek_stalowy | STAL_KOLKI | 60.0×4.0×4.0 | część kupna (`kupna: true`), ISO 8734 Ø4×60 mm |
| sruba_m3_retencja | 1 | v0.1 | lacznik_walu | STAL_KOLKI | M3×16 | część kupna DIN 912 (blokada osiowa korbki) |
| nakretka_m3 | 1 | v0.1 | lacznik_walu | STAL_KOLKI | M3 | część kupna DIN 985 |
| sruba_m4_podstawa | 4 | v0.1 | podpora_lozyskowa | STAL_KOLKI | M4×16 | część kupna DIN 912 (mocowanie podstawy) |

## Próbki jednorazowe (nie wliczane do kosztu seryjnego)
- `wyjscie/probki/test_szesciokat_i_kolek.stl` (`PETG`, `88.0×34.0×12.0 mm`) — weryfikacja pasowania sześciokąta `8.0 mm` i kołka `Ø4 mm`.
