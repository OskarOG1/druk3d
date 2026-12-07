"""Testy integracyjne (@pytest.mark.integration) dla systemu druk3d v2 i wzorzec-korbka."""
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import pytest

from narzedzia import kontrakt, ocena, stol3mf


def _euler_xyz_matrix(deg_xyz) -> np.ndarray:
    rx, ry, rz = [np.radians(a) for a in deg_xyz]
    cx, sx = np.cos(rx), np.sin(rx)
    cy, sy = np.cos(ry), np.sin(ry)
    cz, sz = np.cos(rz), np.sin(rz)
    mx = np.array([[1, 0, 0, 0], [0, cx, -sx, 0], [0, sx, cx, 0], [0, 0, 0, 1]])
    my = np.array([[cy, 0, sy, 0], [0, 1, 0, 0], [-sy, 0, cy, 0], [0, 0, 0, 1]])
    mz = np.array([[cz, -sz, 0, 0], [sz, cz, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    return mz @ my @ mx


def _build_synthetic_3mf(path: Path, parts: list[tuple[str, Path, tuple[float, float]]]) -> Path:
    """Tworzy poprawny plik .3mf (3D/3dmodel.model) kompatybilny ze stol3mf.sprawdz_3mf()."""
    import trimesh

    objects_xml = []
    items_xml = []
    for idx, (_name, stl_path, (x0, y0)) in enumerate(parts, start=1):
        mesh = trimesh.load(stl_path, force="mesh")
        verts = mesh.vertices
        faces = mesh.faces
        dx = x0 - float(verts[:, 0].min())
        dy = y0 - float(verts[:, 1].min())
        dz = -float(verts[:, 2].min())
        v_xml = "\n".join(f'<vertex x="{v[0]:.4f}" y="{v[1]:.4f}" z="{v[2]:.4f}"/>' for v in verts)
        t_xml = "\n".join(f'<triangle v1="{f[0]}" v2="{f[1]}" v3="{f[2]}"/>' for f in faces)
        objects_xml.append(
            f'<object id="{idx}" type="model"><mesh><vertices>{v_xml}</vertices>'
            f'<triangles>{t_xml}</triangles></mesh></object>'
        )
        items_xml.append(
            f'<item objectid="{idx}" transform="1 0 0 0 1 0 0 0 1 {dx:.4f} {dy:.4f} {dz:.4f}"/>'
        )

    model_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n'
        f'<resources>\n{"".join(objects_xml)}\n</resources>\n'
        f'<build>\n{"".join(items_xml)}\n</build>\n'
        '</model>\n'
    )
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("3D/3dmodel.model", model_xml)
    return path


@pytest.mark.integration
def test_kontrakt_sprawdz_projekt_wzorzec_korbka(wzorzec_dir: Path):
    res = kontrakt.sprawdz_projekt("wzorzec-korbka")
    assert res["ok"] is True, f"Bledy kontraktu: {res['bledy']}"
    assert res["bledy"] == []
    assert res["bom"] is not None and res["bom"]["ok"] is True

    res_path = kontrakt.sprawdz_projekt(wzorzec_dir)
    assert res_path["ok"] is True


def _points_in_mesh(mesh, pts: np.ndarray) -> np.ndarray:
    """Punkt-w-bryle (ray +Z, parzystosc przeciec trojkatow) bez zaleznosci od rtree."""
    tris = mesh.triangles  # (T, 3, 3)
    v0 = tris[:, 0, :]
    v1 = tris[:, 1, :]
    v2 = tris[:, 2, :]

    tx_min = np.minimum(np.minimum(v0[:, 0], v1[:, 0]), v2[:, 0])
    tx_max = np.maximum(np.maximum(v0[:, 0], v1[:, 0]), v2[:, 0])
    ty_min = np.minimum(np.minimum(v0[:, 1], v1[:, 1]), v2[:, 1])
    ty_max = np.maximum(np.maximum(v0[:, 1], v1[:, 1]), v2[:, 1])

    e1 = v1 - v0
    e2 = v2 - v0
    # Dla promienia +Z (dir = [0, 0, 1]): det = -(e1_x * e2_y - e1_y * e2_x)
    det = -(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
    valid_tri = np.abs(det) > 1e-12

    inside = np.zeros(len(pts), dtype=bool)
    for i, (px, py, pz) in enumerate(pts):
        cand = valid_tri & (tx_min <= px) & (px <= tx_max) & (ty_min <= py) & (py <= ty_max)
        if not np.any(cand):
            continue
        inv_det = 1.0 / det[cand]
        s_x = px - v0[cand, 0]
        s_y = py - v0[cand, 1]
        # u = (-s_x * e2_y + s_y * e2_x) * inv_det
        u = (-s_x * e2[cand, 1] + s_y * e2[cand, 0]) * inv_det
        # v = (D . (s x e1)) * inv_det = (s_x * e1_y - s_y * e1_x) * inv_det
        v = (s_x * e1[cand, 1] - s_y * e1[cand, 0]) * inv_det
        hit_uv = (u >= 0.0) & (v >= 0.0) & (u + v <= 1.0)
        if not np.any(hit_uv):
            continue
        # t = (e1 x s . e2) * inv_det = ((e1_x * e2_y - e1_y * e2_x)*sz? Nie: q = s x e1; t = (e2 . q) * inv_det)
        s_z = pz - v0[cand, 2]
        qx = s_y * e1[cand, 2] - s_z * e1[cand, 1]
        qy = s_z * e1[cand, 0] - s_x * e1[cand, 2]
        qz = s_x * e1[cand, 1] - s_y * e1[cand, 0]
        t = (e2[cand, 0] * qx + e2[cand, 1] * qy + e2[cand, 2] * qz) * inv_det
        hits = int(np.sum(t[hit_uv] > 1e-6))
        inside[i] = (hits % 2) == 1
    return inside


@pytest.mark.integration
def test_wzorzec_assembly_alignment_and_non_intersection(wzorzec_dir: Path):
    import trimesh

    manifest = json.loads((wzorzec_dir / "wyjscie" / "manifest.json").read_text(encoding="utf-8"))
    assembled = {}
    for c in manifest["czesci"]:
        mesh = trimesh.load(wzorzec_dir / c["stl"], force="mesh").copy()
        tf = _euler_xyz_matrix(c.get("rotacja_zlozenia_deg", [0.0, 0.0, 0.0]))
        tf[:3, 3] = np.array(c.get("pozycja_zlozenia", [0.0, 0.0, 0.0]), dtype=float)
        mesh.apply_transform(tf)
        assembled[c["nazwa"]] = mesh

    # Podpora, lacznik walu i korbka musza obejmowac os walu Z=46.0 mm
    for name in ("podpora_lozyskowa", "lacznik_walu", "korbka"):
        bmin, bmax = assembled[name].bounds
        assert bmin[2] <= 46.0 <= bmax[2], f"{name}: os Z=46 poza zakresem {bmin[2]:.1f}..{bmax[2]:.1f}"

    # Kolek stalowy w raczce korbki lezy na promieniu korbki R=45.0 mm od osi walu (Y=0, Z=46)
    pin_center = assembled["kolek_stalowy"].bounds.mean(axis=0)
    crank_radius = float(np.hypot(pin_center[1], pin_center[2] - 46.0))
    assert crank_radius == pytest.approx(45.0, abs=0.2)
    k_min, k_max = assembled["korbka"].bounds
    p_min, p_max = assembled["kolek_stalowy"].bounds
    assert k_min[0] - 0.1 <= p_min[0] and p_max[0] <= k_max[0] + 0.1

    # Czesci nie-wspolpracujace bezposrednio nie moga na siebie nachodzic
    non_mating = [
        ("podpora_lozyskowa", "korbka"),
        ("podpora_lozyskowa", "kolek_stalowy"),
    ]
    for a_name, b_name in non_mating:
        ma, mb = assembled[a_name], assembled[b_name]
        pts_b = mb.sample(400)
        inside_a = _points_in_mesh(ma, pts_b)
        assert not np.any(inside_a), f"Kolizja miedzy {a_name} a {b_name} ({inside_a.sum()} punktow wewnatrz)"

    # Pary wspolpracujace z luzem (podpora/lacznik i lacznik/korbka) nie moga miec duzej kolizji brylowej
    for a_name, b_name in (("podpora_lozyskowa", "lacznik_walu"), ("lacznik_walu", "korbka")):
        ma, mb = assembled[a_name], assembled[b_name]
        pts_b, _ = trimesh.sample.sample_surface(mb, 500, seed=42)
        inside_frac = float(np.mean(_points_in_mesh(ma, pts_b)))
        assert inside_frac < 0.05, f"Zbyt duze przenikanie {a_name}/{b_name}: {inside_frac:.2%}"


@pytest.mark.integration
def test_stol3mf_layout_and_3mf_validation(wzorzec_dir: Path, tmp_path: Path):
    manifest = json.loads((wzorzec_dir / "wyjscie" / "manifest.json").read_text(encoding="utf-8"))
    sx, sy = float(manifest["stol_mm"][0]), float(manifest["stol_mm"][1])
    printed = [c for c in manifest["czesci"] if not c.get("kupna", False)]

    czesci_wym = []
    for c in printed:
        p = wzorzec_dir / c["stl"]
        b, n = stol3mf.czytaj(p)
        x0, x1, y0, y1 = stol3mf.granice(b, n)
        czesci_wym.append((str(p), x1 - x0, y1 - y0))

    poz = stol3mf.uloz(czesci_wym, sx, sy)
    assert len(poz) == len(printed)

    # Poprawny 3MF z uloz()
    valid_3mf = _build_synthetic_3mf(
        tmp_path / "stol_ok.3mf",
        [(Path(p).stem, Path(p), poz[p]) for p, _, _ in czesci_wym],
    )
    count, bounds, bledy = stol3mf.sprawdz_3mf(str(valid_3mf), sx, sy)
    assert count == len(printed)
    assert bledy == []
    assert bounds[0] >= 0.0 and bounds[2] >= 0.0
    assert bounds[1] <= sx and bounds[3] <= sy

    # Kolizyjny 3MF (dwa obiekty w tym samym miejscu) musi zostac wykryty
    p0 = Path(czesci_wym[0][0])
    colliding_3mf = _build_synthetic_3mf(
        tmp_path / "stol_kolizja.3mf",
        [(p0.stem + "_1", p0, (20.0, 20.0)), (p0.stem + "_2", p0, (20.0, 20.0))],
    )
    _, _, bad_bledy = stol3mf.sprawdz_3mf(str(colliding_3mf), sx, sy)
    assert any("nakladaja" in err for err in bad_bledy)


@pytest.mark.integration
def test_ocena_per_material_and_kupna_skip(
    repo_root: Path, wzorzec_dir: Path, tmp_path: Path, monkeypatch
):
    # Kopiujemy wzorzec-korbka i materialy.json do tmp_path, aby nie modyfikowac repozytorium
    tmp_narzedzia = tmp_path / "narzedzia"
    tmp_narzedzia.mkdir(parents=True)
    shutil.copy2(repo_root / "narzedzia" / "materialy.json", tmp_narzedzia / "materialy.json")
    tmp_proj = tmp_path / "projekty" / "wzorzec-korbka"
    shutil.copytree(wzorzec_dir, tmp_proj)

    monkeypatch.setattr(ocena, "ROOT", tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        ["ocena.py", "wzorzec-korbka", "--stol", "350x320x325", "--ruch-z-pliku"],
    )
    ocena.main()

    raport_path = tmp_proj / "4_ocena.md"
    assert raport_path.exists()
    raport = raport_path.read_text(encoding="utf-8")

    # Zachowane 9 kolumn podstawowych + Material i Pasma
    assert "| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ |" in raport
    assert "Material" in raport
    assert "PETG" in raport

    # Czesc kupna (kolek_stalowy) nie moze byc wliczona jako drukowana / cieta jak PETG
    # Powinna byc pominieta z sum druku lub oznaczona jako kupna
    lines_korbka = [l for l in raport.splitlines() if l.startswith("| korbka ")]
    assert len(lines_korbka) == 1
    assert "PETG" in lines_korbka[0]

    lines_kolek = [l for l in raport.splitlines() if "kolek_stalowy" in l and l.startswith("|")]
    if lines_kolek:
        assert "kupna" in lines_kolek[0].lower() or "pominiet" in lines_kolek[0].lower()

    # Jesli brak PrusaSlicera, musi pojawic sie czytelny komunikat w ## Uwagi
    if ocena.znajdz_prusaslicer() is None:
        assert "PrusaSlicer" in raport


@pytest.mark.integration
def test_wizualizuj_full_outputs_and_legacy_skip(repo_root: Path, tmp_path: Path):
    wiz_script = repo_root / "narzedzia" / "wizualizuj.py"
    out_dir = tmp_path / "podglad_wzorzec"

    r = subprocess.run(
        [sys.executable, str(wiz_script), "wzorzec-korbka", "--co", "wszystko", "--out", str(out_dir)],
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert r.returncode == 0, f"wizualizuj nie powiodl sie:\n{r.stdout}\n{r.stderr}"

    pngs = list(out_dir.glob("*.png"))
    names = {p.name for p in pngs}
    assert any(n.startswith("mapa_nawisow") for n in names), f"Brak mapa_nawisow*.png w {names}"
    assert any(n.startswith("przekroj_") for n in names), f"Brak przekroj_*.png w {names}"
    assert "zlozenie.png" in names
    assert "rozstrzelony.png" in names
    assert "wykres_sf.png" in names
    assert "wykres_kinematyka.png" in names
    for p in pngs:
        assert p.stat().st_size > 1000
        assert p.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"

    glb = out_dir / "podglad_3d.glb"
    html = out_dir / "podglad_3d.html"
    assert glb.exists() and glb.read_bytes()[:4] == b"glTF"
    assert html.exists() and html.stat().st_size > 2000
    html_txt = html.read_text(encoding="utf-8")
    assert not re.search(r'<script[^>]+src=["\']https?://', html_txt, re.IGNORECASE), (
        "podglad_3d.html musi dzialac offline bez zewnetrznego CDN"
    )

    # Kompatybilnosc wsteczna: projekt bez obciazenia.json (silnik-wydech) pomija wykresy bez bledu
    out_legacy = tmp_path / "podglad_wydech"
    r_leg = subprocess.run(
        [sys.executable, str(wiz_script), "silnik-wydech", "--co", "wszystko", "--out", str(out_legacy)],
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert r_leg.returncode == 0, f"wizualizuj na silnik-wydech zawiodl:\n{r_leg.stdout}\n{r_leg.stderr}"
    assert (out_legacy / "podglad_3d.html").exists()
    assert (out_legacy / "zlozenie.png").exists()


@pytest.mark.integration
def test_wzorzec_generuj_lekki_and_produkcyjny(wzorzec_dir: Path, tmp_path: Path):
    # Kopiujemy zrodla wzorzec-korbka do tmp_path, by przetestowac oba tryby bez mutacji repo
    tmp_proj = tmp_path / "wzorzec-korbka"
    tmp_proj.mkdir()
    for fname in ("spec.json", "interfejsy.json", "obciazenia.json"):
        src = wzorzec_dir / fname
        if src.exists():
            shutil.copy2(src, tmp_proj / fname)
    shutil.copytree(wzorzec_dir / "model", tmp_proj / "model")

    gen_script = tmp_proj / "model" / "generuj.py"

    # 1. Tryb lekki
    r_lekki = subprocess.run(
        [sys.executable, str(gen_script), "--tryb", "lekki"],
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert r_lekki.returncode == 0, f"--tryb lekki blad:\n{r_lekki.stdout}\n{r_lekki.stderr}"
    man_lekki = json.loads((tmp_proj / "wyjscie" / "manifest.json").read_text(encoding="utf-8"))
    assert man_lekki["tryb"] == "lekki"
    assert man_lekki["backend"] == "build123d"
    for c in man_lekki["czesci"]:
        assert (tmp_proj / c["stl"]).exists()
        if not c.get("probka", False) or c.get("glb"):
            assert (tmp_proj / c["glb"]).exists()

    # 2. Tryb produkcyjny
    r_prod = subprocess.run(
        [sys.executable, str(gen_script), "--tryb", "produkcyjny"],
        capture_output=True,
        text=True,
        timeout=240,
    )
    assert r_prod.returncode == 0, f"--tryb produkcyjny blad:\n{r_prod.stdout}\n{r_prod.stderr}"
    man_prod = json.loads((tmp_proj / "wyjscie" / "manifest.json").read_text(encoding="utf-8"))
    assert man_prod["tryb"] == "produkcyjny"
    for c in man_prod["czesci"]:
        assert (tmp_proj / c["stl"]).exists()
        if not c.get("probka", False) or c.get("step"):
            assert (tmp_proj / c["step"]).exists()
        if not c.get("probka", False) or c.get("glb"):
            assert (tmp_proj / c["glb"]).exists()
