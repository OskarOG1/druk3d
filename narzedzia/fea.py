"""Analiza wytrzymałościowa 3D FEA (gmsh + scikit-fem, opcjonalny backend CalculiX ccx).

Uzycie CLI:
  python narzedzia/fea.py <plik_step_lub_stl> --material PETG --os-druku Z --utwierdzenie "x<=10" --sila 0,0,-25 --obszar-sily "x>=45" --out wynik_fea.json --out-png fea.png
  python narzedzia/fea.py --konfig obciazenia.json --czesc korbka
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

_ROOT = str(Path(__file__).resolve().parent.parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from narzedzia.fizyka import zaladuj_materialy


def _parsuj_prog(tekst: str) -> tuple[str, str, float]:
    m = re.match(r"^\s*([xyzXYZ])\s*(<=|>=|<|>|=)\s*([-+]?\d+(?:\.\d+)?)\s*$", tekst)
    if not m:
        raise ValueError(f"Nieprawidlowy zapis warunku '{tekst}' (np. 'x<=10').")
    return m.group(1).lower(), m.group(2), float(m.group(3))


def _wybierz_wezly(pts: np.ndarray, kandydaci: np.ndarray, selektor: Any, nazwa: str) -> np.ndarray:
    """Wybiera indeksy wezlow spelniajace warunek geometryczny (box, prog tekstowy lub dict)."""
    if selektor is None:
        raise ValueError(f"Brak definicji obszaru dla '{nazwa}'.")

    sub_pts = pts[kandydaci]
    mask = np.ones(len(kandydaci), dtype=bool)

    if isinstance(selektor, (list, tuple)) and len(selektor) == 6:
        xmin, ymin, zmin, xmax, ymax, zmax = (float(v) for v in selektor)
        tol = 1e-4
        mask = (
            (sub_pts[:, 0] >= xmin - tol) & (sub_pts[:, 0] <= xmax + tol)
            & (sub_pts[:, 1] >= ymin - tol) & (sub_pts[:, 1] <= ymax + tol)
            & (sub_pts[:, 2] >= zmin - tol) & (sub_pts[:, 2] <= zmax + tol)
        )
    elif isinstance(selektor, str):
        os_str, op, val = _parsuj_prog(selektor)
        col = {"x": 0, "y": 1, "z": 2}[os_str]
        coord = sub_pts[:, col]
        tol = 1e-4
        if op == "<=":
            mask = coord <= val + tol
        elif op == ">=":
            mask = coord >= val - tol
        elif op == "<":
            mask = coord < val
        elif op == ">":
            mask = coord > val
        else:
            mask = np.abs(coord - val) <= max(0.05, tol)
    elif isinstance(selektor, dict):
        if "box" in selektor:
            return _wybierz_wezly(pts, kandydaci, selektor["box"], nazwa)
        os_str = str(selektor.get("os", "X")).strip().lower()
        col = {"x": 0, "y": 1, "z": 2}[os_str]
        coord = sub_pts[:, col]
        tol = 1e-4
        if "zakres" in selektor:
            lo, hi = float(selektor["zakres"][0]), float(selektor["zakres"][1])
            mask = (coord >= lo - tol) & (coord <= hi + tol)
        else:
            if selektor.get("min") is not None:
                mask &= coord >= float(selektor["min"]) - tol
            if selektor.get("max") is not None:
                mask &= coord <= float(selektor["max"]) + tol
    else:
        raise ValueError(f"Nieobslugiwany format selektora dla '{nazwa}': {selektor!r}")

    wybrane = kandydaci[mask]
    if len(wybrane) == 0:
        # Fallback do wszystkich wezlow siatki
        all_idx = np.arange(len(pts), dtype=np.int64)
        if len(kandydaci) != len(pts):
            return _wybierz_wezly(pts, all_idx, selektor, nazwa)
        bmin = pts.min(axis=0).tolist()
        bmax = pts.max(axis=0).tolist()
        raise ValueError(
            f"Nie znaleziono zadnych wezlow dla '{nazwa}' ({selektor!r}). Zakres siatki: min={bmin}, max={bmax}."
        )
    return wybrane


def _generuj_siatke_gmsh(geometria_path: Path, rozmiar_siatki_mm: float) -> tuple[np.ndarray, np.ndarray]:
    """Generuje siatke Tet4 przy uzyciu gmsh z pliku STEP lub STL."""
    import gmsh

    ext = geometria_path.suffix.lower()
    if ext not in (".step", ".stp", ".stl"):
        raise ValueError(f"Nieobslugiwany format geometrii: '{ext}' (oczekiwano .step/.stp/.stl).")
    if not geometria_path.exists():
        raise FileNotFoundError(f"Brak pliku geometrii: {geometria_path}")

    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.add("fea_model")
        gmsh.option.setNumber("Mesh.CharacteristicLengthMin", max(0.2, rozmiar_siatki_mm * 0.5))
        gmsh.option.setNumber("Mesh.CharacteristicLengthMax", float(rozmiar_siatki_mm))

        if ext in (".step", ".stp"):
            gmsh.model.occ.importShapes(str(geometria_path))
            gmsh.model.occ.synchronize()
            vols = gmsh.model.getEntities(3)
            if not vols:
                raise RuntimeError(f"Plik STEP '{geometria_path}' nie zawiera zadnych bryl 3D.")
        else:
            gmsh.merge(str(geometria_path))
            gmsh.model.mesh.classifySurfaces(math.radians(40.0), True, True, math.pi)
            gmsh.model.mesh.createGeometry()
            surfs = gmsh.model.getEntities(2)
            if not surfs:
                raise RuntimeError(f"Plik STL '{geometria_path}' nie zawiera powierzchni.")
            loop = gmsh.model.geo.addSurfaceLoop([s[1] for s in surfs])
            gmsh.model.geo.addVolume([loop])
            gmsh.model.geo.synchronize()

        gmsh.model.mesh.generate(3)
        node_tags, node_coords, _ = gmsh.model.mesh.getNodes()
        if len(node_tags) == 0:
            raise RuntimeError("Gmsh nie wygenerowal zadnych wezlow.")

        coords_raw = np.asarray(node_coords, dtype=np.float64).reshape(-1, 3)
        tag_to_idx = {int(tag): idx for idx, tag in enumerate(node_tags)}

        elem_types, _, elem_node_tags = gmsh.model.mesh.getElements(3)
        tets_list = []
        for etype, enodes in zip(elem_types, elem_node_tags):
            if int(etype) == 4:  # 4-node tetrahedron
                arr = np.asarray(enodes, dtype=np.int64).reshape(-1, 4)
                mapped = np.vectorize(tag_to_idx.__getitem__)(arr)
                tets_list.append(mapped)

        if not tets_list:
            raise RuntimeError("Gmsh nie wygenerowal zadnych elementow Tet4.")

        tets_raw = np.vstack(tets_list)

        # Kompaktuj wezly, aby nie pozostawic nieuzywanych wezlow kontrolnych OCC
        used = np.unique(tets_raw)
        remap = np.empty(len(coords_raw), dtype=np.int64)
        remap[used] = np.arange(len(used), dtype=np.int64)
        pts = coords_raw[used]
        tets = remap[tets_raw]
        return pts, tets
    finally:
        gmsh.finalize()


def _powierzchnia_zewnetrzna(tets: np.ndarray) -> np.ndarray:
    """Wyznacza trojkaty powierzchni zewnetrznej siatki Tet4."""
    faces = np.vstack([
        tets[:, [0, 2, 1]],
        tets[:, [0, 1, 3]],
        tets[:, [1, 2, 3]],
        tets[:, [2, 0, 3]],
    ])
    sorted_faces = np.sort(faces, axis=1)
    _, idx, counts = np.unique(sorted_faces, axis=0, return_index=True, return_counts=True)
    return faces[idx[counts == 1]]


def _rozwiaz_skfem(
    pts: np.ndarray,
    tets: np.ndarray,
    mat: dict[str, Any],
    os_druku: str,
    warunki_brzegowe: dict[str, Any],
) -> dict[str, Any]:
    """Rozwiazuje liniowa sprezystosc 3D w scikit-fem oraz wykonuje projekcje P1 L2 naprezen."""
    from scipy.sparse.linalg import spsolve
    from skfem import Basis, BilinearForm, DiscreteField, ElementTetP1, ElementVector, LinearForm, MeshTet, asm, condense, solve
    from skfem.models.elasticity import linear_elasticity

    mesh = MeshTet(pts.T, tets.T)
    e_vec = ElementVector(ElementTetP1())
    basis = Basis(mesh, e_vec)
    s_basis = Basis(mesh, ElementTetP1())

    E_MPa = float(mat["E_xy_MPa"])
    nu = float(mat["nu"])
    lam = E_MPa * nu / ((1.0 + nu) * (1.0 - 2.0 * nu))
    mu = E_MPa / (2.0 * (1.0 + nu))

    boundary = np.asarray(mesh.boundary_nodes(), dtype=np.int64)
    clamp_nodes = _wybierz_wezly(pts, boundary, warunki_brzegowe.get("utwierdzenie"), "utwierdzenie")

    obc = warunki_brzegowe.get("obciazenie") or {}
    sila_N = obc.get("sila_N")
    if not isinstance(sila_N, (list, tuple)) or len(sila_N) != 3:
        raise ValueError("warunki_brzegowe['obciazenie']['sila_N'] musi byc wektorem [fx, fy, fz].")
    load_nodes = _wybierz_wezly(pts, boundary, obc.get("obszar"), "obciazenie.obszar")

    K = asm(linear_elasticity(lam, mu), basis)
    f = np.zeros(basis.N, dtype=np.float64)
    for d in range(3):
        f[basis.nodal_dofs[d, load_nodes]] += float(sila_N[d]) / len(load_nodes)

    D = basis.nodal_dofs[:, clamp_nodes].ravel()
    u = solve(*condense(K, f, D=D))

    u_nodal = u[basis.nodal_dofs]
    u_mag = np.linalg.norm(u_nodal, axis=0)

    # Projekcja L2 naprezen na wezly P1
    u_grad = basis.interpolate(u).grad  # (3, 3, n_elem, n_qp)
    eps = 0.5 * (u_grad + np.swapaxes(u_grad, 0, 1))
    tr_eps = eps[0, 0] + eps[1, 1] + eps[2, 2]

    komponenty_qp = [
        2.0 * mu * eps[0, 0] + lam * tr_eps,  # sxx
        2.0 * mu * eps[1, 1] + lam * tr_eps,  # syy
        2.0 * mu * eps[2, 2] + lam * tr_eps,  # szz
        2.0 * mu * eps[0, 1],                 # sxy
        2.0 * mu * eps[1, 2],                 # syz
        2.0 * mu * eps[0, 2],                 # sxz
    ]

    mass = asm(BilinearForm(lambda u_f, v_f, w: u_f * v_f), s_basis).tocsc()
    rhs_cols = []
    for s_qp in komponenty_qp:
        rhs = asm(LinearForm(lambda v_f, w: w.stress * v_f), s_basis, stress=DiscreteField(s_qp))
        rhs_cols.append(rhs)
    rhs_mat = np.column_stack(rhs_cols)
    nodal_stress = spsolve(mass, rhs_mat)
    if nodal_stress.ndim == 1:
        nodal_stress = nodal_stress[:, None]

    sxx, syy, szz, sxy, syz, sxz = (nodal_stress[:, i] for i in range(6))
    vm = np.sqrt(
        0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2)
        + 3.0 * (sxy**2 + syz**2 + sxz**2)
    )

    os_u = os_druku.upper()
    if os_u == "X":
        sigma_layer = sxx
    elif os_u == "Y":
        sigma_layer = syy
    elif os_u == "Z":
        sigma_layer = szz
    else:
        raise ValueError(f"Nieprawidlowa os_druku '{os_druku}' (X/Y/Z).")

    max_vm = float(vm.max())
    p99_vm = float(np.percentile(vm, 99.0))
    max_sigma_zz = max(float(sigma_layer.max()), 0.0)
    max_u = float(u_mag.max())

    sf_xy = float(mat["sigma_xy_MPa"]) / max(max_vm, 1e-6)
    sf_z = float(mat["sigma_z_MPa"]) / max(max_sigma_zz, 1e-6)

    return {
        "max_von_mises_MPa": max_vm,
        "p99_von_mises_MPa": p99_vm,
        "max_sigma_zz_MPa": max_sigma_zz,
        "max_ugiecie_mm": max_u,
        "SF_XY": sf_xy,
        "SF_Z": sf_z,
        "zaliczony": bool(sf_xy >= 2.0 and sf_z >= 2.0),
        "_nodal_vm": vm,
    }


def _rysuj_mape_naprezen(
    pts: np.ndarray,
    tets: np.ndarray,
    nodal_vm: np.ndarray,
    wynik: dict[str, Any],
    out_png: Path,
) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import cm, colors
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    surf_tris = _powierzchnia_zewnetrzna(tets)
    face_vm = nodal_vm[surf_tris].mean(axis=1)
    verts = pts[surf_tris]

    fig = plt.figure(figsize=(10, 7), dpi=150)
    ax = fig.add_subplot(111, projection="3d")

    vmax = max(float(face_vm.max()), 1e-3)
    norm = colors.Normalize(vmin=0.0, vmax=vmax)
    cmap = plt.get_cmap("turbo")
    face_colors = cmap(norm(face_vm))

    poly = Poly3DCollection(verts, facecolors=face_colors, edgecolor="none", antialiased=False)
    ax.add_collection3d(poly)

    pmin = pts.min(axis=0)
    pmax = pts.max(axis=0)
    center = 0.5 * (pmin + pmax)
    span = max(float((pmax - pmin).max()), 1.0) * 0.55
    ax.set_xlim(center[0] - span, center[0] + span)
    ax.set_ylim(center[1] - span, center[1] + span)
    ax.set_zlim(center[2] - span, center[2] + span)
    ax.set_box_aspect([1, 1, 1])
    ax.set_xlabel("X [mm]")
    ax.set_ylabel("Y [mm]")
    ax.set_zlabel("Z [mm]")
    ax.view_init(elev=25, azim=-55)

    mappable = cm.ScalarMappable(norm=norm, cmap=cmap)
    mappable.set_array(face_vm)
    cbar = fig.colorbar(mappable, ax=ax, shrink=0.72, pad=0.08)
    cbar.set_label("Naprezenie von Mises [MPa]")

    tytul = (
        f"FEA 3D ({wynik['material']}, os druku {wynik['os_druku']}) | "
        f"max vM={wynik['max_von_mises_MPa']:.2f} MPa, p99={wynik['p99_von_mises_MPa']:.2f} MPa\n"
        f"max sigma_zz={wynik['max_sigma_zz_MPa']:.2f} MPa, "
        f"SF_XY={wynik['SF_XY']:.2f}, SF_Z={wynik['SF_Z']:.2f}, "
        f"ugiecie={wynik['max_ugiecie_mm']:.3f} mm"
    )
    ax.set_title(tytul, fontsize=10)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def generuj_inp_ccx(
    mesh_data: tuple[np.ndarray, np.ndarray] | dict[str, Any],
    material: str | dict[str, Any],
    warunki_brzegowe: dict[str, Any],
    out_inp: str | Path,
) -> Path:
    """Generuje plik wejsciowy CalculiX (.inp) z ortotropowym modelem *ELASTIC, TYPE=ENGINEERING CONSTANTS."""
    if isinstance(mesh_data, dict):
        pts = np.asarray(mesh_data["nodes"], dtype=np.float64)
        tets = np.asarray(mesh_data["elements"], dtype=np.int64)
    else:
        pts, tets = mesh_data
        pts = np.asarray(pts, dtype=np.float64)
        tets = np.asarray(tets, dtype=np.int64)

    baza = zaladuj_materialy()
    mat = material if isinstance(material, dict) else baza[material]
    E_xy = float(mat["E_xy_MPa"])
    E_z = float(mat["E_z_MPa"])
    nu = float(mat["nu"])
    G_xy = E_xy / (2.0 * (1.0 + nu))
    G_xz = E_z / (2.0 * (1.0 + nu))

    all_nodes = np.arange(len(pts), dtype=np.int64)
    clamp_nodes = _wybierz_wezly(pts, all_nodes, warunki_brzegowe.get("utwierdzenie"), "utwierdzenie")
    obc = warunki_brzegowe.get("obciazenie") or {}
    sila = obc.get("sila_N", [0.0, 0.0, 0.0])
    load_nodes = _wybierz_wezly(pts, all_nodes, obc.get("obszar"), "obciazenie.obszar")

    out_path = Path(out_inp)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    lines = ["** Wygenerowano przez druk3d narzedzia/fea.py", "*NODE, NSET=NALL"]
    for idx, (x, y, z) in enumerate(pts, start=1):
        lines.append(f"{idx}, {x:.6f}, {y:.6f}, {z:.6f}")

    lines.append("*ELEMENT, TYPE=C3D4, ELSET=EALL")
    for idx, (n1, n2, n3, n4) in enumerate(tets + 1, start=1):
        lines.append(f"{idx}, {n1}, {n2}, {n3}, {n4}")

    lines.append("*NSET, NSET=CLAMP")
    for nid in clamp_nodes + 1:
        lines.append(f"{nid},")

    lines.append(f"*MATERIAL, NAME={mat.get('nazwa', 'MAT').replace(' ', '_')}")
    lines.append("*ELASTIC, TYPE=ENGINEERING CONSTANTS")
    lines.append(f"{E_xy:.2f}, {E_xy:.2f}, {E_z:.2f}, {nu:.4f}, {nu:.4f}, {nu:.4f}, {G_xy:.2f}, {G_xz:.2f},")
    lines.append(f"{G_xz:.2f}, 20.0")
    lines.append(f"*SOLID SECTION, ELSET=EALL, MATERIAL={mat.get('nazwa', 'MAT').replace(' ', '_')}")

    lines.append("*STEP")
    lines.append("*STATIC")
    lines.append("*BOUNDARY")
    lines.append("CLAMP, 1, 3, 0.0")
    lines.append("*CLOAD")
    fx, fy, fz = (float(c) / len(load_nodes) for c in sila)
    for nid in load_nodes + 1:
        if fx != 0.0:
            lines.append(f"{nid}, 1, {fx:.6f}")
        if fy != 0.0:
            lines.append(f"{nid}, 2, {fy:.6f}")
        if fz != 0.0:
            lines.append(f"{nid}, 3, {fz:.6f}")

    lines.append("*NODE PRINT, NSET=NALL")
    lines.append("U")
    lines.append("*EL PRINT, ELSET=EALL")
    lines.append("S")
    lines.append("*NODE FILE")
    lines.append("U")
    lines.append("*EL FILE")
    lines.append("S")
    lines.append("*END STEP")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def parsuj_wyniki_ccx(dat_lub_frd_path: str | Path) -> dict[str, float]:
    """Parsuje wyniki naprezen i przemieszczen z pliku CalculiX .dat lub .frd."""
    p = Path(dat_lub_frd_path)
    if not p.exists():
        raise FileNotFoundError(f"Brak pliku wynikow CalculiX: {p}")
    txt = p.read_text(encoding="utf-8", errors="ignore")

    u_mags: list[float] = []
    vm_vals: list[float] = []
    szz_vals: list[float] = []

    if p.suffix.lower() == ".dat":
        mode = None
        for line in txt.splitlines():
            low = line.lower()
            if "displacements" in low:
                mode = "U"
                continue
            if "stresses" in low:
                mode = "S"
                continue
            nums = re.findall(r"[-+]?\d+\.\d+(?:[eE][-+]?\d+)?", line)
            if mode == "U" and len(nums) >= 3:
                ux, uy, uz = float(nums[-3]), float(nums[-2]), float(nums[-1])
                u_mags.append(math.sqrt(ux * ux + uy * uy + uz * uz))
            elif mode == "S" and len(nums) >= 6:
                sxx, syy, szz, sxy, sxz, syz = (float(v) for v in nums[-6:])
                vm = math.sqrt(
                    0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2)
                    + 3.0 * (sxy * sxy + syz * syz + sxz * sxz)
                )
                vm_vals.append(vm)
                szz_vals.append(szz)
    else:
        # Format FRD (-1 node lines, 12 chars per float)
        mode = None
        for line in txt.splitlines():
            if "DISP" in line:
                mode = "U"
                continue
            if "STRESS" in line:
                mode = "S"
                continue
            if line.startswith(" -3"):
                mode = None
                continue
            if line.startswith(" -1"):
                nums = [float(v) for v in re.findall(r"[-+]?\d+\.\d+[eE][-+]?\d+", line)]
                if mode == "U" and len(nums) >= 3:
                    ux, uy, uz = nums[0], nums[1], nums[2]
                    u_mags.append(math.sqrt(ux * ux + uy * uy + uz * uz))
                elif mode == "S" and len(nums) >= 6:
                    sxx, syy, szz, sxy, syz, sxz = nums[:6]
                    vm = math.sqrt(
                        0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2)
                        + 3.0 * (sxy * sxy + syz * syz + sxz * sxz)
                    )
                    vm_vals.append(vm)
                    szz_vals.append(szz)

    max_vm = max(vm_vals) if vm_vals else 0.0
    p99_vm = float(np.percentile(vm_vals, 99.0)) if vm_vals else 0.0
    max_szz = max([v for v in szz_vals if v > 0.0], default=0.0)
    max_u = max(u_mags) if u_mags else 0.0
    return {
        "max_von_mises_MPa": max_vm,
        "p99_von_mises_MPa": p99_vm,
        "max_sigma_zz_MPa": max_szz,
        "max_ugiecie_mm": max_u,
    }


def uruchom_fea(
    geometria_path: str | Path,
    material: str = "PLA",
    os_druku: str = "Z",
    warunki_brzegowe: dict[str, Any] | None = None,
    rozmiar_siatki_mm: float = 2.5,
    backend: str = "auto",
    out_json: str | Path | None = None,
    out_png: str | Path | None = None,
) -> dict[str, Any]:
    """Uruchamia pelna analize 3D FEA i zwraca slownik zgodny ze schematem wynik_fea.json."""
    gpath = Path(geometria_path)
    baza = zaladuj_materialy()
    if material not in baza:
        raise ValueError(f"Nieznany material '{material}'. Dostepne: {', '.join(baza.keys())}")
    mat = baza[material]
    os_u = os_druku.upper()
    if os_u not in ("X", "Y", "Z"):
        raise ValueError(f"os_druku musi wynosic 'X', 'Y' lub 'Z' (podano '{os_druku}').")

    ccx_bin = shutil.which("ccx")
    ccx_dostepny = ccx_bin is not None

    if backend == "ccx" and not ccx_dostepny:
        raport = {
            "wersja": "1.0",
            "plik_wejsciowy": str(gpath),
            "material": material,
            "os_druku": os_u,
            "solver": "ccx",
            "ccx_dostepny": False,
            "komunikat": "Brak CalculiX (ccx) na PATH. Zainstaluj CalculiX lub uzyj backend='auto'/'skfem'.",
            "siatka": {"wezly": 0, "elementy": 0, "rozmiar_mm": float(rozmiar_siatki_mm)},
            "max_von_mises_MPa": 0.0,
            "p99_von_mises_MPa": 0.0,
            "max_sigma_zz_MPa": 0.0,
            "max_ugiecie_mm": 0.0,
            "SF_XY": 0.0,
            "SF_Z": 0.0,
            "zaliczony": False,
            "mapa_png": None,
        }
        if out_json:
            Path(out_json).parent.mkdir(parents=True, exist_ok=True)
            Path(out_json).write_text(json.dumps(raport, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return raport

    if warunki_brzegowe is None:
        raise ValueError("Wymagane sa warunki_brzegowe (utwierdzenie i obciazenie).")

    pts, tets = _generuj_siatke_gmsh(gpath, rozmiar_siatki_mm)

    use_ccx = backend == "ccx" and ccx_dostepny
    if use_ccx:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp) / "zadanie"
            generuj_inp_ccx((pts, tets), mat, warunki_brzegowe, job.with_suffix(".inp"))
            proc = subprocess.run([ccx_bin, str(job)], cwd=tmp, capture_output=True, text=True, timeout=300)
            dat_file = job.with_suffix(".dat")
            frd_file = job.with_suffix(".frd")
            if proc.returncode != 0 or (not dat_file.exists() and not frd_file.exists()):
                raise RuntimeError(f"Blad wykonania CalculiX: {(proc.stderr or proc.stdout)[-400:]}")
            ccx_res = parsuj_wyniki_ccx(dat_file if dat_file.exists() else frd_file)
            sf_xy = float(mat["sigma_xy_MPa"]) / max(ccx_res["max_von_mises_MPa"], 1e-6)
            sf_z = float(mat["sigma_z_MPa"]) / max(ccx_res["max_sigma_zz_MPa"], 1e-6)
            solve_res = {
                **ccx_res,
                "SF_XY": sf_xy,
                "SF_Z": sf_z,
                "zaliczony": bool(sf_xy >= 2.0 and sf_z >= 2.0),
                "_nodal_vm": None,
            }
        solver_name = "ccx"
        komunikat = "Analiza wykonana przez CalculiX ccx."
    else:
        solve_res = _rozwiaz_skfem(pts, tets, mat, os_u, warunki_brzegowe)
        solver_name = "scikit-fem"
        if not ccx_dostepny:
            komunikat = "Brak CalculiX (ccx) na PATH — uzyto wbudowanego solvera scikit-fem."
        else:
            komunikat = "Analiza wykonana przez wbudowany solver scikit-fem."

    mapa_png_str: str | None = None
    if out_png and solve_res.get("_nodal_vm") is not None:
        png_path = Path(out_png)
        raport_tmp = {
            "material": material,
            "os_druku": os_u,
            **{k: v for k, v in solve_res.items() if k != "_nodal_vm"},
        }
        _rysuj_mape_naprezen(pts, tets, solve_res["_nodal_vm"], raport_tmp, png_path)
        mapa_png_str = str(png_path)

    raport = {
        "wersja": "1.0",
        "plik_wejsciowy": str(gpath),
        "material": material,
        "os_druku": os_u,
        "solver": solver_name,
        "ccx_dostepny": ccx_dostepny,
        "komunikat": komunikat,
        "siatka": {
            "wezly": int(len(pts)),
            "elementy": int(len(tets)),
            "rozmiar_mm": float(rozmiar_siatki_mm),
        },
        "max_von_mises_MPa": round(solve_res["max_von_mises_MPa"], 4),
        "p99_von_mises_MPa": round(solve_res["p99_von_mises_MPa"], 4),
        "max_sigma_zz_MPa": round(solve_res["max_sigma_zz_MPa"], 4),
        "max_ugiecie_mm": round(solve_res["max_ugiecie_mm"], 5),
        "SF_XY": round(solve_res["SF_XY"], 3),
        "SF_Z": round(solve_res["SF_Z"], 3),
        "zaliczony": solve_res["zaliczony"],
        "mapa_png": mapa_png_str,
    }

    if out_json:
        oj = Path(out_json)
        oj.parent.mkdir(parents=True, exist_ok=True)
        oj.write_text(json.dumps(raport, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return raport


def main() -> None:
    ap = argparse.ArgumentParser(description="Analiza 3D FEA (gmsh + scikit-fem / ccx)")
    ap.add_argument("geometria", nargs="?", help="Sciezka do pliku .step/.stp lub .stl")
    ap.add_argument("--material", default="PLA")
    ap.add_argument("--os-druku", default="Z", choices=["X", "Y", "Z", "x", "y", "z"])
    ap.add_argument("--utwierdzenie", help="Np. 'x<=10' lub JSON [xmin,ymin,zmin,xmax,ymax,zmax]")
    ap.add_argument("--sila", help="Wektor sily fx,fy,fz w N (np. '0,0,-25')")
    ap.add_argument("--obszar-sily", help="Np. 'x>=45' lub JSON")
    ap.add_argument("--siatka", type=float, default=2.5)
    ap.add_argument("--backend", default="auto", choices=["auto", "skfem", "ccx"])
    ap.add_argument("--konfig", help="Plik obciazenia.json zawierajacy konfiguracje fea")
    ap.add_argument("--czesc", help="Nazwa czesci z pliku obciazenia.json")
    ap.add_argument("--out", help="Sciezka wyjsciowa wynik_fea.json")
    ap.add_argument("--out-png", help="Sciezka wyjsciowa mapy naprezen PNG")
    a = ap.parse_args()

    if a.konfig:
        cfg = json.loads(Path(a.konfig).read_text(encoding="utf-8"))
        fea_cfg = cfg.get("fea", {})
        if a.czesc and isinstance(fea_cfg, dict) and a.czesc in fea_cfg:
            fea_cfg = fea_cfg[a.czesc]
        geom = a.geometria or fea_cfg.get("geometria")
        if not geom:
            raise SystemExit("Brak sciezki geometrii w --konfig ani w argumentach.")
        if not Path(geom).is_absolute():
            geom = str(Path(a.konfig).parent / geom)
        wb = fea_cfg["warunki_brzegowe"]
        mat = fea_cfg.get("material", a.material)
        os_d = fea_cfg.get("os_druku", a.os_druku)
        siatka = float(fea_cfg.get("rozmiar_siatki_mm", a.siatka))
    else:
        if not a.geometria or not a.utwierdzenie or not a.sila or not a.obszar_sily:
            raise SystemExit("Podaj geometria, --utwierdzenie, --sila i --obszar-sily (lub --konfig).")
        geom = a.geometria
        mat = a.material
        os_d = a.os_druku
        siatka = a.siatka

        def _parse_sel(s: str) -> Any:
            s_t = s.strip()
            if s_t.startswith("[") or s_t.startswith("{"):
                return json.loads(s_t)
            return s_t

        sila_vec = [float(v) for v in a.sila.split(",")]
        wb = {
            "utwierdzenie": _parse_sel(a.utwierdzenie),
            "obciazenie": {"sila_N": sila_vec, "obszar": _parse_sel(a.obszar_sily)},
        }

    wynik = uruchom_fea(
        geometria_path=geom,
        material=mat,
        os_druku=os_d.upper(),
        warunki_brzegowe=wb,
        rozmiar_siatki_mm=siatka,
        backend=a.backend,
        out_json=a.out,
        out_png=a.out_png,
    )
    print(json.dumps(wynik, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
