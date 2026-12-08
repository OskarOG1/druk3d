"""Silnik v1.2 (V8 90): sprzeglo klowe, dzwon, podest silnika (os walu 70 mm nad stolem jak skrzynia).
Baza: silnik-v11 (obudowy). Wspolrzedne: jak silnik (os walu x, os walu na z=AX_Z=46, z=0 to dolna plaszczyzna plyty podstawy; stol: z=-24).
Interfejs skrzyni (silnik-skrzynia, prywatne dane z repo): os 70 mm nad stolem, gladki pret O8 konczy sie 13 mm przed przednia sciana,
skrzynia obrocona o 180 st. wokol pionu (wejscie ku silnikowi). Stan sprzegla: ENG=1 zalaczone, 0 wylaczone (suwak o 12 mm).
Uzycie: python3 projekty/silnik-v12/model/generuj.py [forma.mjs]
"""
import importlib.util
import math
import re
import sys
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v11", _MY.parents[1] / "silnik-v11" / "model" / "generuj.py")
m11 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m11)
m4, m3, m2, g1, f, pts = m11.m4, m11.m3, m11.m2, m11.g1, m11.f, m11.pts
MAPX, AX_Z, STEEL, PSI = m4.MAPX, m4.AX_Z, m4.STEEL, m4.PSI

TABLE_Z = -24.0                      # stol (podest 21,6 + dno miski 2,4)
RISER_H = 21.6
X_FW = m4.X_ZAM - m3.GH - m3.FLY_T   # zewnetrzna plaszczyzna kola zamachowego: -135,25
DOG_H, DOG_GAP, DISC_R, DOG_RI, DOG_RO, DOG_W = 7.0, 0.4, 30.0, 14.0, 29.0, 27.0
DISC_T, SLIDE = 8.0, 12.0
FORK_ANG = math.degrees(math.asin(6.0 / 90.0))   # wychylenie widelek +-6 mm na wysokosci piasty (suw 12 mm)
HEXR = lambda af: af / (2 * math.cos(math.pi / 6))
XA = X_FW - DISC_T - DOG_H           # poczatek tarczy A (koncowka zebow): -150,25
XB = XA - DISC_T                     # poczatek tarczy B (jej tyl): -158,25
STUB_L, HUB_L = 40.0, 14.0
X_STUB0 = XB - HUB_L - STUB_L        # koniec trzpienia szesciokatnego (zalaczone): -208,25
TUL_L, TUL_PRESS, TUL_HEX = 43.0, 13.0, 29.0
X_TUL1 = XB - HUB_L - 24.0           # otwor tulei (strona silnika): -196.25
X_TUL0 = X_TUL1 - TUL_L              # tyl tulei (strona sciany skrzyni): -239.25 (bazowe v1.2; mocowanie.patch -> -243.25)
X_GB0 = X_TUL0 - 8.0                 # x_skrzyni = X_GB0 - x_model  (bazowe -247.25; mocowanie.patch -> -251.55)
BELL_X = (-146.0, -205.0)
BELL_RI, BELL_RO = 36.0, 39.0
PLATE_Z = (TABLE_Z, TABLE_Z + 8.0)
X_GB_END = X_GB0 - (-14.0)           # skrajny x podstawy skrzyni od strony silnika: -233.25 (bazowe; mocowanie.patch -> -237.55)
X_PIV, Z_PIV = XB - 13.0, AX_Z + 90.0  # os obrotu widelek (nad piasta), x srodka rowka -163,25


def sector(a0, w, ri, ro, n=12):
    a = [math.radians(a0 + w * k / n) for k in range(n + 1)]
    return [(round(ri * math.cos(t), 4), round(ri * math.sin(t), 4)) for t in a] + \
           [(round(ro * math.cos(t), 4), round(ro * math.sin(t), 4)) for t in reversed(a)]


def dogs(phase, z0, h):
    return "".join(f'\n  | add(extrude2d({pts(sector(phase + 60 * k, DOG_W, DOG_RI, DOG_RO))}, {f(z0)}, {f(z0 + h)}))' for k in range(6))


def slider_star(phase=30.0, r_hub=13.5, r_out=DOG_RO, w=DOG_W, n=12):
    """Jednolity obrys 2D piasty z 6 zabkami (okna miedzy zabkami na wylot -> 0 nawisow pod tarcza)."""
    poly = []
    for k in range(6):
        a0 = phase + 60.0 * k
        a1 = a0 + w
        a2 = a0 + 60.0
        for i in range(n + 1):
            t = math.radians(a0 + (a1 - a0) * i / n)
            poly.append((round(r_out * math.cos(t), 4), round(r_out * math.sin(t), 4)))
        for i in range(n + 1):
            t = math.radians(a1 + (a2 - a1) * i / n)
            poly.append((round(r_hub * math.cos(t), 4), round(r_hub * math.sin(t), 4)))
    return poly


