"""Testy jednostkowe dla narzedzia/kontrakt.py."""
import copy
import json
import sys
from pathlib import Path

import pytest

from narzedzia import kontrakt


def _base_interfejsy():
    return {
        "wersja": "2.0",
        "projekt": "test-kontrakt",
        "globalne": {
            "stol_mm": [350.0, 320.0, 325.0],
            "uklad_wspolrzednych": {
                "os_walu": "X",
                "os_pionowa": "Z",
                "wal_z_mm": 46.0,
                "stol_z_mm": 0.0,
            },
            "tolerancje_bazowe_mm": {
                "fdm_xy": 0.2,
                "fdm_z": 0.15,
                "wcisk_kolka": 0.0,
                "luz_obrotowy": 0.3,
                "luz_szesciokat": 0.2,
            },
        },
        "moduly": [
            {"nazwa": "silnik_wyjscie", "wersja": "v0.1"},
            {"nazwa": "lacznik_walu", "wersja": "v0.1"},
        ],
        "porty": [
            {
                "id": "silnik_hex_out",
                "para_z": "lacznik_hex_in",
                "typ": "wal_szesciokat",
                "rola": "dawca",
                "modul": "silnik_wyjscie",
                "pozycja": [18.5, 0.0, 46.0],
                "os": [1.0, 0.0, 0.0],
                "srednica": 8.0,
                "pasowanie": "szesciokat",
                "luz_nominalny": 0.2,
                "luz_osiowy": 0.5,
            },
            {
                "id": "lacznik_hex_in",
                "para_z": "silnik_hex_out",
                "typ": "wal_szesciokat",
                "rola": "biorca",
                "modul": "lacznik_walu",
                "pozycja": [19.0, 0.0, 46.0],
                "os": [1.0, 0.0, 0.0],
                "srednica": 8.0,
                "pasowanie": "szesciokat",
                "luz_nominalny": 0.2,
                "luz_osiowy": 0.5,
            },
        ],
    }


@pytest.mark.unit
def test_waliduj_interfejsy_valid(tmp_path: Path):
    data = _base_interfejsy()
    res = kontrakt.waliduj_interfejsy(data)
    assert res["ok"] is True
    assert res["bledy"] == []
    assert res["porty_sprawdzone"] == 2

    p = tmp_path / "interfejsy.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    res_file = kontrakt.waliduj_interfejsy(p)
    assert res_file["ok"] is True


@pytest.mark.unit
def test_waliduj_interfejsy_misaligned_coords_and_axes():
    # Przesuniecie promieniowe > 0.05 mm (Z = 46.0 vs 46.2)
    radial = copy.deepcopy(_base_interfejsy())
    radial["porty"][1]["pozycja"] = [18.5, 0.0, 46.2]
    res_rad = kontrakt.waliduj_interfejsy(radial)
    assert res_rad["ok"] is False
    assert len(res_rad["bledy"]) >= 1

    # Niewspolliniowe osie
    non_collinear = copy.deepcopy(_base_interfejsy())
    non_collinear["porty"][1]["os"] = [0.95, 0.31225, 0.0]
    res_axis = kontrakt.waliduj_interfejsy(non_collinear)
    assert res_axis["ok"] is False

    # Zerowa norma osi
    zero_axis = copy.deepcopy(_base_interfejsy())
    zero_axis["porty"][0]["os"] = [0.0, 0.0, 0.0]
    assert kontrakt.waliduj_interfejsy(zero_axis)["ok"] is False


@pytest.mark.unit
def test_waliduj_interfejsy_axial_offset_xgbo_regression():
    # Pominiete luz_osiowy domyslnie = 0.0 mm -> przesuniecie osiowe 0.5 mm (jak blad X_GB0) musi oblac!
    omitted_axial = copy.deepcopy(_base_interfejsy())
    del omitted_axial["porty"][0]["luz_osiowy"]
    del omitted_axial["porty"][1]["luz_osiowy"]
    res_omit = kontrakt.waliduj_interfejsy(omitted_axial)
    assert res_omit["ok"] is False

    # Przekroczone luz_osiowy (0.8 mm > 0.5 + 0.05 mm) tez musi oblac
    too_far = copy.deepcopy(_base_interfejsy())
    too_far["porty"][1]["pozycja"] = [19.3, 0.0, 46.0]
    assert kontrakt.waliduj_interfejsy(too_far)["ok"] is False


