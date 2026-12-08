"""Testy regresyjne Etapu 2: redukcja plaskich sufitow (0-1 st.) i krytycznych nawisow (1-30 st.) dla 16 czesci V8+skrzynia+wydech."""
from pathlib import Path

import pytest

from narzedzia import ocena

STOL_MM = (350.0, 320.0, 325.0)

# (projekt, nazwa_czesci, bazowe_0_1, max_po_0_1, bazowe_1_30, max_po_1_30)
CZESCI_ETAP2 = [
    ("silnik-v12", "suwak_sprzegla", 2054.9, 25.0, 0.0, 10.0),
    ("silnik-v12", "tarcza_silnika", 555.0, 25.0, 0.0, 10.0),
    ("silnik-v110", "kolnierz_walu", 1317.7, 25.0, 0.0, 10.0),
    ("silnik-skrzynia", "tuleja_B", 869.8, 25.0, 0.0, 10.0),
    ("silnik-skrzynia", "tuleja_A", 500.0, 25.0, 0.0, 10.0),
    ("silnik-wydech", "podpora_tlumika", 812.0, 25.0, 0.0, 10.0),
    ("silnik-wydech", "podpora_stozek", 580.0, 25.0, 0.0, 10.0),
    ("silnik-wydech", "podpora_rury", 308.0, 25.0, 0.0, 10.0),
    ("silnik-v13", "kolektor_ssacy", 790.9, 25.0, 0.0, 10.0),
    ("silnik-v17", "aparat_zaplonowy", 348.2, 25.0, 0.0, 10.0),
    ("silnik-v17", "przewod_1", 0.0, 5.0, 425.2, 25.0),
    ("silnik-v17", "przewod_2", 0.0, 5.0, 342.9, 25.0),
    ("silnik-v17", "przewod_3", 0.0, 5.0, 265.2, 25.0),
    ("silnik-v17", "przewod_4", 0.0, 5.0, 192.2, 25.0),
    ("silnik-v18", "filtr_oleju", 343.6, 25.0, 0.0, 10.0),
    ("silnik-v18", "pompa_paliwa", 226.0, 25.0, 13.3, 25.0),
]

# Kluczowe wczesniej zweryfikowane czesci (brak regresji szczelnosci i zmin)
CZESCI_REGRESJA_BAZA = [
    ("silnik-v15", "plyta_dzwonu"),
    ("silnik-v15", "tuleja_wejsciowa"),
    ("silnik-v113", "korbka"),
    ("silnik-v113", "plyta_stojaka"),
    ("silnik-wydech", "kolektor_zbiorczy_L"),
    ("silnik-wydech", "tlumik"),
    ("silnik-skrzynia", "podstawa"),
    ("silnik-skrzynia", "sciana_przod"),
]


@pytest.mark.geom
@pytest.mark.parametrize(
    "projekt,czesc,baza_01,max_01,baza_130,max_130",
    CZESCI_ETAP2,
    ids=[f"{p}/{c}" for p, c, *_ in CZESCI_ETAP2],
)
def test_etap2_part_watertight_bed_and_overhang_reduction(
    repo_root: Path,
    projekt: str,
    czesc: str,
    baza_01: float,
    max_01: float,
    baza_130: float,
    max_130: float,
):
    stl_path = repo_root / "projekty" / projekt / "wyjscie" / "stl" / f"{czesc}.stl"
    assert stl_path.is_file(), f"Brak pliku STL: {stl_path}"

    an = ocena.analiza(stl_path)
    assert an["szczelny"] is True, f"{projekt}/{czesc}: nieszczelny ({an['zle_krawedzie']} zlych krawedzi)"
    assert an["zle_krawedzie"] == 0, f"{projekt}/{czesc}: zle_krawedzie={an['zle_krawedzie']}"
    assert an["vol"] > 0.0, f"{projekt}/{czesc}: vol={an['vol']}"
    assert abs(an["zmin"]) <= 0.05, f"{projekt}/{czesc}: zmin={an['zmin']} przekracza +/-0.05 mm"

    for axis, val, lim in zip(("X", "Y", "Z"), an["wym"], STOL_MM):
        assert val <= lim + 1e-6, f"{projekt}/{czesc}: wymiar {axis}={val:.2f} przekracza stol {lim}"

    pasma = an["nawisy_pasma"]
    assert pasma["0-1"] <= max_01, (
        f"{projekt}/{czesc}: nawis 0-1 st. = {pasma['0-1']:.1f} mm2 > limit {max_01:.1f} mm2 (baza {baza_01:.1f})"
    )
    assert pasma["1-30"] <= max_130, (
        f"{projekt}/{czesc}: nawis 1-30 st. = {pasma['1-30']:.1f} mm2 > limit {max_130:.1f} mm2 (baza {baza_130:.1f})"
    )

    if baza_01 >= 100.0:
        redukcja_01 = 1.0 - pasma["0-1"] / baza_01
        assert redukcja_01 >= 0.70, f"{projekt}/{czesc}: redukcja 0-1 st. = {redukcja_01:.1%} < 70%"

    if baza_130 >= 100.0:
        redukcja_130 = 1.0 - pasma["1-30"] / baza_130
        assert redukcja_130 >= 0.70, f"{projekt}/{czesc}: redukcja 1-30 st. = {redukcja_130:.1%} < 70%"


@pytest.mark.geom
def test_etap2_overhang_maps_generated(repo_root: Path):
    oczekiwane = [
        repo_root / "projekty" / "silnik-v12" / "wyjscie" / "podglad" / "mapa_nawisow_suwak_sprzegla.png",
        repo_root / "projekty" / "silnik-v110" / "wyjscie" / "podglad" / "mapa_nawisow_kolnierz_walu.png",
        repo_root / "projekty" / "silnik-skrzynia" / "wyjscie" / "podglad" / "mapa_nawisow_tuleja_B.png",
        repo_root / "projekty" / "silnik-wydech" / "wyjscie" / "podglad" / "mapa_nawisow_podpora_tlumika.png",
    ]
    for png in oczekiwane:
        assert png.is_file() and png.stat().st_size > 10_000, f"Brak lub pusty podglad mapy nawisow: {png}"


@pytest.mark.geom
@pytest.mark.parametrize("projekt,czesc", CZESCI_REGRESJA_BAZA, ids=[f"{p}/{c}" for p, c in CZESCI_REGRESJA_BAZA])
def test_etap2_no_regression_on_previously_verified_parts(repo_root: Path, projekt: str, czesc: str):
    stl_path = repo_root / "projekty" / projekt / "wyjscie" / "stl" / f"{czesc}.stl"
    assert stl_path.is_file(), f"Brak pliku STL: {stl_path}"

    an = ocena.analiza(stl_path)
    assert an["szczelny"] is True
    assert an["zle_krawedzie"] == 0
    assert an["vol"] > 0.0
    assert abs(an["zmin"]) <= 0.05
    for val, lim in zip(an["wym"], STOL_MM):
        assert val <= lim + 1e-6