def part_disc_a():
    pin_xy = [(25 * math.cos(math.radians(45 + 90 * k)), 25 * math.sin(math.radians(45 + 90 * k))) for k in range(4)]
    hole = ", ".join(f'({f(x)}, {f(y)}, {f(DOG_H + (DISC_T + 0.5) / 2)})' for x, y in pin_xy)
    caps = "".join(
        f'\n  | cut(cone(0.05, {f(g1.hole_press)}, {f(g1.hole_press + 0.05)}, segs=32) | align_z0({f(DOG_H - g1.hole_press)}) | move({f(x)}, {f(y)}, 0))'
        for x, y in pin_xy
    )
    return "\n".join([
        f'tarcza_silnika = extrude2d({pts(g1.circle(0.0, 0.0, DISC_R, 96))}, {f(DOG_H)}, {f(DOG_H + DISC_T)})' + dogs(0.0, DOG_GAP, DOG_H - DOG_GAP + 0.01),
        f'  | cut(cyl({f(g1.hole_press)}, {f(DISC_T + 0.5)}, segs=32, at=[{hole}]))' + caps,
        f'  | cut(cyl(13, 2, segs=64, z0={f(DOG_H + DISC_T - 1.0)}))',
        f'  | cut(cone(5.5, 13.0, 7.52, segs=64) | align_z0({f(DOG_H - 0.5)}))',
        f'  | {g1.PLA2}'])


def part_slider():
    return "\n".join([
        f'suwak_sprzegla = extrude2d({pts(slider_star())}, 0, {f(DISC_T + DOG_H - DOG_GAP)})',
        f'  | add(cyl(9, 3.04, segs=64, z0=-3.0))',
        f'  | add(cyl(6, 8.04, segs=64, z0=-11.02))',
        f'  | add(cone(9.0, 6.0, 3.04) | align_z0(-14.02))',
        f'  | add(cyl({f(HEXR(8.0))}, {f(STUB_L + 0.04)}, segs=6, z0={f(-HUB_L - STUB_L)}))',
        f'  | {g1.PLA3}'])


def part_sleeve():
    return "\n".join([
        f'tuleja_wejsciowa = cyl(10, {f(TUL_L)}, segs=64, z0=0)',
        f'  | cut(cyl({f(g1.hole_press if False else 4.0)}, {f(TUL_PRESS + 0.01)}, segs=48, z0=-0.01))',
        f'  | cut(cyl({f(HEXR(8.2))}, {f(TUL_HEX + 0.01)}, segs=6, z0={f(TUL_L - TUL_HEX)}))',
        f'  | {g1.PLA1}'])


def part_fork():
    """plytka w plaszczyznie YZ (Etap 3: grubosc 6,0 mm w x, PETG), os obrotu otwor O4,3 przelotowy na z=Z_PIV; uklad lokalny: x=0 plaszczyzna widelek"""
    ztop, zbot = Z_PIV + 9.0, AX_Z - 9.0
    outline = [(-9.3, zbot), (9.3, zbot), (9.3, ztop), (-9.3, ztop)]
    slot = [(-6.3, zbot - 1), (6.3, zbot - 1), (6.3, AX_Z + 6.3), (-6.3, AX_Z + 6.3)]
    return "\n".join([
        f'widelki_sprzegla = extrude2d({pts(outline)}, -3.0, 3.0)',
        f'  | cut(extrude2d({pts(slot)}, -3.5, 3.5))',
        f'  {MAPX}',
        f'  | cut(cyl(2.15, 22, segs=32, axis=y, at=(0, 0, {f(Z_PIV)})))',
        f'  | {g1.PLA3}'])


