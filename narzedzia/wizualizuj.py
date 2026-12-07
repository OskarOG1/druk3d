"""Wizualizator inzynierski dla druk3d v2 (obsluguje manifest.json build123d i fallback forma-3d STL).

Generuje w projekty/<projekt>/wyjscie/podglad/:
  - mapa_nawisow_<czesc>.png (+ mapa_nawisow.png)
  - przekroj_X.png, przekroj_Y.png
  - zlozenie.png, rozstrzelony.png
  - wykres_sf.png, wykres_kinematyka.png (gdy istnieje obciazenia.json / wynik_fea.json)
  - podglad_3d.glb, podglad_3d.html (standalone offline)

Uzycie CLI:
  python narzedzia/wizualizuj.py <projekt> [--co wszystko|nawisy|przekroj|zlozenie|wykresy|html] [--kolor material|modul] [--out <dir>]
  python narzedzia/wizualizuj.py nawisy <plik.stl> [-o <out.png>]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

KOLORY_MATERIALOW: dict[str, tuple[float, float, float, float]] = {
    "PLA": (0.40, 0.76, 0.65, 1.0),
    "PLA+": (0.25, 0.71, 0.77, 1.0),
    "PETG": (0.17, 0.55, 0.75, 1.0),
    "PETG-CF": (0.15, 0.25, 0.45, 1.0),
    "ASA": (0.99, 0.55, 0.38, 1.0),
    "PA12": (0.55, 0.63, 0.80, 1.0),
    "PA12-CF": (0.20, 0.22, 0.26, 1.0),
    "TPU-95A": (0.91, 0.54, 0.76, 1.0),
    "STAL_KOLKI": (0.42, 0.45, 0.49, 1.0),
}

PALETA_MODULOW = [
    (0.12, 0.47, 0.71, 1.0),
    (1.00, 0.50, 0.05, 1.0),
    (0.17, 0.63, 0.17, 1.0),
    (0.84, 0.15, 0.16, 1.0),
    (0.58, 0.40, 0.74, 1.0),
    (0.55, 0.34, 0.29, 1.0),
    (0.89, 0.47, 0.76, 1.0),
    (0.50, 0.50, 0.50, 1.0),
]


def _rozwiaz_projekt(cel: str | Path) -> Path:
    p = Path(cel)
    if p.exists():
        if p.is_file() and p.name == "manifest.json":
            return p.parent.parent
        return p
    return ROOT / "projekty" / str(cel)


def oblicz_nawisy(mesh_lub_stl: trimesh.Trimesh | str | Path) -> tuple[dict[str, float], np.ndarray, np.ndarray, np.ndarray]:
    """Oblicza nawisy dokladnie wg konwencji przeglad/nawisy.py (3 pasma: 0-1, 1-30, 30-44.9)."""
    if isinstance(mesh_lub_stl, trimesh.Trimesh):
        mesh = mesh_lub_stl
    else:
        mesh = trimesh.load(str(mesh_lub_stl), force="mesh")

    tris = mesh.triangles
    u = tris[:, 1] - tris[:, 0]
    w = tris[:, 2] - tris[:, 0]
    n = np.cross(u, w)
    dl = np.linalg.norm(n, axis=1)
    A = dl / 2.0
    nz = n[:, 2] / np.maximum(dl, 1e-12)
    zc = tris[:, :, 2].mean(axis=1)
    zmin = float(tris[:, :, 2].min()) if len(tris) else 0.0

    ok = (zc > zmin + 0.05) & (nz < 0.0)
    ang = np.degrees(np.arccos(np.clip(-nz, -1.0, 1.0)))

    pasma: dict[str, float] = {}
    for lo, hi in ((0, 1), (1, 30), (30, 44.9)):
        m = ok & (ang >= lo) & (ang < hi)
        pasma[f"{lo}-{hi}"] = round(float(A[m].sum()), 2)

    return pasma, ok, ang, zc <= zmin + 0.05


def _ustaw_osie_3d(ax: Any, pts_min: np.ndarray, pts_max: np.ndarray) -> None:
    center = 0.5 * (pts_min + pts_max)
    span = max(float((pts_max - pts_min).max()), 1.0) * 0.55
    ax.set_xlim(center[0] - span, center[0] + span)
    ax.set_ylim(center[1] - span, center[1] + span)
    ax.set_zlim(center[2] - span, center[2] + span)
    ax.set_box_aspect([1, 1, 1])
    ax.set_xlabel("X [mm]", fontsize=8)
    ax.set_ylabel("Y [mm]", fontsize=8)
    ax.set_zlabel("Z [mm]", fontsize=8)


def _probkuj_trojkaty(
    tris: np.ndarray,
    colors: np.ndarray,
    priorytet: np.ndarray | None = None,
    limit: int = 24000,
) -> tuple[np.ndarray, np.ndarray]:
    if len(tris) <= limit:
        return tris, colors
    if priorytet is not None:
        idx_p = np.flatnonzero(priorytet)
        idx_r = np.flatnonzero(~priorytet)
        if len(idx_p) >= limit:
            step = max(1, len(idx_p) // limit)
            sel = idx_p[::step][:limit]
        else:
            rem = limit - len(idx_p)
            step = max(1, len(idx_r) // max(rem, 1))
            sel = np.concatenate([idx_p, idx_r[::step][:rem]])
        return tris[sel], colors[sel]
    step = max(1, len(tris) // limit)
    return tris[::step][:limit], colors[::step][:limit]


def rysuj_mape_nawisow(stl_path: Path, out_png: Path | None = None) -> dict[str, float]:
    """Renderuje 3D mape nawisow PNG i zwraca slownik pasm mm2."""
    mesh = trimesh.load(str(stl_path), force="mesh")
    pasma, ok, ang, dol = oblicz_nawisy(mesh)

    if out_png is not None:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import Patch
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection

        tris = mesh.triangles
        n_tri = len(tris)
        cols = np.tile(np.array([0.62, 0.65, 0.68, 0.92]), (n_tri, 1))
        cols[dol] = [0.82, 0.85, 0.88, 0.95]

        m_safe_down = ok & (ang >= 44.9)
        m_warn = ok & (ang >= 30.0) & (ang < 44.9)
        m_crit = ok & (ang < 30.0)

        cols[m_safe_down] = [0.30, 0.69, 0.31, 0.95]
        cols[m_warn] = [1.00, 0.60, 0.00, 1.00]
        cols[m_crit] = [0.84, 0.15, 0.16, 1.00]

        tris_s, cols_s = _probkuj_trojkaty(tris, cols, priorytet=(m_crit | m_warn), limit=24000)

        fig = plt.figure(figsize=(12, 5.5), dpi=140)
        bmin, bmax = mesh.bounds[0], mesh.bounds[1]

        for idx, (elev, azim, podtytul) in enumerate([
            (25, -55, "Widok izometryczny (gora)"),
            (-25, 125, "Widok od dolu (spod / nawisy)"),
        ], start=1):
            ax = fig.add_subplot(1, 2, idx, projection="3d")
            poly = Poly3DCollection(tris_s, facecolors=cols_s, edgecolor="none", antialiased=False)
            ax.add_collection3d(poly)
            _ustaw_osie_3d(ax, bmin, bmax)
            ax.view_init(elev=elev, azim=azim)
            ax.set_title(podtytul, fontsize=9)

        legenda = [
            Patch(facecolor=(0.84, 0.15, 0.16), label=f"Krytyczne <30° ({pasma['0-1'] + pasma['1-30']:.1f} mm²)"),
            Patch(facecolor=(1.00, 0.60, 0.00), label=f"Uwaga 30–44.9° ({pasma['30-44.9']:.1f} mm²)"),
            Patch(facecolor=(0.30, 0.69, 0.31), label="Bezpieczne >=44.9°"),
            Patch(facecolor=(0.62, 0.65, 0.68), label="Sciany pionowe/gorne"),
        ]
        fig.legend(handles=legenda, loc="lower center", ncol=4, fontsize=8, frameon=True)
        fig.suptitle(
            f"Mapa nawisow: {stl_path.stem} | Pasma [mm²]: 0-1°={pasma['0-1']:.1f}, 1-30°={pasma['1-30']:.1f}, 30-44.9°={pasma['30-44.9']:.1f}",
            fontsize=10,
        )
        out_png.parent.mkdir(parents=True, exist_ok=True)
        fig.tight_layout(rect=[0, 0.07, 1, 0.93])
        fig.savefig(out_png, dpi=140)
        plt.close(fig)

    return pasma


def _macierz_obrotu_deg(rot_deg: list[float] | tuple[float, float, float]) -> np.ndarray:
    rx, ry, rz = (math.radians(float(a)) for a in rot_deg)
    return trimesh.transformations.euler_matrix(rx, ry, rz, axes="sxyz")


def _wczytaj_czesci_projektu(proj_dir: Path, tryb_kolor: str = "material") -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    manifest_path = proj_dir / "wyjscie" / "manifest.json"
    manifest: dict[str, Any] | None = None
    czesci: list[dict[str, Any]] = []

    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for idx, cz in enumerate(manifest.get("czesci", [])):
            stl_rel = cz.get("stl")
            if not stl_rel:
                continue
            stl_path = proj_dir / stl_rel
            if not stl_path.exists():
                stl_path = ROOT / stl_rel
            if not stl_path.exists():
                continue
            mesh = trimesh.load(str(stl_path), force="mesh")
            mat_name = str(cz.get("material", "PLA"))
            mod_name = str(cz.get("modul", cz.get("nazwa", f"mod_{idx}")))
            pos = np.asarray(cz.get("pozycja_zlozenia", [0.0, 0.0, 0.0]), dtype=np.float64)
            rot = cz.get("rotacja_zlozenia_deg", [0.0, 0.0, 0.0])
            exp = np.asarray(cz.get("wektor_rozstrzelenia", [0.0, 0.0, 0.0]), dtype=np.float64)

            T = _macierz_obrotu_deg(rot)
            T[:3, 3] = pos
            mesh_zloz = mesh.copy()
            mesh_zloz.apply_transform(T)

            if tryb_kolor == "modul":
                kolor = PALETA_MODULOW[idx % len(PALETA_MODULOW)]
                etykieta = mod_name
            else:
                kolor = KOLORY_MATERIALOW.get(mat_name, PALETA_MODULOW[idx % len(PALETA_MODULOW)])
                etykieta = mat_name

            czesci.append({
                "nazwa": cz.get("nazwa", stl_path.stem),
                "modul": mod_name,
                "material": mat_name,
                "kupna": bool(cz.get("kupna", False)),
                "probka": bool(cz.get("probka", False)),
                "stl_path": stl_path,
                "mesh_druk": mesh,
                "mesh_zloz": mesh_zloz,
                "wektor_rozstrzelenia": exp,
                "kolor": kolor,
                "etykieta_koloru": etykieta,
            })
    else:
        stls = sorted((proj_dir / "wyjscie" / "stl").glob("*.stl"))
        offset_x = 0.0
        for idx, stl_path in enumerate(stls):
            if stl_path.stem.startswith("test_"):
                continue
            mesh = trimesh.load(str(stl_path), force="mesh")
            mesh_zloz = mesh.copy()
            w = float(mesh.bounds[1][0] - mesh.bounds[0][0])
            mesh_zloz.apply_translation([offset_x - float(mesh.bounds[0][0]), -float(mesh.centroid[1]), 0.0])
            offset_x += w + 15.0
            czesci.append({
                "nazwa": stl_path.stem,
                "modul": stl_path.stem,
                "material": "PLA",
                "kupna": False,
                "probka": False,
                "stl_path": stl_path,
                "mesh_druk": mesh,
                "mesh_zloz": mesh_zloz,
                "wektor_rozstrzelenia": np.array([0.0, 0.0, idx * 20.0], dtype=np.float64),
                "kolor": PALETA_MODULOW[idx % len(PALETA_MODULOW)],
                "etykieta_koloru": "PLA" if tryb_kolor == "material" else stl_path.stem,
            })
        if not czesci and stls:
            for idx, stl_path in enumerate(stls):
                mesh = trimesh.load(str(stl_path), force="mesh")
                czesci.append({
                    "nazwa": stl_path.stem,
                    "modul": stl_path.stem,
                    "material": "PLA",
                    "kupna": False,
                    "probka": True,
                    "stl_path": stl_path,
                    "mesh_druk": mesh,
                    "mesh_zloz": mesh.copy(),
                    "wektor_rozstrzelenia": np.array([0.0, 0.0, idx * 15.0], dtype=np.float64),
                    "kolor": PALETA_MODULOW[idx % len(PALETA_MODULOW)],
                    "etykieta_koloru": "PLA",
                })

    return manifest, czesci


def rysuj_przekroj(czesci: list[dict[str, Any]], os_normalna: str, out_png: Path) -> bool:
    """Generuje przekroj 2D z przeciecia bryl plaszczyzna prostopadla do X lub Y."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if not czesci:
        return False

    os_u = os_normalna.upper()
    normal = np.array([1.0, 0.0, 0.0]) if os_u == "X" else np.array([0.0, 1.0, 0.0])
    all_pts = np.vstack([c["mesh_zloz"].bounds for c in czesci])
    bmin, bmax = all_pts.min(axis=0), all_pts.max(axis=0)
    origin = 0.5 * (bmin + bmax)

    fig, ax = plt.subplots(figsize=(9, 6), dpi=140)
    znaleziono = False

    ax_idx = 0 if os_u == "X" else 1
    span_axis = float(bmax[ax_idx] - bmin[ax_idx])
    offsets = [0.0, 0.1 * span_axis, -0.1 * span_axis, 0.2 * span_axis, -0.2 * span_axis]

    for off in offsets:
        orig_try = origin.copy()
        orig_try[ax_idx] += off
        segments_drawn = 0
        for c in czesci:
            sec = c["mesh_zloz"].section(plane_origin=orig_try, plane_normal=normal)
            if sec is None:
                continue
            pts_3d = sec.vertices
            u_idx = 1 if os_u == "X" else 0
            v_idx = 2
            for ent in sec.entities:
                pts_idx = ent.points
                poly_pts = pts_3d[pts_idx]
                xs = poly_pts[:, u_idx]
                ys = poly_pts[:, v_idx]
                ax.plot(xs, ys, color=c["kolor"][:3], linewidth=1.8, label=c["nazwa"] if segments_drawn == 0 else None)
                if getattr(ent, "closed", False) and len(xs) >= 3:
                    ax.fill(xs, ys, color=c["kolor"][:3], alpha=0.22)
                segments_drawn += 1
                znaleziono = True
        if znaleziono:
            origin = orig_try
            break

    if not znaleziono:
        u_idx = 1 if os_u == "X" else 0
        for c in czesci:
            verts = c["mesh_zloz"].vertices
            ax.scatter(verts[::5, u_idx], verts[::5, 2], s=2, color=c["kolor"][:3], label=c["nazwa"])

    ax.set_aspect("equal", adjustable="box")
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.set_xlabel("Y [mm]" if os_u == "X" else "X [mm]")
    ax.set_ylabel("Z [mm]")
    ax.set_title(f"Przekroj wzdluz plaszczyzny {os_u} = {origin[ax_idx]:.1f} mm")
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        by_label = dict(zip(labels, handles))
        ax.legend(by_label.values(), by_label.keys(), loc="best", fontsize=8)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_png, dpi=140)
    plt.close(fig)
    return True


