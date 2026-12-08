"""Silnik v1.1 (V8 90): obudowy = miska olejowa, pokrywy zaworow x2, pokrywa rozrzadu.
Baza: silnik-v04 w trybie V8 (SILNIK_TYP=V8). Obudowy sa nieruchome i tylko osłaniaja, nie przenosza obciazen.
Uzycie: python3 projekty/silnik-v11/model/generuj.py [forma.mjs]
"""
import importlib.util
import os
import sys
from pathlib import Path

os.environ["SILNIK_TYP"] = "V8"
_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v04", _MY.parents[2] / "archiwum" / "projekty" / "silnik-v04" / "model" / "generuj.py")
m4 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m4)
m3, m2, g1, f, pts = m4.m3, m4.m2, m4.g1, m4.f, m4.pts
XC, AX_Z, MAPX = m4.XC, m4.AX_Z, m4.MAPX

WALL = 2.5            # sciana pokryw
PAN_WALL, PAN_FLOOR, PAN_H, PAN_CLR = 3.0, 2.4, 24.0, 0.5

# pokrywa zaworow (uklad pionowego banku, jak glowica): od gornej plaszczyzny glowic do gory dzwigni
VC_X = (XC[0] - 23.0 - 1.0, XC[-1] + 23.0 + 1.0)
VC_Y = (-11.0, 46.5)                       # wnetrze
VC_Z = (m2.HEAD_TOP, m2.Z_PIV + 11.5)      # wnetrze od 150 do 177


def part_pan():
    """miska: taca wokol plyty podstawy, plyta lezy na dnie. Uklad zlozenia: dno ponizej z=0."""
    x0 = m4.X_ZAM - m3.GH - m3.FLY_T - 4.0
    x1 = XC[-1] + m3.X_WO + 6.0
    L, xm = x1 - x0, (x0 + x1) / 2
    iw, il = 80.0 + 2 * PAN_CLR, L + 2 * PAN_CLR
    ow, ol = iw + 2 * PAN_WALL, il + 2 * PAN_WALL
    zb = -PAN_FLOOR
    return "\n".join([
        f'miska = box({f(ol)}, {f(ow)}, {f(PAN_H)}, at=({f(xm)}, 0, {f(zb + PAN_H / 2)})) | bevel(vertical, 9, segs=4)',
        f'  | cut(box({f(il)}, {f(iw)}, {f(PAN_H)}, at=({f(xm)}, 0, {f(0 + PAN_H / 2)})) | bevel(vertical, 6.5, segs=4))',
        f'  | cut(box(8, 68, {f(PAN_H)}, at=({f(x1 + PAN_CLR + PAN_WALL / 2 - 0.5)}, 0, {f(6.0 + PAN_H / 2)})))',
        f'  | {g1.PLA3}'])


def part_valve_cover(name):
    xa, xb = VC_X
    ya, yb = VC_Y
    za, zb = VC_Z
    ox, oy = (xb - xa) + 2 * WALL, (yb - ya) + 2 * WALL
    oz = (zb - za) + WALL
    return "\n".join([
        f'{name} = box({f(ox)}, {f(oy)}, {f(oz)}, at=({f((xa + xb) / 2)}, {f((ya + yb) / 2)}, {f(za + oz / 2)})) | bevel(vertical, 6, segs=4)',
        f'  | cut(box({f(xb - xa)}, {f(yb - ya)}, {f(zb - za)}, at=({f((xa + xb) / 2)}, {f((ya + yb) / 2)}, {f(za + (zb - za) / 2 - 0.01)})) | bevel(vertical, 4, segs=4))',
        f'  | {g1.PLA3}'])


# pokrywa rozrzadu: pierscien wokol pary zebatek (z=22 przy AX_Z, z=44 przy Z_CAM), miedzy kolem zamachowym a blokiem
TC_X = (m4.X_ZAM - m3.GH + 0.25, m4.X_ZAM - m3.GH + 0.25 + 8.4)   # -125.0 ... -116.1
TC_R1, TC_R2 = 20.5, 38.0          # promienie wnetrza: maly (zebnik), duzy (kolo rozrzadu)


def tc_outline(r1, r2):
    return g1.hull(g1.circle(0.0, AX_Z, r1, 64) + g1.circle(0.0, m3.Z_CAM, r2, 96))


def part_timing_cover():
    L = TC_X[1] - TC_X[0]
    foot = lambda y0, y1: f'extrude2d({pts([(y0, 6.0), (y1, 6.0), (y1, 27.0), (y0, 27.0)])}, 0, {f(L)})'
    return "\n".join([
        f'pokrywa_rozrzadu = extrude2d({pts(tc_outline(TC_R1 + WALL, TC_R2 + WALL))}, 0, {f(L)})',
        f'  | add({foot(-14.0, -8.0)}) | add({foot(8.0, 14.0)})',
        f'  | cut(extrude2d({pts(tc_outline(TC_R1, TC_R2))}, -1, {f(L + 2)}))',
        f'  | {g1.PLA3}'])


def extra_assembly():
    s = [part_pan().replace("miska =", "miska =", 1)]
    for side in ("L", "P"):
        s.append(m3.place(side, part_valve_cover(f"pokrywa_zaworow_{side}")))
    s.append(part_timing_cover() + f'\n  {MAPX} | move({f(TC_X[0])}, 0, 0)')
    return s


_asm0, _pp0 = m4.assembly, m4.print_parts


def assembly(theta):
    return _asm0(theta) + "\n" + "\n".join(extra_assembly())


def print_parts():
    p = {}
    p["miska_olejowa"] = 'units("mm")\n' + part_pan().replace("miska =", "miska_olejowa =") + '\n  | align_z0(0)'
    p["pokrywa_zaworow"] = 'units("mm")\n' + part_valve_cover("pokrywa_zaworow") + '\n  | rot(180, 0, 0) | align_z0(0)'
    p["pokrywa_rozrzadu"] = 'units("mm")\n' + part_timing_cover() + '\n  | align_z0(0)'
    return p


def main(out_dir=None):
    """tylko nowe czesci + zlozenie (reszta w ../silnik-v10/wyjscie)"""
    forma = sys.argv[1] if len(sys.argv) > 1 else str(_MY.parents[2] / ".narzedzia/forma/package/bin/forma.mjs")
    out = Path(out_dir) if out_dir else _MY.parent / "wyjscie"
    for d in ("stl", "skrypty", "podglad", "zlozenie"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for name, sc in print_parts().items():
        (out / "skrypty" / f"{name}.forma").write_text(sc)
        print(f"--- {name}\n{g1.run(forma, sc, ['--scene', '--out', str(out / 'stl' / f'{name}.stl')], out).strip()}")
    sc = assembly(60)
    (out / "skrypty" / "zlozenie_60st.forma").write_text(sc)
    print(g1.run(forma, sc, ["--scene", "--out", str(out / "zlozenie" / "silnik_v8_obudowy.glb")], out))


if __name__ == "__main__":
    main()