def part_bell():
    x0, x1 = BELL_X[1], BELL_X[0]
    L = x1 - x0
    xc = (x0 + x1) / 2
    zr = PLATE_Z[1]
    return "\n".join([
        f'dzwon = cyl({f(BELL_RO)}, {f(L)}, segs=96, axis=x, at=({f(xc)}, 0, {f(AX_Z)}))',
        f'  | add(box({f(L)}, 6, {f(20 - zr + 0.0)}, at=({f(xc)}, 23, {f((20 + zr) / 2)})))'
        f' | add(box({f(L)}, 6, {f(20 - zr + 0.0)}, at=({f(xc)}, -23, {f((20 + zr) / 2)})))',
        f'  | add(box(7, 7, 10.2, at=({f(X_PIV)}, 16.0, 84.9))) | add(box(7, 7, 10.2, at=({f(X_PIV)}, -16.0, 84.9)))',
        f'  | cut(cyl({f(BELL_RI)}, {f(L + 2)}, segs=96, axis=x, at=({f(xc)}, 0, {f(AX_Z)})))',
        f'  | cut(box(16, 22, 30, at=({f(X_PIV)}, 0, {f(AX_Z + 38)})))',
        f'  | cut(cyl({f(g1.hole_press)}, 9.0, segs=32, at=[({f(X_PIV)}, 16.0, 86.0), ({f(X_PIV)}, -16.0, 86.0)]))',
        f'  | {g1.PLA3}'])


POST_Z0 = 90.0


def part_post(name="slupek_widelek"):
    """slupek osi widelek: stoi na kolku 4x16 w nadlewie dzwonu, otwor O4,3 na os obrotu (os y)"""
    h = Z_PIV + 10.0 - POST_Z0
    return "\n".join([
        f'{name} = box(7, 7, {f(h)}, at=(0, 0, {f(POST_Z0 + h / 2)}))',
        f'  | cut(cyl(2.15, 10, segs=32, axis=y, at=(0, 0, {f(Z_PIV)})))',
        f'  | cut(cyl({f(g1.hole_press)}, 9.0, segs=32, at=(0, 0, {f(POST_Z0 + 4.4)})))',
        f'  | {g1.PLA3}'])


def part_plate():
    x0, x1 = X_GB_END, -144.0
    return "\n".join([
        f'plyta_dzwonu = box({f(x1 - x0)}, 90, 8, at=({f((x0 + x1) / 2)}, 0, {f(PLATE_Z[0] + 4)})) | bevel(vertical, 5, segs=4)',
        f'  | {g1.PLA1}'])


def part_riser():
    x0 = m4.X_ZAM - m3.GH - m3.FLY_T - 4.0 - 0.5 - 3.0
    x1 = m4.XC[-1] + m3.X_WO + 6.0 + 0.5 + 3.0
    L, xm = x1 - x0, (x0 + x1) / 2
    w, wall, top = 87.0, 3.0, 3.0
    z0, z1 = TABLE_Z, TABLE_Z + RISER_H
    ribs = [x0 + k * (L / 7.0) for k in range(1, 7)]
    s = [f'podest_silnika = box({f(L)}, {f(w)}, {f(RISER_H)}, at=({f(xm)}, 0, {f(z0 + RISER_H / 2)})) | bevel(vertical, 9, segs=4)',
         f'  | cut(box({f(L - 2 * wall)}, {f(w - 2 * wall)}, {f(RISER_H - top)}, at=({f(xm)}, 0, {f(z0 + (RISER_H - top) / 2 - 0.01)})) | bevel(vertical, 6, segs=4))']
    s.append("  | add(box(2.5, " + f(w - 2 * wall + 1) + ", " + f(RISER_H - top + 0.02) + ", at=[" +
             ", ".join(f'({f(x)}, 0, {f(z0 + (RISER_H - top) / 2)})' for x in ribs) + "]))")
    s.append(f'  | {g1.PLA1}')
    return "\n".join(s)


def clutch_scene(theta, eng=1):
    a1 = -(theta + PSI[0])
    tf = lambda x: f'\n  | rot(0, 0, {f(a1)}) {MAPX} | rot(90, 0, 0) | move({f(x)}, 0, {f(AX_Z)})'
    sl = 0.0 if eng else -SLIDE
    s = [part_disc_a() + tf(XA),
         f'kolki_tarczy = cyl(2, 16, segs=24, axis=x, at=[' + ", ".join(
             f'({f(X_FW - 0.0)}, {f(25 * math.cos(math.radians(45 + 90 * k)))}, {f(AX_Z + 25 * math.sin(math.radians(45 + 90 * k)))})' for k in range(4)) + f']) | {STEEL}',
         part_slider() + tf(XB + sl),
         part_sleeve() + tf(X_TUL0),
         part_bell(), part_plate(), part_riser(),
         part_post("slupek_widelek_1") + f'\n  | move({f(X_PIV)}, 16.0, 0)',
         part_post("slupek_widelek_2") + f'\n  | move({f(X_PIV)}, -16.0, 0)',
         f'kolki_slupkow = cyl(2, 16, segs=24, at=[({f(X_PIV)}, 16.0, {f(POST_Z0 - 4.0 + 8.0 - 8.0 + 4.0)}), ({f(X_PIV)}, -16.0, {f(POST_Z0 - 4.0 + 8.0 - 8.0 + 4.0)})]) | {STEEL}',
         part_fork() + (f'\n  | move(0, 0, {f(-Z_PIV)}) | rot(0, {f(-FORK_ANG if eng else FORK_ANG)}, 0) | move(0, 0, {f(Z_PIV)}) | move({f(X_PIV)}, 0, 0)'),
         f'sworzen_widelek = cyl(2, 36, segs=24, axis=y, at=({f(X_PIV)}, 0, {f(Z_PIV)})) | {STEEL}']
    return s


