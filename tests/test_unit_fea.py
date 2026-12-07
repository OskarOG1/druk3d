"""Testy jednostkowe dla narzedzia/fea.py (.inp, .dat, obsluga braku ccx)."""
import shutil
import struct
from pathlib import Path

import numpy as np
import pytest

from narzedzia import fea


def _write_tiny_cube_stl(path: Path, size: float = 10.0) -> Path:
    """Zapisuje minimalny binarny STL szescianu (12 trojkatow) do szybkich testow unit."""
    s = size
    verts = [
        (0, 0, 0), (s, 0, 0), (s, s, 0), (0, s, 0),
        (0, 0, s), (s, 0, s), (s, s, s), (0, s, s),
    ]
    faces = [
        (0, 2, 1), (0, 3, 2),
        (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4),
        (1, 2, 6), (1, 6, 5),
        (2, 3, 7), (2, 7, 6),
        (3, 0, 4), (3, 4, 7),
    ]
    buf = bytearray(b"tiny cube" + b" " * 71)
    buf += struct.pack("<I", len(faces))
    for i0, i1, i2 in faces:
        p0, p1, p2 = verts[i0], verts[i1], verts[i2]
        buf += struct.pack("<3f", 0.0, 0.0, 0.0)
        buf += struct.pack("<9f", *p0, *p1, *p2)
        buf += struct.pack("<H", 0)
    path.write_bytes(bytes(buf))
    return path


@pytest.mark.unit
def test_generuj_inp_ccx_engineering_constants(tmp_path: Path):
    nodes = np.array(
        [
            [0.0, 0.0, 0.0],
            [10.0, 0.0, 0.0],
            [0.0, 10.0, 0.0],
            [0.0, 0.0, 10.0],
        ],
        dtype=float,
    )
    elements = np.array([[0, 1, 2, 3]], dtype=int)
    mesh_data = {
        "nodes": nodes,
        "elements": elements,
        "wezly": nodes,
        "elementy": elements,
    }
    wb = {
        "utwierdzenie": "x<=0.1",
        "obciazenie": {
            "sila_N": [0.0, 0.0, -25.0],
            "obszar": {"os": "X", "min": 9.0, "max": 10.1},
        },
    }
    out_inp = tmp_path / "test_model.inp"
    res_path = Path(fea.generuj_inp_ccx(mesh_data, "PETG", wb, out_inp))
    assert res_path.exists()
    txt = res_path.read_text(encoding="utf-8")
    assert "*NODE" in txt
    assert "*ELEMENT" in txt
    assert "*ELASTIC, TYPE=ENGINEERING CONSTANTS" in txt
    assert "*STEP" in txt
    assert "*END STEP" in txt


@pytest.mark.unit
def test_parsuj_wyniki_ccx_dat(tmp_path: Path):
    dat_text = """\
 displacements (vx,vy,vz) for set NALL and time  0.1000000E+01

        1  0.000000E+00  0.000000E+00  0.000000E+00
        2  1.200000E-02 -3.400000E-02 -2.500000E-01
        3  0.000000E+00  0.000000E+00  0.000000E+00
        4  0.000000E+00  0.000000E+00  0.000000E+00

 stresses (elem, integ.pnt,sxx,syy,szz,sxy,sxz,syz) for set EALL and time  0.1000000E+01

        1   1  1.250000E+01  2.000000E+00  8.500000E+00  1.500000E+00  0.500000E+00  0.250000E+00
        1   2  1.000000E+01  1.000000E+00  6.000000E+00  1.000000E+00  0.000000E+00  0.000000E+00
"""
    dat_path = tmp_path / "wynik.dat"
    dat_path.write_text(dat_text, encoding="utf-8")

    parsed = fea.parsuj_wyniki_ccx(dat_path)
    assert isinstance(parsed, dict)
    assert parsed["max_von_mises_MPa"] > 0.0
    assert parsed["max_sigma_zz_MPa"] == pytest.approx(8.5, rel=0.1)
    assert parsed["max_ugiecie_mm"] > 0.2


@pytest.mark.unit
def test_missing_ccx_graceful_fallback(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda name: None)
    stl_path = _write_tiny_cube_stl(tmp_path / "cube.stl", size=10.0)
    wb = {
        "utwierdzenie": "x<=0.5",
        "obciazenie": {
            "sila_N": [0.0, 0.0, -10.0],
            "obszar": {"os": "X", "min": 9.5, "max": 10.5},
        },
    }

    # Jawny backend="ccx" bez ccx na PATH nie moze wywalic wyjatku, musi zwrocic czytelny komunikat
    res_ccx = fea.uruchom_fea(
        stl_path,
        material="PETG",
        os_druku="Z",
        warunki_brzegowe=wb,
        rozmiar_siatki_mm=5.0,
        backend="ccx",
        out_json=tmp_path / "ccx_missing.json",
    )
    assert res_ccx["ccx_dostepny"] is False
    assert isinstance(res_ccx["komunikat"], str) and len(res_ccx["komunikat"]) > 5
    assert "ccx" in res_ccx["komunikat"].lower()
