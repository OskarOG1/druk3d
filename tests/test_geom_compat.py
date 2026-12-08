"""Testy kompatybilnosci wstecznej (@pytest.mark.geom) na STL z silnik i silnik-wydech."""
import math
import subprocess
import sys
from pathlib import Path

import pytest

from narzedzia import ocena


@pytest.mark.geom
@pytest.mark.parametrize("project_name", ["silnik", "silnik-wydech"])
def test_legacy_stl_ocena_analiza_three_bands(project_name: str, repo_root: Path):
    baza = "archiwum/projekty" if project_name == "silnik" else "projekty"
    stl_dir = repo_root / baza / project_name / "wyjscie" / "stl"
    stls = sorted(stl_dir.glob("*.stl"))
    assert len(stls) > 0, f"Brak plikow STL w {stl_dir}"

    required_keys = {"trojkaty", "szczelny", "zle_krawedzie", "vol", "wym", "zmin", "nawis", "nawisy_pasma"}
    for stl_path in stls:
        an = ocena.analiza(stl_path)
        assert required_keys.issubset(an.keys()), f"Brak kluczy dla {stl_path.name}"
        assert an["szczelny"] is True, f"{project_name}/{stl_path.name} nie jest szczelny"
        assert an["trojkaty"] > 0
        assert an["vol"] > 0.0

        pasma = an["nawisy_pasma"]
        assert set(pasma.keys()) == {"0-1", "1-30", "30-44.9"}
        for band, val in pasma.items():
            assert val >= 0.0, f"{stl_path.name}: ujemny nawis w pasmie {band}"
        assert math.isclose(an["nawis"], sum(pasma.values()), rel_tol=1e-4, abs_tol=0.1), (
            f"{stl_path.name}: nawis={an['nawis']} != suma pasm={sum(pasma.values())}"
        )


@pytest.mark.geom
@pytest.mark.parametrize(
    "rel_stl",
    [
        "archiwum/projekty/silnik/wyjscie/stl/korbka.stl",
        "archiwum/projekty/silnik/wyjscie/stl/blok_cylindra.stl",
        "projekty/silnik-wydech/wyjscie/stl/tlumik.stl",
        "projekty/silnik-wydech/wyjscie/stl/kolektor_zbiorczy_L.stl",
    ],
)
def test_legacy_stl_wizualizuj_overhang_png(rel_stl: str, repo_root: Path, tmp_path: Path):
    stl_path = repo_root / rel_stl
    assert stl_path.exists()
    out_png = tmp_path / f"nawisy_{stl_path.stem}.png"
    wiz_script = repo_root / "narzedzia" / "wizualizuj.py"

    r = subprocess.run(
        [sys.executable, str(wiz_script), "nawisy", str(stl_path), "-o", str(out_png)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert r.returncode == 0, f"wizualizuj nawisy nie powiodl sie: {r.stderr}\n{r.stdout}"
    assert out_png.exists() and out_png.stat().st_size > 1000
    assert out_png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
