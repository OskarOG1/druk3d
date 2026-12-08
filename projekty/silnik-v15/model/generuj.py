"""Silnik v1.5 (V8 90): napedzana pompa wody i pasek, mocowanie pompy do bloku, waz dolny.
Baza: silnik-v14. Zmiany: wałek rozrzadu wydluzony do x=144 (kolo pompy na wcisk na wałku, korbka zajmuje koniec walu korbowego),
pompa wody wspolosiowa z wałkiem rozrzadu (y=0, z=95,8) na plycie przykreconej kolkami do ściany czolowej bloku (modul 3 ma 2 otwory),
alternator i kolo przesuniete, pasek miedzy kolem pompy (wałek rozrzadu) a kolem alternatora. Uzycie: python3 .../generuj.py [forma.mjs]
"""
import importlib.util
import math
import re
import sys
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v14", _MY.parents[1] / "silnik-v14" / "model" / "generuj.py")
m14 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m14)
m13, m12, m4, m3, g1, f, pts, MAPX = m14.m13, m14.m12, m14.m13.m4, m14.m13.m3, m14.g1, m14.f, m14.pts, m14.MAPX
GREY, DARK, STEEL = m14.GREY, m14.DARK, m14.m12.STEEL
Z_CAM = m3.Z_CAM

# ---- zmiany stalych (przed generowaniem) ----
ROD_END = 144.0
m4.X_END = ROD_END
m13.PUMP_YZ, m13.PUMP_R, m13.PUMP_X = (0.0, Z_CAM), 19.0, (122.5, 133.0)
m13.PUL_X, m13.PUL_R = (133.5, 142.5), (18.5, 17.5)
m13.ALT_YZ, m13.ALT_X = (-60.0, Z_CAM), (144.0, 199.5)
m13.BELT_X = (135.0, 141.0)
m14.SAD_ZT = Z_CAM - 29.0
m14.SAD_X = (150.0, 190.0)
m14.part_strap = lambda: ""

# ---- tuleja wejsciowa wg skrzyni v0.2 (zapas wcisniecia 4 mm): L=47, kieszen O9x4 za gniazdem wciskowym ----
m12.TUL_L = 47.0
m12.X_TUL0 = m12.X_TUL1 - m12.TUL_L
m12.X_GB0 = m12.X_TUL0 - 8.3   # luz 0,3 mm do sciany (skrzynia dde2fcf)
m12.X_GB_END = m12.X_GB0 - (-14.0)


def part_sleeve_v2():
    L, P, H = m12.TUL_L, m12.TUL_PRESS, m12.TUL_HEX
    return "\n".join([
        f'tuleja_wejsciowa = cyl(10, {f(L)}, segs=64, z0=0)',
        f'  | cut(cyl(4.0, {f(P + 0.01)}, segs=48, z0=-0.01))',
        f'  | cut(cyl(4.5, 4.0, segs=48, z0={f(P)}))',
        f'  | cut(cyl({f(m12.HEXR(8.2))}, {f(H + 0.01)}, segs=6, z0={f(L - H)}))',
        f'  | {m12.g1.PLA1}'])


m12.part_sleeve = part_sleeve_v2

PL_X, PL_Y, PL_Z = (113.0, 122.0), 22.0, (80.0, 106.0)
DOW_Y, DOW_Z = 10.0, 88.0
WALL_FACE = 90.0 + m3.X_WO           # 111,5
ROD_R = 4.0

_disc0 = m13.disc


def _disc(name, r, x0, x1, y, z, mat=m13.GREY, hole=0.0):
    if name == "pompa_wody":
        hole = 4.6
    if name == "kolo_pompy":
        hole = ROD_R
        l = x1 - x0
        return (f'{name} = cyl({f(r)}, {f(l)}, segs=96, z0=0)'
                f'\n  | cut(cyl({f(hole)}, {f(l + 2)}, segs=48, z0=-1))'
                f'\n  | cut(cyl(1.5, {f(r + 1.0)}, segs=24, axis=x, at=({f((r + 1.0) / 2)}, 0, {f(l / 2)})))'
                f'\n  {MAPX} | move({f(x0)}, {f(y)}, {f(z)})\n  | {mat}')
    return _disc0(name, r, x0, x1, y, z, mat, hole)


m13.disc = _disc


def part_plate():
    holes = ", ".join(f'({f((PL_X[0] + 9.0 / 2 + 0.0 - 0.0))}, {f(s * DOW_Y)}, {f(DOW_Z)})' for s in (-1, 1))
    return "\n".join([
        f'plyta_pompy = box({f(PL_X[1] - PL_X[0])}, {f(2 * PL_Y)}, {f(PL_Z[1] - PL_Z[0])}, at=({f(sum(PL_X) / 2)}, 0, {f(sum(PL_Z) / 2)})) | bevel(vertical, 5, segs=4)',
        f'  | cut(cyl(4.6, 12, segs=48, axis=x, at=({f(sum(PL_X) / 2)}, 0, {f(Z_CAM)})))',
        f'  | cut(cyl({f(g1.hole_press)}, 8.6, segs=32, axis=x, at=[({f(PL_X[0] + 4.3 - 0.01)}, {f(-DOW_Y)}, {f(DOW_Z)}), ({f(PL_X[0] + 4.3 - 0.01)}, {f(DOW_Y)}, {f(DOW_Z)})]))',
        f'  | {DARK}'])


def part_dowels():
    xc = (WALL_FACE - 6.0 + PL_X[0] + 8.0) / 2
    return f'kolki_pompy = cyl(2, 16, segs=24, axis=x, at=[({f(xc)}, {f(-DOW_Y)}, {f(DOW_Z)}), ({f(xc)}, {f(DOW_Y)}, {f(DOW_Z)})]) | {STEEL}'