def rysuj_zlozenie(czesci: list[dict[str, Any]], out_png: Path, rozstrzelony: bool = False, tytul: str = "Zlozenie") -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    if not czesci:
        return

    fig = plt.figure(figsize=(9, 7), dpi=140)
    ax = fig.add_subplot(111, projection="3d")

    wszystkie_bmin = []
    wszystkie_bmax = []
    legenda_mapa: dict[str, tuple[float, float, float, float]] = {}

    for c in czesci:
        m = c["mesh_zloz"].copy()
        if rozstrzelony:
            m.apply_translation(c["wektor_rozstrzelenia"])
        tris = m.triangles
        cols = np.tile(np.array(c["kolor"]), (len(tris), 1))
        tris_s, cols_s = _probkuj_trojkaty(tris, cols, limit=max(2000, 24000 // max(len(czesci), 1)))
        poly = Poly3DCollection(tris_s, facecolors=cols_s, edgecolor="none", antialiased=False)
        ax.add_collection3d(poly)
        wszystkie_bmin.append(m.bounds[0])
        wszystkie_bmax.append(m.bounds[1])
        legenda_mapa[f"{c['nazwa']} ({c['etykieta_koloru']})"] = c["kolor"]

    bmin = np.min(np.vstack(wszystkie_bmin), axis=0)
    bmax = np.max(np.vstack(wszystkie_bmax), axis=0)
    _ustaw_osie_3d(ax, bmin, bmax)
    ax.view_init(elev=24, azim=-50)
    ax.set_title(tytul, fontsize=11)

    handles = [Patch(facecolor=col[:3], label=lab) for lab, col in legenda_mapa.items()]
    ax.legend(handles=handles, loc="upper right", fontsize=8)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_png, dpi=140)
    plt.close(fig)


def rysuj_wykresy(proj_dir: Path, out_dir: Path, obciazenia_path: Path | None = None, fea_path: Path | None = None) -> bool:
    """Generuje wykres_sf.png oraz wykres_kinematyka.png z obciazenia.json i wynik_fea.json."""
    obc_p = obciazenia_path or (proj_dir / "obciazenia.json")
    if not obc_p.exists():
        print(f"[INFO] Brak pliku {obc_p} — pominieto wykresy SF i kinematyki.")
        return False

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from narzedzia.fizyka import analizuj_projekt

    dane = json.loads(obc_p.read_text(encoding="utf-8"))
    raport = analizuj_projekt(dane)

    fea_p = fea_path or (proj_dir / "wyjscie" / "raporty" / "wynik_fea.json")
    fea_dane = json.loads(fea_p.read_text(encoding="utf-8")) if fea_p.exists() else None

    etykiety = []
    wartosci_sf = []
    kolory = []
    for war in raport.get("warianty", []):
        if "SF" in war:
            etykiety.append(war["nazwa"])
            sf_val = min(float(war["SF"]), 15.0)
            wartosci_sf.append(sf_val)
            kolory.append("#d62728" if sf_val < 2.0 else "#2ca02c")

    if fea_dane:
        etykiety.extend(["FEA (SF_XY)", "FEA (SF_Z)"])
        sf_xy = min(float(fea_dane.get("SF_XY", 0.0)), 15.0)
        sf_z = min(float(fea_dane.get("SF_Z", 0.0)), 15.0)
        wartosci_sf.extend([sf_xy, sf_z])
        kolory.extend([
            "#d62728" if sf_xy < 2.0 else "#1f77b4",
            "#d62728" if sf_z < 2.0 else "#1f77b4",
        ])

    if etykiety:
        fig, ax = plt.subplots(figsize=(9.5, 5), dpi=140)
        x = np.arange(len(etykiety))
        bars = ax.bar(x, wartosci_sf, color=kolory, width=0.58)
        ax.axhline(2.0, color="red", linestyle="--", linewidth=1.5, label="Prog bezpieczenstwa SF = 2.0")
        for bar, val in zip(bars, wartosci_sf):
            ax.text(bar.get_x() + bar.get_width() / 2.0, val + 0.15, f"{val:.2f}", ha="center", va="bottom", fontsize=8)
        ax.set_xticks(x)
        ax.set_xticklabels(etykiety, rotation=20, ha="right", fontsize=8)
        ax.set_ylabel("Wspolczynnik bezpieczenstwa SF [-]")
        ax.set_title(f"Porownanie wspolczynnikow bezpieczenstwa: {proj_dir.name}")
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.legend(loc="upper left", fontsize=8)
        out_dir.mkdir(parents=True, exist_ok=True)
        fig.tight_layout()
        fig.savefig(out_dir / "wykres_sf.png", dpi=140)
        plt.close(fig)

    kin = dane.get("kinematyka") or dane.get("zadanie") or {}
    F_nom = float(kin.get("sila_N", 40.0) or 40.0)
    R_mm = float(kin.get("ramie_mm", kin.get("L_mm", 45.0)) or 45.0)
    katy = np.linspace(0.0, 360.0, 361)
    rad = np.radians(katy)
    m_pion = F_nom * R_mm * np.sin(rad)
    m_styczny = F_nom * R_mm * np.ones_like(rad)

    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=140)
    ax.plot(katy, m_styczny, color="#1f77b4", linewidth=2.0, label=f"Sila styczna do rekojesci (M_max = {F_nom * R_mm:.0f} Nmm)")
    ax.plot(katy, np.abs(m_pion), color="#ff7f0e", linewidth=1.8, linestyle="--", label="Skladowa od stalej sily pionowej |F*R*sin(theta)|")
    ax.set_xlim(0, 360)
    ax.set_xticks([0, 60, 120, 180, 240, 300, 360])
    ax.set_xlabel("Kat obrotu korbki [deg]")
    ax.set_ylabel("Moment obrotowy [Nmm]")
    ax.set_title(f"Kinematyka i moment na wale (0–360°): {proj_dir.name}")
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(loc="lower right", fontsize=8)
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_dir / "wykres_kinematyka.png", dpi=140)
    plt.close(fig)
    return True