@pytest.mark.unit
def test_waliduj_interfejsy_diameters_fits_and_dangling():
    # Rozne srednice (np. 5.6 vs 6.0)
    diam = copy.deepcopy(_base_interfejsy())
    diam["porty"][0]["srednica"] = 5.6
    diam["porty"][1]["srednica"] = 6.0
    assert kontrakt.waliduj_interfejsy(diam)["ok"] is False

    # Rozne pasowania ("wcisk" vs "luz")
    fit_mismatch = copy.deepcopy(_base_interfejsy())
    fit_mismatch["porty"][0]["pasowanie"] = "wcisk"
    fit_mismatch["porty"][0]["luz_nominalny"] = 0.0
    fit_mismatch["porty"][1]["pasowanie"] = "luz"
    fit_mismatch["porty"][1]["luz_nominalny"] = 0.2
    assert kontrakt.waliduj_interfejsy(fit_mismatch)["ok"] is False

    # "luz" z luz_nominalny <= 0 -> blad
    zero_clearance = copy.deepcopy(_base_interfejsy())
    zero_clearance["porty"][0]["pasowanie"] = "luz"
    zero_clearance["porty"][1]["pasowanie"] = "luz"
    zero_clearance["porty"][0]["luz_nominalny"] = 0.0
    zero_clearance["porty"][1]["luz_nominalny"] = 0.0
    assert kontrakt.waliduj_interfejsy(zero_clearance)["ok"] is False

    # "wcisk" z luz_nominalny > 0.05 -> blad lub ostrzezenie
    loose_press = copy.deepcopy(_base_interfejsy())
    loose_press["porty"][0]["pasowanie"] = "wcisk"
    loose_press["porty"][1]["pasowanie"] = "wcisk"
    loose_press["porty"][0]["luz_nominalny"] = 0.2
    loose_press["porty"][1]["luz_nominalny"] = 0.2
    res_press = kontrakt.waliduj_interfejsy(loose_press)
    assert (not res_press["ok"]) or len(res_press["ostrzezenia"]) > 0

    # Wiszace odniesienie para_z
    dangling = copy.deepcopy(_base_interfejsy())
    dangling["porty"][0]["para_z"] = "nie_istnieje"
    assert kontrakt.waliduj_interfejsy(dangling)["ok"] is False

    # Ta sama rola ("dawca" vs "dawca")
    same_role = copy.deepcopy(_base_interfejsy())
    same_role["porty"][1]["rola"] = "dawca"
    assert kontrakt.waliduj_interfejsy(same_role)["ok"] is False