# waz dolny: stub na pompie (y>0) -> pion -> poziomo do chlodnicy
LH_Y = (45.0, 55.0)
LH_X0, LH_X1 = 124.0, m14.RAD_X[0]
LH_Z = (6.0, 18.0)


def part_lower_hose():
    zp = Z_CAM
    return "\n".join([
        f'waz_dolny = box(8, {f(LH_Y[1] - (m13.PUMP_YZ[0] + m13.PUMP_R - 0.5))}, 16, at=(128, {f(((m13.PUMP_YZ[0] + m13.PUMP_R - 0.5) + LH_Y[1]) / 2)}, {f(zp)}))',
        f'  | add(box(16, {f(LH_Y[1] - LH_Y[0])}, {f(zp + 8 - LH_Z[0])}, at=(132, {f(sum(LH_Y) / 2)}, {f((zp + 8 + LH_Z[0]) / 2)})))',
        f'  | add(box({f(LH_X1 - 124.0)}, {f(LH_Y[1] - LH_Y[0])}, {f(LH_Z[1] - LH_Z[0])}, at=({f((124.0 + LH_X1) / 2)}, {f(sum(LH_Y) / 2)}, {f(sum(LH_Z) / 2)})))',
        f'  | {DARK}'])


_shroud0 = m14.part_shroud


def part_shroud_notch():
    """Osłona wentylatora z wycięciem na wąż dolny (lokalnie: x=y świata, y=z świata-FAN_ZC)."""
    L = m14.SH_X[1] - m14.SH_X[0]
    y0, y1 = LH_Z[0] - m14.FAN_ZC - 2.0, LH_Z[1] - m14.FAN_ZC + 2.0
    return _shroud0() + f"\n  | cut(box(12, {f(y1 - y0)}, {f(L + 2)}, at=(50, {f((y0 + y1) / 2)}, {f(L / 2)})))"


m14.part_shroud = part_shroud_notch


def assembly(theta, eng=1):
    sc = m14.assembly(theta, eng)
    sc += "\n" + part_plate() + "\n" + part_dowels() + "\n" + part_lower_hose()
    holes = ", ".join(f'({f(WALL_FACE - 3.25 + 0.01)}, {f(s * DOW_Y)}, {f(DOW_Z)})' for s in (-1, 1))
    blocks = re.split(r"(?m)^(?=[A-Za-z_]\w* = )", sc)
    for i, b in enumerate(blocks):
        if b.startswith("blok_V_m3 = "):
            blocks[i] = b.rstrip("\n") + f"\n  | cut(cyl({f(g1.hole_press)}, 6.52, segs=32, axis=x, at=[{holes}]))\n"
    return "".join(blocks)


def print_parts():
    p = {
        "plyta_pompy": 'units("mm")\n' + part_plate().replace("plyta_pompy = box", "plyta_pompy = box") + '\n  | rot(0, 90, 0) | align_z0(0)',
        "waz_dolny": 'units("mm")\n' + part_lower_hose() + '\n  | align_z0(0)',
        "pasek": 'units("mm")\n' + m13.part_belt().replace(f"\n  {MAPX} | move({f(m13.BELT_X[0])}, 0, 0)", ""),
        "podstawka_alternatora": 'units("mm")\n' + m14.part_saddle() + '\n  | align_z0(0)',
        "oslona_wentylatora": 'units("mm")\n' + part_shroud_notch(),
        "tuleja_wejsciowa": 'units("mm")\n' + part_sleeve_v2(),
        "plyta_dzwonu": 'units("mm")\n' + m12.part_plate() + '\n  | align_z0(0)',
        "blok_V_czolo": 'units("mm")\n' + m3.part_block_v() + f'\n  | cut(cyl({f(g1.hole_press)}, 6.52, segs=32, axis=x, at=[({f(m3.X_WO - 3.25 + 0.01)}, {f(-DOW_Y)}, {f(DOW_Z)}), ({f(m3.X_WO - 3.25 + 0.01)}, {f(DOW_Y)}, {f(DOW_Z)})]))\n  | align_z0(0)',
    }
    for nm, r, l in (("pompa_wody", m13.PUMP_R, m13.PUMP_X[1] - m13.PUMP_X[0]), ("kolo_pompy", m13.PUL_R[0], m13.PUL_X[1] - m13.PUL_X[0])):
        hole = 4.6 if nm == "pompa_wody" else ROD_R
        extra = f'\n  | cut(cyl(1.5, {f(r + 1.0)}, segs=24, axis=x, at=({f((r + 1.0) / 2)}, 0, {f(l / 2)})))' if nm == "kolo_pompy" else ""
        p[nm] = f'units("mm")\n{nm} = cyl({f(r)}, {f(l)}, segs=96, z0=0)\n  | cut(cyl({f(hole)}, {f(l + 2)}, segs=48, z0=-1)){extra}\n  | {GREY}'
    return p


def main(out_dir=None):
    forma = sys.argv[1] if len(sys.argv) > 1 else str(_MY.parents[2] / ".narzedzia/forma/package/bin/forma.mjs")
    out = Path(out_dir) if out_dir else _MY.parent / "wyjscie"
    for d in ("stl", "skrypty", "podglad", "zlozenie"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for name, sc in print_parts().items():
        (out / "skrypty" / f"{name}.forma").write_text(sc)
        print(f"--- {name}\n{g1.run(forma, sc, ['--scene', '--out', str(out / 'stl' / f'{name}.stl')], out).strip()[:300]}")
    sc = assembly(60)
    (out / "skrypty" / "zlozenie_60st.forma").write_text(sc)
    print(g1.run(forma, sc, ["--scene", "--out", str(out / "zlozenie" / "silnik_v8_pompa.glb")], out)[-300:])


if __name__ == "__main__":
    main()
