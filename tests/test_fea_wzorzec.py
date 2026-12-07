"""Testy 3D FEA (@pytest.mark.fea) dla narzedzia/fea.py i projekty/wzorzec-korbka."""
import json
from pathlib import Path

import pytest

from narzedzia import fea


EXPECTED_FEA_KEYS = {
    "wersja",
    "plik_wejsciowy",
    "material",
    "os_druku",
    "solver",
    "ccx_dostepny",
    "komunikat",
    "siatka",
    "max_von_mises_MPa",
    "p99_von_mises_MPa",
    "max_sigma_zz_MPa",
    "max_ugiecie_mm",
    "SF_XY",
    "SF_Z",
    "zaliczony",
    "mapa_png",
}


def _find_warunki_brzegowe(wzorzec_dir: Path) -> tuple[dict, str]:
    """Odczytuje warunki brzegowe FEA z obciazenia.json lub wyznacza z geometrii korbki."""
    obc_path = wzorzec_dir / "obciazenia.json"
    if obc_path.exists():
        obc = json.loads(obc_path.read_text(encoding="utf-8"))
        # Obsluga roznych wariantow zagniezdzenia sekcji FEA w obciazenia.json
        candidates = []
        if isinstance(obc.get("fea"), dict):
            candidates.append(obc["fea"])
            for v in obc["fea"].values():
                if isinstance(v, dict):
                    candidates.append(v)
        if isinstance(obc.get("warunki_brzegowe"), dict):
            candidates.append(obc)
        for item in obc.get("przypadki", []):
            if isinstance(item, dict):
                candidates.append(item)
                if isinstance(item.get("warunki_brzegowe"), dict):
                    candidates.append(item["warunki_brzegowe"])
        for cand in candidates:
            wb = cand.get("warunki_brzegowe", cand)
            if isinstance(wb, dict) and "utwierdzenie" in wb and "obciazenie" in wb:
                os_druku = str(cand.get("os_druku", "Z")).upper()
                return wb, os_druku

    # Fallback geometryczny na podstawie obrysu korbka.stl
    import trimesh

    mesh = trimesh.load(wzorzec_dir / "wyjscie" / "stl" / "korbka.stl", force="mesh")
    bmin, bmax = mesh.bounds
    span_x = float(bmax[0] - bmin[0])
    span_y = float(bmax[1] - bmin[1])
    if span_x >= span_y:
        wb = {
            "utwierdzenie": f"x<={bmin[0] + 10.0:.2f}",
            "obciazenie": {
                "sila_N": [0.0, 0.0, -40.0],
                "obszar": {"os": "X", "min": float(bmax[0] - 12.0), "max": float(bmax[0] + 0.5)},
            },
        }
    else:
        wb = {
            "utwierdzenie": f"y<={bmin[1] + 10.0:.2f}",
            "obciazenie": {
                "sila_N": [0.0, 0.0, -40.0],
                "obszar": {"os": "Y", "min": float(bmax[1] - 12.0), "max": float(bmax[1] + 0.5)},
            },
        }
    return wb, "Z"


def _assert_fea_schema(res: dict):
    assert EXPECTED_FEA_KEYS.issubset(res.keys()), (
        f"Brakujace klucze w wynik_fea: {EXPECTED_FEA_KEYS - set(res.keys())}"
    )
    assert res["os_druku"] in ("X", "Y", "Z")
    assert res["solver"] in ("scikit-fem", "ccx")
    assert isinstance(res["ccx_dostepny"], bool)
    assert isinstance(res["komunikat"], str)
    assert {"wezly", "elementy", "rozmiar_mm"}.issubset(res["siatka"].keys())
    assert res["siatka"]["wezly"] > 10
    assert res["siatka"]["elementy"] > 10
    assert isinstance(res["zaliczony"], bool)