@pytest.mark.unit
def test_waliduj_bom_rules_and_legacy_compat(tmp_path: Path):
    valid_bom = """# Lista czesci

| Część | Szt. | Wersja | Moduł | Materiał |
|---|---|---|---|---|
| podpora_lozyskowa | 1 | v0.1 | podpora_lozyskowa | PETG |
| korbka | 1 | v0.1 | korbka | PETG |
| kolek_stalowy | 1 | v0.1 | korbka | STAL_KOLKI |
"""
    res_ok = kontrakt.waliduj_bom(valid_bom)
    assert res_ok["ok"] is True
    assert len(res_ok["pozycje"]) == 3

    # Kompatybilnosc wsteczna: tabela bez kolumny Material (styl osprzet.py)
    legacy_bom = """| Część | Szt. | Wydanie | Wymiary mm | Czas/szt. | g/szt. | g razem |
|---|---|---|---|---|---|---|
| blok_cylindra | 1 | v0.1 | 50x40x90 | 1 h | 40 | 40 |
| korbka | 1 | v0.1 | 40x16x15 | 20 min | 8 | 8 |
"""
    res_leg = kontrakt.waliduj_bom(legacy_bom)
    assert res_leg["ok"] is True
    assert len(res_leg["pozycje"]) == 2

    # Konflikt wersji dla tej samej czesci
    dup_ver = """| Czesc | Ilosc | Wersja | Modul | Material |
|---|---|---|---|---|
| lacznik_walu | 1 | v0.1 | m1 | PETG |
| lacznik_walu | 1 | v0.2 | m2 | PETG |
"""
    assert kontrakt.waliduj_bom(dup_ver)["ok"] is False

    # Konflikt materialu dla tej samej czesci
    dup_mat = """| Część | Szt. | Wersja | Moduł | Materiał |
|---|---|---|---|---|
| korbka | 1 | v0.1 | m1 | PLA |
| korbka | 1 | v0.1 | m2 | PETG |
"""
    assert kontrakt.waliduj_bom(dup_mat)["ok"] is False

    # Regresja: pierwszy wiersz duplikatu ma pusta Wersje/Material, a wiersze 2 i 3 konfliktuja
    blank_then_conflict = """| Część | Szt. | Wersja | Moduł | Materiał |
|---|---|---|---|---|
| korbka | 1 |  | m0 |  |
| korbka | 1 | v0.1 | m1 | PLA |
| korbka | 1 | v0.2 | m2 | PETG |
"""
    assert kontrakt.waliduj_bom(blank_then_conflict)["ok"] is False

    # Ilosc <= 0 lub nieliczbowa
    bad_qty = """| Część | Szt. | Wersja | Materiał |
|---|---|---|---|
| korbka | 0 | v0.1 | PETG |
"""
    assert kontrakt.waliduj_bom(bad_qty)["ok"] is False

    bad_qty_str = """| Część | Szt. | Wersja | Materiał |
|---|---|---|---|
| korbka | dwa | v0.1 | PETG |
"""
    assert kontrakt.waliduj_bom(bad_qty_str)["ok"] is False

    # Pusta tabela (0 wierszy danych)
    empty_tbl = """| Część | Szt. | Wersja | Materiał |
|---|---|---|---|
"""
    assert kontrakt.waliduj_bom(empty_tbl)["ok"] is False


@pytest.mark.unit
def test_sprawdz_projekt_and_cli(tmp_path: Path, monkeypatch, capsys):
    proj = tmp_path / "proj_ok"
    (proj / "wyjscie").mkdir(parents=True)
    (proj / "interfejsy.json").write_text(json.dumps(_base_interfejsy()), encoding="utf-8")
    (proj / "LISTA_CZESCI.md").write_text(
        "| Część | Szt. | Wersja | Materiał |\n|---|---|---|---|\n| korbka | 1 | v0.1 | PETG |\n",
        encoding="utf-8",
    )
    manifest = {
        "wersja": "1.0",
        "projekt": "proj_ok",
        "backend": "build123d",
        "tryb": "lekki",
        "jednostki": "mm",
        "stol_mm": [350.0, 320.0, 325.0],
        "czesci": [
            {
                "nazwa": "korbka",
                "modul": "korbka",
                "material": "PETG",
                "orientacja_druku": "poziomo",
                "ilosc": 1,
                "probka": False,
                "kupna": False,
                "stl": "wyjscie/stl/korbka.stl",
            }
        ],
    }
    (proj / "wyjscie" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    res = kontrakt.sprawdz_projekt(proj)
    assert res["ok"] is True

    # Konflikt stol_mm w manifest.json vs interfejsy.json
    bad_man = copy.deepcopy(manifest)
    bad_man["stol_mm"] = [250.0, 210.0, 210.0]
    (proj / "wyjscie" / "manifest.json").write_text(json.dumps(bad_man), encoding="utf-8")
    assert kontrakt.sprawdz_projekt(proj)["ok"] is False

    # Brak materialu w manifest.json
    no_mat = copy.deepcopy(manifest)
    del no_mat["czesci"][0]["material"]
    (proj / "wyjscie" / "manifest.json").write_text(json.dumps(no_mat), encoding="utf-8")
    assert kontrakt.sprawdz_projekt(proj)["ok"] is False

    # Brak interfejsy.json
    (proj / "interfejsy.json").unlink()
    assert kontrakt.sprawdz_projekt(proj)["ok"] is False

    # CLI check (in-process)
    ifc_path = tmp_path / "cli_ifc.json"
    ifc_path.write_text(json.dumps(_base_interfejsy()), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["kontrakt.py", "sprawdz", str(ifc_path)])
    with pytest.raises(SystemExit) as exc:
        kontrakt.main()
    assert exc.value.code == 0
    capsys.readouterr()