def eksportuj_glb_i_html(czesci: list[dict[str, Any]], out_dir: Path, tytul: str) -> None:
    """Eksportuje zlozenie do podglad_3d.glb oraz standalone offline podglad_3d.html."""
    if not czesci:
        return
    out_dir.mkdir(parents=True, exist_ok=True)

    scene = trimesh.Scene()
    payload_parts = []
    for c in czesci:
        m = c["mesh_zloz"].copy()
        rgba_u8 = [int(round(ch * 255)) for ch in c["kolor"]]
        m.visual.face_colors = np.tile(rgba_u8, (len(m.faces), 1))
        scene.add_geometry(m, node_name=c["nazwa"], geom_name=c["nazwa"])

        tris = m.triangles
        if len(tris) > 12000:
            step = max(1, len(tris) // 12000)
            tris = tris[::step]
        v_flat = np.round(tris.reshape(-1), 3).tolist()
        payload_parts.append({
            "name": c["nazwa"],
            "material": c["material"],
            "module": c["modul"],
            "color": "#{:02x}{:02x}{:02x}".format(rgba_u8[0], rgba_u8[1], rgba_u8[2]),
            "explode": [round(float(x), 3) for x in c["wektor_rozstrzelenia"]],
            "verts": v_flat,
        })

    (out_dir / "podglad_3d.glb").write_bytes(scene.export(file_type="glb"))

    all_bmin = np.min(np.vstack([c["mesh_zloz"].bounds[0] for c in czesci]), axis=0)
    all_bmax = np.max(np.vstack([c["mesh_zloz"].bounds[1] for c in czesci]), axis=0)
    center = (0.5 * (all_bmin + all_bmax)).tolist()
    radius = float(np.linalg.norm(all_bmax - all_bmin)) * 0.6 or 50.0

    data_json = json.dumps({"title": tytul, "center": center, "radius": radius, "parts": payload_parts})
    html = f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<title>Podglad 3D: {tytul}</title>
<style>
  body {{ margin: 0; font-family: system-ui, sans-serif; background: #16191f; color: #e6edf3; display: flex; height: 100vh; overflow: hidden; }}
  #panel {{ width: 290px; background: #1f242d; padding: 14px; box-sizing: border-box; overflow-y: auto; border-right: 1px solid #30363d; }}
  #view {{ flex: 1; position: relative; }}
  canvas {{ width: 100%; height: 100%; display: block; cursor: grab; }}
  h2 {{ font-size: 15px; margin: 0 0 10px 0; }}
  .ctrl {{ margin-bottom: 12px; font-size: 13px; }}
  .part {{ display: flex; align-items: center; gap: 8px; margin: 5px 0; font-size: 13px; }}
  .swatch {{ width: 12px; height: 12px; border-radius: 3px; display: inline-block; flex-shrink: 0; }}
  button {{ background: #2d333b; color: #e6edf3; border: 1px solid #444c56; padding: 5px 10px; border-radius: 4px; cursor: pointer; }}
  button:hover {{ background: #373e47; }}
  #hint {{ position: absolute; bottom: 10px; left: 12px; font-size: 12px; color: #8b949e; pointer-events: none; }}
</style>
</head>
<body>
<div id="panel">
  <h2>{tytul}</h2>
  <div class="ctrl">
    <label>Rozstrzelenie: <span id="expVal">0</span>%</label><br>
    <input id="expSlider" type="range" min="0" max="100" value="0" style="width:100%">
  </div>
  <div class="ctrl">
    <button id="btnReset">Reset widoku</button>
  </div>
  <div class="ctrl"><strong>Czesci:</strong><div id="partsList"></div></div>
</div>
<div id="view">
  <canvas id="c"></canvas>
  <div id="hint">LPM: obrot | PPM/Shift+LPM: przesuw | Rolka: zoom</div>
</div>
<script>
const DATA = {data_json};
const canvas = document.getElementById('c');
const ctx = canvas.getContext('2d');
let yaw = -0.7, pitch = 0.45, zoom = 1.0, panX = 0, panY = 0, explode = 0.0;
const visible = DATA.parts.map(() => true);

const partsList = document.getElementById('partsList');
DATA.parts.forEach((p, idx) => {{
  const row = document.createElement('label');
  row.className = 'part';
  row.innerHTML = `<input type="checkbox" checked> <span class="swatch" style="background:${{p.color}}"></span><span>${{p.name}} <small>(${{p.material}})</small></span>`;
  row.querySelector('input').addEventListener('change', (e) => {{ visible[idx] = e.target.checked; render(); }});
  partsList.appendChild(row);
}});

document.getElementById('expSlider').addEventListener('input', (e) => {{
  explode = Number(e.target.value) / 100.0;
  document.getElementById('expVal').textContent = e.target.value;
  render();
}});
document.getElementById('btnReset').addEventListener('click', () => {{
  yaw = -0.7; pitch = 0.45; zoom = 1.0; panX = 0; panY = 0; render();
}});

let dragMode = null, lx = 0, ly = 0;
canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('mousedown', e => {{
  dragMode = (e.button === 2 || e.shiftKey) ? 'pan' : 'rot';
  lx = e.clientX; ly = e.clientY;
}});
window.addEventListener('mouseup', () => dragMode = null);
window.addEventListener('mousemove', e => {{
  if (!dragMode) return;
  const dx = e.clientX - lx, dy = e.clientY - ly;
  lx = e.clientX; ly = e.clientY;
  if (dragMode === 'rot') {{ yaw += dx * 0.008; pitch = Math.max(-1.5, Math.min(1.5, pitch + dy * 0.008)); }}
  else {{ panX += dx; panY += dy; }}
  render();
}});
canvas.addEventListener('wheel', e => {{
  e.preventDefault();
  zoom *= (e.deltaY > 0 ? 0.9 : 1.1);
  zoom = Math.max(0.15, Math.min(10.0, zoom));
  render();
}}, {{ passive: false }});

function hexToRgb(h) {{
  return [parseInt(h.slice(1,3),16), parseInt(h.slice(3,5),16), parseInt(h.slice(5,7),16)];
}}

function render() {{
  const rect = canvas.getBoundingClientRect();
  canvas.width = Math.max(1, Math.floor(rect.width));
  canvas.height = Math.max(1, Math.floor(rect.height));
  ctx.fillStyle = '#16191f';
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  const scale = (Math.min(canvas.width, canvas.height) * 0.36 / DATA.radius) * zoom;
  const cx = canvas.width * 0.5 + panX, cy = canvas.height * 0.5 + panY;
  const cyaw = Math.cos(yaw), syaw = Math.sin(yaw);
  const cpit = Math.cos(pitch), spit = Math.sin(pitch);
  const [ox, oy, oz] = DATA.center;

  const tris = [];
  DATA.parts.forEach((p, idx) => {{
    if (!visible[idx]) return;
    const [ex, ey, ez] = p.explode;
    const rgb = hexToRgb(p.color);
    const v = p.verts;
    for (let i = 0; i < v.length; i += 9) {{
      const pts = [];
      for (let k = 0; k < 3; k++) {{
        const x = v[i + k*3] + ex * explode - ox;
        const y = v[i + k*3 + 1] + ey * explode - oy;
        const z = v[i + k*3 + 2] + ez * explode - oz;
        const x1 = x * cyaw - y * syaw;
        const y1 = x * syaw + y * cyaw;
        const z2 = z * cpit - y1 * spit;
        const y2 = z * spit + y1 * cpit;
        pts.push([x1, y2, z2]);
      }}
      const ux = pts[1][0]-pts[0][0], uy = pts[1][1]-pts[0][1], uz = pts[1][2]-pts[0][2];
      const wx = pts[2][0]-pts[0][0], wy = pts[2][1]-pts[0][1], wz = pts[2][2]-pts[0][2];
      const nx = uy*wz - uz*wy, ny = uz*wx - ux*wz, nz = ux*wy - uy*wx;
      const nl = Math.hypot(nx, ny, nz) || 1;
      const shade = 0.45 + 0.55 * Math.abs(ny / nl * 0.7 + nz / nl * 0.7);
      const depth = (pts[0][1] + pts[1][1] + pts[2][1]) / 3.0;
      tris.push({{ pts, depth, col: `rgb(${{Math.min(255,Math.round(rgb[0]*shade))}},${{Math.min(255,Math.round(rgb[1]*shade))}},${{Math.min(255,Math.round(rgb[2]*shade))}})` }});
    }}
  }});

  tris.sort((a, b) => b.depth - a.depth);
  for (let i = 0; i < tris.length; i++) {{
    const t = tris[i], q = t.pts;
    ctx.beginPath();
    ctx.moveTo(cx + q[0][0] * scale, cy - q[0][2] * scale);
    ctx.lineTo(cx + q[1][0] * scale, cy - q[1][2] * scale);
    ctx.lineTo(cx + q[2][0] * scale, cy - q[2][2] * scale);
    ctx.closePath();
    ctx.fillStyle = t.col;
    ctx.fill();
  }}
}}
window.addEventListener('resize', render);
render();
</script>
</body>
</html>
"""
    (out_dir / "podglad_3d.html").write_text(html, encoding="utf-8")


def generuj_wizualizacje(
    cel: str | Path,
    co: str = "wszystko",
    kolor: str = "material",
    out_dir: str | Path | None = None,
    obciazenia: str | Path | None = None,
    fea: str | Path | None = None,
) -> dict[str, Any]:
    proj_dir = _rozwiaz_projekt(cel)
    if not proj_dir.exists():
        raise FileNotFoundError(f"Nie znaleziono katalogu projektu: {proj_dir}")

    podglad_dir = Path(out_dir) if out_dir else (proj_dir / "wyjscie" / "podglad")
    podglad_dir.mkdir(parents=True, exist_ok=True)

    _, czesci = _wczytaj_czesci_projektu(proj_dir, tryb_kolor=kolor)
    wygenerowane: list[str] = []
    pasma_czesci: dict[str, dict[str, float]] = {}

    if co in ("wszystko", "nawisy"):
        drukowane = [c for c in czesci if not c["kupna"]]
        for idx, c in enumerate(drukowane):
            png = podglad_dir / f"mapa_nawisow_{c['nazwa']}.png"
            pasma = rysuj_mape_nawisow(c["stl_path"], png)
            pasma_czesci[c["nazwa"]] = pasma
            wygenerowane.append(str(png))
            if idx == 0:
                png_main = podglad_dir / "mapa_nawisow.png"
                if not png_main.exists() or len(drukowane) == 1:
                    rysuj_mape_nawisow(c["stl_path"], png_main)
                    wygenerowane.append(str(png_main))

    if co in ("wszystko", "przekroj"):
        for os_n in ("X", "Y"):
            out_p = podglad_dir / f"przekroj_{os_n}.png"
            if rysuj_przekroj(czesci, os_n, out_p):
                wygenerowane.append(str(out_p))

    if co in ("wszystko", "zlozenie"):
        z_png = podglad_dir / "zlozenie.png"
        r_png = podglad_dir / "rozstrzelony.png"
        rysuj_zlozenie(czesci, z_png, rozstrzelony=False, tytul=f"Zlozenie: {proj_dir.name}")
        rysuj_zlozenie(czesci, r_png, rozstrzelony=True, tytul=f"Widok rozstrzelony: {proj_dir.name}")
        wygenerowane.extend([str(z_png), str(r_png)])

    if co in ("wszystko", "wykresy"):
        if rysuj_wykresy(
            proj_dir,
            podglad_dir,
            obciazenia_path=Path(obciazenia) if obciazenia else None,
            fea_path=Path(fea) if fea else None,
        ):
            for n in ("wykres_sf.png", "wykres_kinematyka.png"):
                if (podglad_dir / n).exists():
                    wygenerowane.append(str(podglad_dir / n))

    if co in ("wszystko", "html"):
        eksportuj_glb_i_html(czesci, podglad_dir, proj_dir.name)
        wygenerowane.extend([str(podglad_dir / "podglad_3d.glb"), str(podglad_dir / "podglad_3d.html")])

    return {
        "projekt": proj_dir.name,
        "katalog": str(podglad_dir),
        "nawisy": pasma_czesci,
        "pliki": wygenerowane,
    }


def main() -> None:
    if len(sys.argv) >= 2 and sys.argv[1] == "nawisy":
        ap = argparse.ArgumentParser(prog="wizualizuj.py nawisy")
        ap.add_argument("stl", help="Sciezka do pliku STL")
        ap.add_argument("-o", "--out", help="Opcjonalna sciezka wyjsciowa PNG")
        a = ap.parse_args(sys.argv[2:])
        pasma = rysuj_mape_nawisow(Path(a.stl), Path(a.out) if a.out else None)
        print(json.dumps(pasma, ensure_ascii=False))
        return

    ap = argparse.ArgumentParser(description="Generator wizualizacji 3D i wykresow druk3d v2")
    ap.add_argument("projekt", help="Nazwa projektu w projekty/ lub sciezka do katalogu/manifest.json")
    ap.add_argument("--co", default="wszystko", choices=["wszystko", "nawisy", "przekroj", "zlozenie", "wykresy", "html"])
    ap.add_argument("--kolor", default="material", choices=["material", "modul"])
    ap.add_argument("--out", help="Katalog wyjsciowy (domyslnie wyjscie/podglad)")
    ap.add_argument("--obciazenia", help="Opcjonalna sciezka do obciazenia.json")
    ap.add_argument("--fea", help="Opcjonalna sciezka do wynik_fea.json")
    a = ap.parse_args()

    res = generuj_wizualizacje(
        a.projekt,
        co=a.co,
        kolor=a.kolor,
        out_dir=a.out,
        obciazenia=a.obciazenia,
        fea=a.fea,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