@pytest.mark.fea
def test_wzorzec_existing_fea_report_schema(wzorzec_dir: Path):
    raport_json = wzorzec_dir / "wyjscie" / "raporty" / "wynik_fea.json"
    assert raport_json.exists(), f"Brak raportu FEA: {raport_json}"
    data = json.loads(raport_json.read_text(encoding="utf-8"))
    _assert_fea_schema(data)
    assert data["max_von_mises_MPa"] > 0.0
    assert data["max_sigma_zz_MPa"] >= 0.0
    assert data["SF_XY"] >= 2.0
    assert data["SF_Z"] >= 2.0
    assert data["zaliczony"] is True

    if data.get("mapa_png"):
        png_path = Path(data["mapa_png"])
        if not png_path.is_absolute():
            png_path = wzorzec_dir / png_path
        assert png_path.exists() and png_path.stat().st_size > 1000


@pytest.mark.fea
def test_wzorzec_korbka_3d_fea_and_orientation_comparison(wzorzec_dir: Path, tmp_path: Path):
    step_path = wzorzec_dir / "wyjscie" / "step" / "korbka.step"
    assert step_path.exists(), f"Brak pliku STEP: {step_path}"

    wb, os_horiz = _find_warunki_brzegowe(wzorzec_dir)
    out_json = tmp_path / "wynik_fea_horiz.json"
    out_png = tmp_path / "mapa_fea_horiz.png"

    res_horiz = fea.uruchom_fea(
        step_path,
        material="PETG",
        os_druku=os_horiz,
        warunki_brzegowe=wb,
        rozmiar_siatki_mm=2.5,
        backend="skfem",
        out_json=out_json,
        out_png=out_png,
    )
    _assert_fea_schema(res_horiz)
    assert out_json.exists()
    assert out_png.exists() and out_png.stat().st_size > 1000
    assert out_png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"

    assert res_horiz["max_von_mises_MPa"] > 0.0
    assert res_horiz["p99_von_mises_MPa"] > 0.0
    assert res_horiz["max_ugiecie_mm"] > 0.0
    assert res_horiz["SF_XY"] >= 2.0
    assert res_horiz["SF_Z"] >= 2.0
    assert res_horiz["zaliczony"] is True

    # Porownanie orientacji pionowej (os druku wzdluz osi zginania X lub Y w PLA)
    # W osi zginania naprezenia miedzywarstwowe max_sigma_zz_MPa rosna, a SF_Z spada ponizej poziomego PETG
    vert_axes = [ax for ax in ("X", "Y") if ax != os_horiz]
    vert_results = [
        fea.uruchom_fea(
            step_path,
            material="PLA",
            os_druku=ax,
            warunki_brzegowe=wb,
            rozmiar_siatki_mm=2.5,
            backend="skfem",
        )
        for ax in vert_axes
    ]
    worst_vert_sigma_layer = max(r["max_sigma_zz_MPa"] for r in vert_results)
    worst_vert_sf_z = min(r["SF_Z"] for r in vert_results)

    assert worst_vert_sigma_layer > res_horiz["max_sigma_zz_MPa"], (
        f"Oczekiwano wiekszego naprezenia miedzywarstwowego w druku pionowym: "
        f"{worst_vert_sigma_layer:.2f} vs {res_horiz['max_sigma_zz_MPa']:.2f}"
    )
    assert worst_vert_sf_z < res_horiz["SF_Z"], (
        f"Oczekiwano nizszego SF_Z w druku pionowym PLA ({worst_vert_sf_z:.2f}) "
        f"wobec poziomego PETG ({res_horiz['SF_Z']:.2f})"
    )


@pytest.mark.fea
def test_wzorzec_korbka_stl_meshing_agreement(wzorzec_dir: Path, tmp_path: Path):
    stl_path = wzorzec_dir / "wyjscie" / "stl" / "korbka.stl"
    assert stl_path.exists(), f"Brak pliku STL: {stl_path}"

    wb, os_horiz = _find_warunki_brzegowe(wzorzec_dir)
    out_json = tmp_path / "wynik_fea_stl.json"
    res_stl = fea.uruchom_fea(
        stl_path,
        material="PETG",
        os_druku=os_horiz,
        warunki_brzegowe=wb,
        rozmiar_siatki_mm=2.5,
        backend="skfem",
        out_json=out_json,
    )
    _assert_fea_schema(res_stl)
    assert out_json.exists()
    assert res_stl["max_von_mises_MPa"] > 12.0
    assert res_stl["max_ugiecie_mm"] > 1.0
    assert res_stl["SF_XY"] >= 2.0
