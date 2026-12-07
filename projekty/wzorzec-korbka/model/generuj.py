"""Wzorzec-korbka v0.1 — parametryczny generator build123d (BREP/OCCT).

Uzycie:
  python projekty/wzorzec-korbka/model/generuj.py --tryb lekki
  python projekty/wzorzec-korbka/model/generuj.py --tryb produkcyjny

Generuje czesci w orientacji druku (z_min == 0.0):
  - korbka (PETG, orientacja pozioma, otwory z kropla 45 st., faza 45 st. pod raczka)
  - lacznik_walu (PETG, orientacja pionowa, fazy 45 st.)
  - podpora_lozyskowa (PETG, orientacja plaska, gniazdo lozyska z kropla 45 st.)
  - kolek_stalowy (STAL_KOLKI, kupna=true, wzorzec ISO 8734 O4x60 mm)
  - probki/test_szesciokat_i_kolek.stl (probka pasowan)

Zapisuje wyjscie/manifest.json zgodnie z kontraktem druk3d v2.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import trimesh
from build123d import (
    Align,
    Axis,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    CenterArc,
    Circle,
    Compound,
    Cylinder,
    Line,
    Location,
    Locations,
    Mode,
    Plane,
    Polyline,
    chamfer,
    export_step,
    export_stl,
    extrude,
    import_step,
    loft,
    make_face,
)

# ---------------- PARAMETRY (zgodne ze spec.json i interfejsy.json) ----------------
STOL_MM = [350.0, 320.0, 325.0]
AX_Z = 46.0           # wysokosc osi walu nad stolem [mm]
HEX = 8.0             # szesciokat nominalny (rozstaw plaskich scian)
CLR_HEX = 0.2         # luz gniazda szesciokatnego
HEX_LEN = 10.0        # dlugosc trzpienia szesciokatnego

J = 10.0              # srednica czopa lozyskowego
CLR_J = 0.3           # luz otworu lozyskowego
PIN = 4.0             # srednica kolka stalowego ISO 8734
PIN_LEN = 60.0        # dlugosc kolka stalowego
PRESS = 0.0           # naddatek na wcisk kolka
CLR_PIN = 0.3         # luz obrotowy kolka

# Korbka (orientacja pozioma na z=0)
HUB_LEN = 15.0        # grubosc piasty korbki wzdluz X
ARM_LEN = 45.0        # promien korbki (os walu -> os raczki)
HANDLE_LEN = 45.0     # dlugosc raczki (15 + 45 = 60 mm = PIN_LEN)
HANDLE_DIA = 10.0     # srednica zewnetrzna raczki
ROOT_FILLET = 3.0     # promien przejscia u nasady raczki
HUB_Z = 7.0           # wysokosc osi piasty korbki nad stolem druku
HANDLE_Z = 5.0        # wysokosc osi raczki nad stolem druku
# Korekta Y tak, by promien geometryczny R = sqrt(Y^2 + dZ^2) == ARM_LEN (45.0 mm)
HANDLE_Y = math.sqrt(ARM_LEN ** 2 - (HUB_Z - HANDLE_Z) ** 2)  # 44.9555 mm

# Lacznik walu (orientacja pionowa z=0, os walu wzdluz Z druku)
COUP_HUB_D = 16.0
COUP_HUB_H = 14.0
COUP_CHAMF1_H = 3.0   # D16 -> D10 pod katem 45 st.
COUP_J_LEN = 19.85    # czop O10.0 mm (utrzymuje z_hex = 38.50 mm)
COUP_FLARE_H = 1.65   # D10 -> D13 pod katem >45 st. (47.7 st.)
COUP_FLARE_D = 13.0
COUP_TOTAL_LEN = COUP_HUB_H + COUP_CHAMF1_H + COUP_J_LEN + COUP_FLARE_H + HEX_LEN  # 48.5 mm

# Podpora lozyskowa
PED_BASE_X = 22.0     # X w zlozeniu: 16.0 .. 38.0 (0.5 mm luzu przed piasta korbki X=38.5)
PED_BASE_Y = 64.0
PED_BASE_H = 6.0
PED_TOWER_X = 16.0    # X w zlozeniu: 19.0 .. 35.0
PED_TOWER_Y = 26.0
PED_TOWER_TOP_Z = 57.5
PED_ASM_X = 27.0      # srodek podpory na osi X zlozenia

M3_HOLE = 3.2         # otwor pod srube retencyjna M3

MATERIAL_COLORS = {
    "PETG": (36, 130, 148, 255),
    "STAL_KOLKI": (180, 186, 196, 255),
    "PLA": (210, 110, 60, 255),
}


def plane_yz_at(x: float) -> Plane:
    """Plaszczyzna YZ z osia lokalna X -> +Y, Y -> +Z, normalna -> +X."""
    return Plane(origin=(x, 0.0, 0.0), x_dir=(0.0, 1.0, 0.0), z_dir=(1.0, 0.0, 0.0))


def _teardrop_lines(yc: float, zc: float, r: float):
    """Tworzy zamkniety obrys otworu poziomego z daszkiem kroplowym >45 st. w plaszczyznie (Y, Z)."""
    # Kat konca luku 43 st. od poziomu -> styczna pod katem 47 st. od poziomu (>45 st.)
    a_deg = 43.0
    a_rad = math.radians(a_deg)
    dy = r * math.cos(a_rad)
    dz = r * math.sin(a_rad)
    apex_z = zc + (r ** 2) / dz
    with BuildLine() as bl:
        CenterArc((yc, zc), r, 180.0 - a_deg, 180.0 + 2.0 * a_deg)
        Line((yc + dy, zc + dz), (yc, apex_z))
        Line((yc, apex_z), (yc - dy, zc + dz))
    return make_face(bl.edges())


def _hex_teardrop_face(yc: float, zc: float, af: float):
    """Szesciokat o rozstawie plaskich scian `af` (gora/dol plaskie) z daszkiem kroplowym >45 st."""
    hf = af / 2.0
    dx = hf / math.sqrt(3.0)
    rv = 2.0 * dx
    apex_z = zc + hf + dx * math.tan(math.radians(47.0))
    pts = [
        (yc - dx, zc - hf),
        (yc + dx, zc - hf),
        (yc + rv, zc),
        (yc + dx, zc + hf),
        (yc, apex_z),
        (yc - dx, zc + hf),
        (yc - rv, zc),
    ]
    with BuildLine() as bl:
        Polyline(*pts, close=True)
    return make_face(bl.edges())


def _handle_section_face(yc: float, zc: float, r: float):
    """Przekroj poziomej raczki z fazowanym >=45 st. plaskim spodem na z=0."""
    if r <= zc + 1e-6:
        d = r * math.sqrt(2.0) / 2.0
        flat_half = d - (zc - d)
        with BuildLine() as bl:
            CenterArc((yc, zc), r, -45.0, 270.0)
            Line((yc - d, zc - d), (yc - flat_half, 0.0))
            Line((yc - flat_half, 0.0), (yc + flat_half, 0.0))
            Line((yc + flat_half, 0.0), (yc + d, zc - d))
        return make_face(bl.edges())
    # Dla r > zc (kolnierz przejsciowy u nasady): okrag uciety na z = 0 (kat >= 51 st. > 45 st.)
    flat_half = math.sqrt(r ** 2 - zc ** 2)
    ang = math.degrees(math.atan2(-zc, flat_half))  # ujemny kat dla z=0, +y
    arc_span = 180.0 - 2.0 * ang
    with BuildLine() as bl:
        CenterArc((yc, zc), r, ang, arc_span)
        Line((yc - flat_half, 0.0), (yc + flat_half, 0.0))
    return make_face(bl.edges())


def _hex_pts_2d(af: float) -> list[tuple[float, float]]:
    hf = af / 2.0
    dx = hf / math.sqrt(3.0)
    rv = 2.0 * dx
    return [
        (-dx, -hf),
        (dx, -hf),
        (rv, 0.0),
        (dx, hf),
        (-dx, hf),
        (-rv, 0.0),
    ]


def build_korbka():
    """Korbka w orientacji poziomej (z_min = 0.0): piasta 15 mm, ramie 45 mm, raczka O10x45 mm."""
    r0 = HANDLE_DIA / 2.0
    r_boss = r0 + ROOT_FILLET
    with BuildPart() as bp:
        # 1. Piasta + ramie na X = 0 .. HUB_LEN (15 mm), plynnie laczace sie z bossem r_boss u nasady raczki
        with BuildSketch(plane_yz_at(0.0)):
            pts_arm = [
                (-8.0, 0.0),
                (HANDLE_Y, 0.0),
                (HANDLE_Y, HANDLE_Z + r_boss),
                (12.0, 16.0),
                (-6.5, 16.0),
                (-8.0, 14.5),
            ]
            with BuildLine():
                Polyline(*pts_arm, close=True)
            make_face()
        extrude(amount=HUB_LEN)

        # 2a. Zaokraglona koncowka ramienia o promieniu r_boss (X = 0 .. 15 mm, bez uskoku pod kolnierz)
        with BuildSketch(plane_yz_at(0.0)):
            _handle_section_face(HANDLE_Y, HANDLE_Z, r_boss)
        extrude(amount=HUB_LEN)

        # 2b. Raczka O10 z fazowanym 45 st. spodem (X = 18 .. 60 mm)
        with BuildSketch(plane_yz_at(HUB_LEN + ROOT_FILLET)):
            _handle_section_face(HANDLE_Y, HANDLE_Z, r0)
        extrude(amount=HANDLE_LEN - ROOT_FILLET)

        # 3. Wklesle przejscie R = 3.0 mm u nasady raczki (X = 15 .. 18 mm, 9 przekrojow dla gladkosci)
        for i in range(9):
            dx = ROOT_FILLET * i / 8.0
            rx = r0 + ROOT_FILLET - math.sqrt(max(ROOT_FILLET ** 2 - (ROOT_FILLET - dx) ** 2, 0.0))
            with BuildSketch(plane_yz_at(HUB_LEN + dx)):
                _handle_section_face(HANDLE_Y, HANDLE_Z, rx)
        loft(ruled=True)

        # 4. Wyciecie: gniazdo szesciokatne 8.2 mm z daszkiem kroplowym >45 st. (X = 0 .. 11.0)
        with BuildSketch(plane_yz_at(-0.05)):
            _hex_teardrop_face(0.0, HUB_Z, HEX + CLR_HEX)
        extrude(amount=11.05, mode=Mode.SUBTRACT)

        # 5. Wyciecie: przelotowy otwor osiowy O4.0 mm z daszkiem kroplowym >45 st. pod kolek 4x60
        with BuildSketch(plane_yz_at(-0.05)):
            _teardrop_lines(HANDLE_Y, HANDLE_Z, (PIN + PRESS) / 2.0)
        extrude(amount=HUB_LEN + HANDLE_LEN + 0.1, mode=Mode.SUBTRACT)

        # 6. Wyciecie: poprzeczny otwor retencyjny M3 (wzdluz Y w piascie X = 5.0, Z = HUB_Z)
        with BuildSketch(Plane(origin=(0.0, -10.0, 0.0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, 1.0, 0.0))):
            _teardrop_lines(5.0, HUB_Z, M3_HOLE / 2.0)
        extrude(amount=20.0, mode=Mode.SUBTRACT)

    return bp.part


def build_lacznik_walu():
    """Lacznik walu w orientacji pionowej (os walu wzdluz Z druku, z_min = 0.0)."""
    with BuildPart() as bp:
        # 1. Piasta od strony silnika (z = 0 .. 14, O16)
        Cylinder(
            radius=COUP_HUB_D / 2.0,
            height=COUP_HUB_H,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        # 2. Przejscie 45 st. D16 -> D10 (z = 14 .. 17)
        with BuildSketch(Plane.XY.offset(COUP_HUB_H)):
            Circle(COUP_HUB_D / 2.0)
        with BuildSketch(Plane.XY.offset(COUP_HUB_H + COUP_CHAMF1_H)):
            Circle(J / 2.0)
        loft()

        # 3. Czop lozyskowy O10.0 mm (z = 17 .. 37)
        with BuildSketch(Plane.XY.offset(COUP_HUB_H + COUP_CHAMF1_H)):
            Circle(J / 2.0)
        extrude(amount=COUP_J_LEN)

        # 4. Kolnierz oporowy 45 st. D10 -> D13 (z = 37 .. 38.5)
        z_flare = COUP_HUB_H + COUP_CHAMF1_H + COUP_J_LEN
        with BuildSketch(Plane.XY.offset(z_flare)):
            Circle(J / 2.0)
        with BuildSketch(Plane.XY.offset(z_flare + COUP_FLARE_H)):
            Circle(COUP_FLARE_D / 2.0)
        loft()

        # 5. Trzpien szesciokatny 8.0 mm (z = 38.5 .. 48.5)
        z_hex = z_flare + COUP_FLARE_H
        with BuildSketch(Plane.XY.offset(z_hex)):
            with BuildLine():
                Polyline(*_hex_pts_2d(HEX), close=True)
            make_face()
        extrude(amount=HEX_LEN)

        # Wyciecie: gniazdo szesciokatne 8.2 mm od strony silnika (z = 0 .. 11.0) + stozkowe zakonczenie >45 st. (z = 11.0 .. 15.8)
        with BuildSketch(Plane.XY.offset(-0.05)):
            with BuildLine():
                Polyline(*_hex_pts_2d(HEX + CLR_HEX), close=True)
            make_face()
        extrude(amount=11.05, mode=Mode.SUBTRACT)

        with BuildSketch(Plane.XY.offset(10.95)):
            with BuildLine():
                Polyline(*_hex_pts_2d(HEX + CLR_HEX), close=True)
            make_face()
        with BuildSketch(Plane.XY.offset(15.8)):
            with BuildLine():
                Polyline(*_hex_pts_2d(0.4), close=True)
            make_face()
        loft(mode=Mode.SUBTRACT)

        # Wyciecie: poprzeczny otwor retencyjny M3 (z = 43.5, wzdluz Y z kropla 45 st.)
        with BuildSketch(Plane(origin=(0.0, -6.0, 0.0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, 1.0, 0.0))):
            _teardrop_lines(0.0, z_hex + 5.0, M3_HOLE / 2.0)
        extrude(amount=12.0, mode=Mode.SUBTRACT)

    return bp.part


def build_podpora_lozyskowa():
    """Podpora lozyskowa (os X w zlozeniu, z_min = 0.0, lozysko O10.3 na Z=46.0 mm)."""
    with BuildPart() as bp:
        Box(
            PED_BASE_X,
            PED_BASE_Y,
            PED_BASE_H,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
        chamfer(bp.edges().filter_by(Axis.Z), length=3.0)

        Box(
            PED_TOWER_X,
            PED_TOWER_Y,
            PED_TOWER_TOP_Z,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )

        for sy in (-1.0, 1.0):
            with BuildSketch(Plane.YZ):
                pts_rib = [
                    (sy * (PED_TOWER_Y / 2.0 - 0.1), PED_BASE_H - 0.1),
                    (sy * (PED_TOWER_Y / 2.0 + 6.0), PED_BASE_H - 0.1),
                    (sy * (PED_TOWER_Y / 2.0 - 0.1), PED_BASE_H + 6.0),
                ]
                with BuildLine():
                    Polyline(*pts_rib, close=True)
                make_face()
            extrude(amount=PED_TOWER_X / 2.0, both=True)

        chamfer(bp.edges().filter_by(Axis.X).sort_by(Axis.Z)[-2:], length=3.0)

        with BuildSketch(plane_yz_at(-PED_TOWER_X / 2.0 - 0.1)):
            _teardrop_lines(0.0, AX_Z, (J + CLR_J) / 2.0)
        extrude(amount=PED_TOWER_X + 0.2, mode=Mode.SUBTRACT)

        with BuildSketch(Plane.XY.offset(-0.1)):
            with Locations((6.5, 24.0), (-6.5, 24.0), (6.5, -24.0), (-6.5, -24.0)):
                Circle(2.25)
        extrude(amount=PED_BASE_H + 0.2, mode=Mode.SUBTRACT)

    return bp.part


def build_kolek_stalowy():
    """Kupny kolek walcowy ISO 8734 O4.0 x 60.0 mm (X = 0..60, z_min = 0 do wizualizacji)."""
    with BuildPart() as bp:
        with BuildSketch(plane_yz_at(0.0)):
            Circle(PIN / 2.0)
        extrude(amount=PIN_LEN)
        chamfer(bp.edges(), length=0.35)
    return bp.part.moved(Location((0.0, 0.0, PIN / 2.0)))


def build_test_coupon():
    """Probka pasowan test_szesciokat_i_kolek: gniazda 8.1/8.2/8.3 + otwory O4 (pionowe i poziome)."""
    with BuildPart() as bp:
        Box(88.0, 34.0, 12.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

        for i, clr in enumerate((0.1, 0.2, 0.3)):
            cx = -30.0 + i * 15.0
            with BuildSketch(Plane.XY.offset(-0.1)):
                pts = [(cx + px, 6.0 + py) for px, py in _hex_pts_2d(HEX + clr)]
                with BuildLine():
                    Polyline(*pts, close=True)
                make_face()
            extrude(amount=12.2, mode=Mode.SUBTRACT)

        for i, clr in enumerate((-0.1, 0.0, 0.2, 0.3)):
            cx = 12.0 + i * 10.0
            with BuildSketch(Plane.XY.offset(-0.1)):
                with Locations((cx, 6.0)):
                    Circle((PIN + clr) / 2.0)
            extrude(amount=12.2, mode=Mode.SUBTRACT)

        for i, clr in enumerate((0.0, 0.2)):
            cx = -20.0 + i * 24.0
            with BuildSketch(Plane(origin=(0.0, -17.1, 0.0), x_dir=(1.0, 0.0, 0.0), z_dir=(0.0, 1.0, 0.0))):
                _teardrop_lines(cx, 5.5, (PIN + clr) / 2.0)
            extrude(amount=16.0, mode=Mode.SUBTRACT)

    return bp.part


def stl_to_glb(stl_path: Path, glb_path: Path, rgba: tuple[int, int, int, int]) -> None:
    mesh = trimesh.load_mesh(str(stl_path), force="mesh")
    mesh.visual = trimesh.visual.ColorVisuals(mesh=mesh, face_colors=rgba)
    glb_path.parent.mkdir(parents=True, exist_ok=True)
    mesh.export(str(glb_path))


def assemble_scene(czesci_spec: list[dict], out_dir: Path, tryb: str) -> tuple[Path, Path | None]:
    scene = trimesh.Scene()
    step_shapes = []
    for item in czesci_spec:
        if item.get("probka"):
            continue
        stl_p = out_dir.parent / item["stl"]
        mesh = trimesh.load_mesh(str(stl_p), force="mesh")
        rgba = MATERIAL_COLORS.get(item["material"], (180, 180, 180, 255))
        mesh.visual = trimesh.visual.ColorVisuals(mesh=mesh, face_colors=rgba)

        rx, ry, rz = (math.radians(a) for a in item["rotacja_zlozenia_deg"])
        mat = trimesh.transformations.euler_matrix(rx, ry, rz, axes="sxyz")
        mat[:3, 3] = item["pozycja_zlozenia"]
        mesh_asm = mesh.copy()
        mesh_asm.apply_transform(mat)
        scene.add_geometry(mesh_asm, node_name=item["nazwa"], geom_name=item["nazwa"])

        if tryb == "produkcyjny" and item["step"]:
            step_p = out_dir.parent / item["step"]
            sh = import_step(str(step_p))
            sh = sh.locate(
                Location(tuple(item["pozycja_zlozenia"]), tuple(item["rotacja_zlozenia_deg"]))
            )
            step_shapes.append(sh)

    glb_asm = out_dir / "zlozenie" / "wzorzec-korbka.glb"
    glb_asm.parent.mkdir(parents=True, exist_ok=True)
    scene.export(str(glb_asm))

    step_asm = None
    if tryb == "produkcyjny" and step_shapes:
        step_asm = out_dir / "step" / "zlozenie.step"
        export_step(Compound(children=step_shapes), str(step_asm))
    return glb_asm, step_asm


def generate(tryb: str, out_dir: Path) -> dict:
    tol = 0.10 if tryb == "lekki" else 0.01
    ang = 0.25 if tryb == "lekki" else 0.08

    for sub in ("stl", "step", "glb", "zlozenie", "probki", "podglad", "raporty"):
        (out_dir / sub).mkdir(parents=True, exist_ok=True)

    builders = {
        "podpora_lozyskowa": (build_podpora_lozyskowa, "podpora_lozyskowa", "PETG", "plasko", False),
        "lacznik_walu": (build_lacznik_walu, "lacznik_walu", "PETG", "pionowo", False),
        "korbka": (build_korbka, "korbka", "PETG", "poziomo", False),
        "kolek_stalowy": (build_kolek_stalowy, "kolek_stalowy", "STAL_KOLKI", "poziomo", True),
    }

    placement = {
        "podpora_lozyskowa": ([PED_ASM_X, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, -30.0]),
        "lacznik_walu": ([0.0, 0.0, AX_Z], [0.0, 90.0, 0.0], [-25.0, 0.0, 0.0]),
        "korbka": ([38.5, 0.0, AX_Z - HUB_Z], [0.0, 0.0, 0.0], [30.0, 0.0, 0.0]),
        "kolek_stalowy": ([38.5, HANDLE_Y, AX_Z - (HUB_Z - HANDLE_Z) - PIN / 2.0], [0.0, 0.0, 0.0], [75.0, 0.0, 0.0]),
    }

    czesci_manifest = []
    for name, (fn, modul, material, orient, kupna) in builders.items():
        solid = fn()
        stl_rel = f"wyjscie/stl/{name}.stl"
        glb_rel = f"wyjscie/glb/{name}.glb"
        step_rel = f"wyjscie/step/{name}.step" if tryb == "produkcyjny" else None

        stl_path = out_dir.parent / stl_rel
        glb_path = out_dir.parent / glb_rel
        export_stl(solid, str(stl_path), tolerance=tol, angular_tolerance=ang)
        stl_to_glb(stl_path, glb_path, MATERIAL_COLORS[material])

        if tryb == "produkcyjny":
            export_step(solid, str(out_dir.parent / step_rel))

        pos, rot, exp_vec = placement[name]
        czesci_manifest.append({
            "nazwa": name,
            "modul": modul,
            "material": material,
            "orientacja_druku": orient,
            "ilosc": 1,
            "probka": False,
            "kupna": kupna,
            "stl": stl_rel,
            "step": step_rel,
            "glb": glb_rel,
            "pozycja_zlozenia": pos,
            "rotacja_zlozenia_deg": rot,
            "wektor_rozstrzelenia": exp_vec,
        })

    coupon = build_test_coupon()
    coupon_probka = out_dir / "probki" / "test_szesciokat_i_kolek.stl"
    export_stl(coupon, str(coupon_probka), tolerance=tol, angular_tolerance=ang)
    coupon_stl = out_dir / "stl" / "test_szesciokat_i_kolek.stl"
    coupon_stl.write_bytes(coupon_probka.read_bytes())

    coupon_glb_rel = "wyjscie/glb/test_szesciokat_i_kolek.glb"
    stl_to_glb(coupon_probka, out_dir.parent / coupon_glb_rel, MATERIAL_COLORS["PETG"])
    coupon_step_rel = "wyjscie/step/test_szesciokat_i_kolek.step" if tryb == "produkcyjny" else None
    if tryb == "produkcyjny":
        export_step(coupon, str(out_dir.parent / coupon_step_rel))

    czesci_manifest.append({
        "nazwa": "test_szesciokat_i_kolek",
        "modul": "korbka",
        "material": "PETG",
        "orientacja_druku": "plasko",
        "ilosc": 1,
        "probka": True,
        "kupna": False,
        "stl": "wyjscie/probki/test_szesciokat_i_kolek.stl",
        "step": coupon_step_rel,
        "glb": coupon_glb_rel,
        "pozycja_zlozenia": [30.0, -50.0, 0.0],
        "rotacja_zlozenia_deg": [0.0, 0.0, 0.0],
        "wektor_rozstrzelenia": [0.0, -35.0, 0.0],
    })

    glb_asm, step_asm = assemble_scene(czesci_manifest, out_dir, tryb)
    manifest = {
        "wersja": "1.0",
        "projekt": "wzorzec-korbka",
        "backend": "build123d",
        "tryb": tryb,
        "jednostki": "mm",
        "stol_mm": STOL_MM,
        "czesci": czesci_manifest,
        "zlozenie_glb": "wyjscie/zlozenie/wzorzec-korbka.glb",
        "zlozenie_step": "wyjscie/step/zlozenie.step" if step_asm else None,
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser(description="Generator modelu wzorzec-korbka (build123d)")
    ap.add_argument("--tryb", choices=["lekki", "produkcyjny"], default="produkcyjny")
    ap.add_argument("--out", default=None, help="Katalog wyjsciowy (domyslnie projekty/wzorzec-korbka/wyjscie)")
    args = ap.parse_args()
    proj_dir = Path(__file__).resolve().parent.parent
    out_dir = Path(args.out).resolve() if args.out else proj_dir / "wyjscie"
    manifest = generate(args.tryb, out_dir)
    print(f"OK [{args.tryb}]: wygenerowano {len(manifest['czesci'])} czesci -> {out_dir / 'manifest.json'}")


if __name__ == "__main__":
    main()