def assembly(theta, eng=1):
    sc = m11.assembly(theta)
    # otwory pod kolki w plaszczyznie kola zamachowego (4 x O4, 8 mm)
    holes = ", ".join(f'({f(25 * math.cos(math.radians(45 + 90 * k)))}, {f(25 * math.sin(math.radians(45 + 90 * k)))}, 4.49)' for k in range(4))
    PAN_NOTCH = "\n  | cut(box(4.5, 68, 30, at=(-141.25, 0, 21.0)))\n"
    blocks = re.split(r"(?m)^(?=[A-Za-z_]\w* = )", sc)
    for i, b in enumerate(blocks):
        if b.startswith("miska = "):
            blocks[i] = b.rstrip("\n") + PAN_NOTCH
        if b.startswith("kolo_zamachowe = "):
            blocks[i] = b.rstrip("\n") + f"\n  | cut(cyl({f(g1.hole_press)}, 9, segs=32, at=[{holes}]))\n"
    return "".join(blocks) + "\n" + "\n".join(clutch_scene(theta, eng))


def print_parts():
    flywheel = 'units("mm")\n' + m2.part_flywheel() + f"\n  | cut(cyl({f(g1.hole_press)}, 9, segs=32, at=[" + ", ".join(
        f'({f(25 * math.cos(math.radians(45 + 90 * k)))}, {f(25 * math.sin(math.radians(45 + 90 * k)))}, 4.49)' for k in range(4)) + "]))"
    return {
        "miska_olejowa": 'units("mm")\n' + m11.part_pan().replace("miska =", "miska_olejowa =") + "\n  | cut(box(4.5, 68, 30, at=(-141.25, 0, 21.0)))\n  | align_z0(0)",
        "kolo_zamachowe": flywheel,
        "tarcza_silnika": 'units("mm")\n' + part_disc_a() + '\n  | rot(180, 0, 0) | align_z0(0)',
        "suwak_sprzegla": 'units("mm")\n' + part_slider() + '\n  | rot(180, 0, 0) | align_z0(0)',
        "tuleja_wejsciowa": 'units("mm")\n' + part_sleeve(),
        "widelki_sprzegla": 'units("mm")\n' + part_fork().replace(f", {f(Z_PIV)})))", f", {f(Z_PIV)})))") + f'\n  | rot(0, 90, 0) | align_z0(0)',
        "slupek_widelek": 'units("mm")\n' + part_post() + '\n  | rot(0, 90, 0) | align_z0(0)',
        "dzwon": 'units("mm")\n' + part_bell() + '\n  | rot(0, 90, 0) | align_z0(0)',
        "plyta_dzwonu": 'units("mm")\n' + part_plate() + '\n  | align_z0(0)',
        "podest_silnika": 'units("mm")\n' + part_riser() + '\n  | rot(180, 0, 0) | align_z0(0)',
    }


def main(out_dir=None):
    forma = sys.argv[1] if len(sys.argv) > 1 else str(_MY.parents[2] / ".narzedzia/forma/package/bin/forma.mjs")
    out = Path(out_dir) if out_dir else _MY.parent / "wyjscie"
    for d in ("stl", "skrypty", "podglad", "zlozenie"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for name, sc in print_parts().items():
        (out / "skrypty" / f"{name}.forma").write_text(sc)
        print(f"--- {name}\n{g1.run(forma, sc, ['--scene', '--out', str(out / 'stl' / f'{name}.stl')], out).strip()[:400]}")
    for eng in (1, 0):
        sc = assembly(60, eng)
        (out / "skrypty" / f"zlozenie_60st_eng{eng}.forma").write_text(sc)
    print(g1.run(forma, (out / "skrypty" / "zlozenie_60st_eng1.forma").read_text(), ["--scene", "--out", str(out / "zlozenie" / "silnik_v8_sprzeglo.glb")], out)[-300:])


if __name__ == "__main__":
    main()
