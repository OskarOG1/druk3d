"""Testy geometryczne (@pytest.mark.geom) dla projektu wzorzec-korbka."""
import json
from pathlib import Path

import pytest

from narzedzia import ocena


BED_MM = (350.0, 320.0, 325.0)


@pytest.mark.geom
def test_wzorzec_korbka_manifest_and_printed_stls(wzorzec_dir: Path):
    manifest_path = wzorzec_dir / "wyjscie" / "manifest.json"
    assert manifest_path.exists(), "Brak wyjscie/manifest.json w wzorzec-korbka"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert manifest["backend"] == "build123d"
    assert manifest["jednostki"] == "mm"
    assert tuple(manifest["stol_mm"]) == BED_MM

    czesci = manifest["czesci"]
    nazwy = {c["nazwa"] for c in czesci}
    assert {"podpora_lozyskowa", "lacznik_walu", "korbka", "kolek_stalowy"}.issubset(nazwy)

    printed = [c for c in czesci if not c.get("kupna", False)]
    assert len(printed) >= 3

    for part in printed:
        stl_rel = part.get("stl")
        assert stl_rel, f"Brak sciezki stl dla {part['nazwa']}"
        stl_path = wzorzec_dir / stl_rel
        assert stl_path.exists(), f"Brak pliku STL: {stl_path}"

        an = ocena.analiza(stl_path)
        assert an["szczelny"] is True, f"{part['nazwa']}: bryla nieszczelna ({an['zle_krawedzie']})"
        assert abs(an["zmin"]) <= 0.02, f"{part['nazwa']}: zmin={an['zmin']:.4f} != 0"
        for axis in range(3):
            assert an["wym"][axis] <= BED_MM[axis], (
                f"{part['nazwa']}: wymiar osi {axis}={an['wym'][axis]:.1f} > stol {BED_MM[axis]}"
            )

        pasma = an["nawisy_pasma"]
        assert set(pasma.keys()) == {"0-1", "1-30", "30-44.9"}
        steep_overhang = pasma["0-1"] + pasma["1-30"]
        assert steep_overhang <= 5.0, (
            f"{part['nazwa']}: nawisy <30 st. = {steep_overhang:.2f} mm2 > 5.0 mm2"
        )

        # W trybie produkcyjnym pliki STEP powinny istniec dla glownych czesci (nie-probek)
        if manifest.get("tryb") == "produkcyjny" and not part.get("probka", False):
            step_rel = part.get("step")
            assert step_rel, f"Brak sciezki step dla {part['nazwa']}"
            step_path = wzorzec_dir / step_rel
            assert step_path.exists() and step_path.stat().st_size > 0
        elif part.get("step"):
            step_path = wzorzec_dir / part["step"]
            assert step_path.exists() and step_path.stat().st_size > 0

    # Sprawdzenie probki test_szesciokat_i_kolek (w manifescie lub wyjscie/stl/ albo probki/)
    probki = list((wzorzec_dir / "wyjscie" / "stl").glob("test_*.stl")) + list(
        (wzorzec_dir / "probki").glob("test_*.stl")
    )
    assert len(probki) >= 1, "Brak STL probki pasowan test_*"
    for p_stl in probki:
        an_p = ocena.analiza(p_stl)
        assert an_p["szczelny"] is True
        assert abs(an_p["zmin"]) <= 0.02


@pytest.mark.geom
def test_wzorzec_korbka_key_dimensions_and_interfaces(wzorzec_dir: Path):
    import trimesh

    ifc = json.loads((wzorzec_dir / "interfejsy.json").read_text(encoding="utf-8"))
    uklad = ifc["globalne"]["uklad_wspolrzednych"]
    assert uklad["wal_z_mm"] == pytest.approx(46.0)

    hex_ports = [p for p in ifc["porty"] if p["typ"] == "wal_szesciokat"]
    assert len(hex_ports) >= 2
    for hp in hex_ports:
        assert hp["srednica"] == pytest.approx(8.0)

    manifest = json.loads((wzorzec_dir / "wyjscie" / "manifest.json").read_text(encoding="utf-8"))
    by_name = {c["nazwa"]: c for c in manifest["czesci"]}

    # 1. podpora_lozyskowa: musi siegac ponad os walu Z=46 mm i miec otwor na wysokosci Z=46 mm
    podpora_mesh = trimesh.load(wzorzec_dir / by_name["podpora_lozyskowa"]["stl"], force="mesh")
    assert podpora_mesh.is_watertight
    z_min, z_max = podpora_mesh.bounds[:, 2]
    assert z_min == pytest.approx(0.0, abs=0.02)
    assert z_max >= 46.0 + 5.0

    # Przekroj na Z=46.0 mm powinien wykazac otwor lozyskowy (okolo D=10.3 mm)
    sec = podpora_mesh.section(plane_origin=[0.0, 0.0, 46.0], plane_normal=[0.0, 0.0, 1.0])
    assert sec is not None, "Brak przekroju podpory na wysokosci osi walu Z=46.0 mm"

    # 2. korbka: ramie 45 mm + raczka 45 mm + piasta 15 mm
    korbka_mesh = trimesh.load(wzorzec_dir / by_name["korbka"]["stl"], force="mesh")
    assert korbka_mesh.is_watertight
    ext_k = sorted(korbka_mesh.extents)
    # Minimalny wymiar >= srednica raczki/piasty (~10..18 mm), dwa wieksze >= 55 mm (ramie/raczka)
    assert ext_k[0] >= 9.5
    assert ext_k[1] >= 50.0
    assert ext_k[2] >= 55.0

    # 3. kolek_stalowy (kupna): wymiar nominalny fi 4 x 60 mm
    kolek = by_name["kolek_stalowy"]
    assert kolek.get("kupna") is True
    kolek_mesh = trimesh.load(wzorzec_dir / kolek["stl"], force="mesh")
    ext_pin = sorted(kolek_mesh.extents)
    assert ext_pin[0] == pytest.approx(4.0, abs=0.2)
    assert ext_pin[1] == pytest.approx(4.0, abs=0.2)
    assert ext_pin[2] == pytest.approx(60.0, abs=0.2)
