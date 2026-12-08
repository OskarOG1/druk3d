"""Silnik v1.3 (V8 90): osprzet wizualny = kolektor ssacy z gaznikiem i filtrem, kolektory wydechowe, aparat zaplonowy,
pompa wody z kolem pasowym, alternator z kolem, pasek. Wszystko nieruchome (poza obrotem nie ma nic), bez mocowan, tylko wyglad.
Baza: silnik-v12 (stan sprzegla zalaczony). Uklad wspolrzednych jak v12 (os walu x, z=46, stol z=-24).
Uzycie: python3 projekty/silnik-v13/model/generuj.py [forma.mjs]
"""
import importlib.util
import math
import sys
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v12", _MY.parents[1] / "silnik-v12" / "model" / "generuj.py")
m12 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m12)
m11, m4, m3, g1, f, pts = m12.m11, m12.m4, m12.m3, m12.g1, m12.f, m12.pts
XC, MAPX, AX_Z = m4.XC, m4.MAPX, m4.AX_Z
XOFF = m3.XOFF
PLA = g1.PLA3
GREY = 'mat("osprzet", color=(0.55, 0.55, 0.58), roughness=0.5)'
DARK = 'mat("osprzet_ciemny", color=(0.18, 0.18, 0.2), roughness=0.6)'

# kolektor ssacy (kolektor w dolinie V, wspolrzedne globalne)
PL_X = (XC[0] - 5.0, XC[-1] + 5.0)    # -95 .. 95
PL_Y, PL_Z = 26.0, (138.0, 156.0)
RUN_Y = (25.5, 34.0)                  # kanaly od kolektora do glowic (|y|)
RUN_Z = (138.0, 152.0)                # spod kanalow licowany z dnem kolektora (PL_Z[0]=138) -> 0 nawisow w druku
CARB_Z0, CARB_BASE, CARB_H, CARB_R = PL_Z[1], 4.0, 26.0, 23.0
FILT_R, FILT_H = 50.0, 30.0
# kolektor wydechowy (uklad pionowego banku, jak glowica; przez place())
EX_Y, EX_Z = (-42.0, -26.0), (132.0, 148.0)
# aparat zaplonowy
DIST_X, DIST_R = 75.0, 17.0
# pompa wody i alternator (os x, wspolrzedne y z)
PUMP_YZ, PUMP_R, PUMP_X = (0.0, 118.0), 23.0, (116.8, 138.0)
ALT_YZ, ALT_R, ALT_X = (-60.0, 100.0), 29.0, (149.5, 205.0)
PUL_X, PUL_R = (139.0, 148.0), (20.0, 19.0)
BELT_X = (141.0, 146.0)


def mk(name, body, mat=GREY):
    return f"{name} = {body}\n  | {mat}"


def part_intake():
    s = [f'kolektor_ssacy = box({f(PL_X[1] - PL_X[0])}, {f(2 * PL_Y)}, {f(PL_Z[1] - PL_Z[0])}, at=({f((PL_X[0] + PL_X[1]) / 2)}, 0, {f(sum(PL_Z) / 2)})) | bevel(vertical, 6, segs=4)']
    xs = [xc + o for xc in XC for o in (-XOFF, XOFF)]
    for side, sy in (("L", -1), ("P", 1)):
        for xc in XC:
            x = xc + (-XOFF if side == "L" else XOFF)
            y0, y1 = RUN_Y
            ym, h = sy * (y0 + y1) / 2 + 0.0, y1 - y0 + 0.2
            s.append(f'  | add(box(12, {f(h)}, {f(RUN_Z[1] - RUN_Z[0])}, at=({f(x)}, {f(ym)}, {f(sum(RUN_Z) / 2)})))')
    s.append(f'  | {GREY}')
    return "\n".join(s)


def part_carb():
    return "\n".join([
        f'gaznik = box(70, 70, {f(CARB_BASE)}, at=(0, 0, {f(CARB_Z0 + CARB_BASE / 2)})) | bevel(vertical, 8, segs=4)',
        f'  | add(cyl({f(CARB_R)}, {f(CARB_H + 0.02)}, segs=64, z0={f(CARB_Z0 + CARB_BASE - 0.01)}))',
        f'  | {DARK}'])


def part_filter():
    z0 = CARB_Z0 + CARB_BASE + CARB_H
    return "\n".join([
        f'filtr_powietrza = cyl({f(FILT_R)}, {f(FILT_H)}, segs=96, z0={f(z0 + 0.0)})',
        f'  | cut(cyl({f(FILT_R - 6)}, {f(FILT_H - 5)}, segs=96, z0={f(z0 - 0.01)}) | cut(cyl(8, 2, segs=32, z0={f(z0 - 0.02)})))' if False else
        f'  | cut(cyl({f(CARB_R - 3)}, {f(FILT_H - 5)}, segs=64, z0={f(z0 - 0.01)}))',
        f'  | {GREY}'])


def part_exhaust(side, placed=True):
    y0, y1 = EX_Y
    z0, z1 = EX_Z
    xl = XC[0] - XOFF - 10.0
    xr = XC[-1] - XOFF + 10.0
    s = [f'kolektor_wydechowy_{side} = box({f(xr - xl)}, {f(y1 - y0)}, {f(z1 - z0)}, at=({f((xl + xr) / 2)}, {f((y0 + y1) / 2)}, {f((z0 + z1) / 2)})) | bevel(vertical, 4, segs=4)']
    for xc in XC:
        s.append(f'  | add(box(12, 3.0, 8, at=({f(xc)}, -24.8, {f((z0 + z1) / 2)})))')
    s.append(f'  | {DARK}')
    sc = "\n".join(s)
    return m3.place(side, sc) if placed else sc


def part_distributor():
    return "\n".join([
        f'aparat_zaplonowy = cyl({f(DIST_R)}, 24, segs=64, z0={f(PL_Z[1])})',
        f'  | add(cone({f(DIST_R)}, {f(DIST_R + 3)}, 3.04, segs=64) | align_z0({f(PL_Z[1] + 20.98)}))',
        f'  | add(cyl({f(DIST_R + 3)}, 14, segs=64, z0={f(PL_Z[1] + 23.99)}))',
        f'  | {DARK}'])


def disc(name, r, x0, x1, y, z, mat=GREY, hole=0.0):
    """walec o osi x: lokalnie os z (MAPX), wiec definiujemy wzdluz z i obracamy"""
    s = f'{name} = cyl({f(r)}, {f(x1 - x0)}, segs=96, z0=0)'
    if hole:
        s += f'\n  | cut(cyl({f(hole)}, {f(x1 - x0 + 2)}, segs=48, z0=-1))'
    return s + f'\n  {MAPX} | move({f(x0)}, {f(y)}, {f(z)})\n  | {mat}'


def part_belt():
    (yp, zp), (ya, za) = PUMP_YZ, ALT_YZ
    rp, ra = PUL_R[0] + 1.5, PUL_R[1] + 1.5
    # stadion (obrys paska) w plaszczyznie yz: lokalnie (u,v) = (y,z) po MAPX
    dy, dz = ya - yp, za - zp
    L = math.hypot(dy, dz)
    ang = math.atan2(dz, dy)
    n = 40
    pts_o = []
    for k in range(n + 1):  # luk wokol alternatora (kierunek od pompy)
        t = ang - math.pi / 2 + math.pi * k / n
        pts_o.append((ya + ra * math.cos(t), za + ra * math.sin(t)))
    for k in range(n + 1):
        t = ang + math.pi / 2 + math.pi * k / n
        pts_o.append((yp + rp * math.cos(t), zp + rp * math.sin(t)))
    inner = []
    for k in range(n + 1):
        t = ang - math.pi / 2 + math.pi * k / n
        inner.append((ya + (ra - 2.5) * math.cos(t), za + (ra - 2.5) * math.sin(t)))
    for k in range(n + 1):
        t = ang + math.pi / 2 + math.pi * k / n
        inner.append((yp + (rp - 2.5) * math.cos(t), zp + (rp - 2.5) * math.sin(t)))
    h = BELT_X[1] - BELT_X[0]
    return "\n".join([
        f'pasek = extrude2d({pts([(round(a, 4), round(b, 4)) for a, b in pts_o])}, 0, {f(h)})',
        f'  | cut(extrude2d({pts([(round(a, 4), round(b, 4)) for a, b in inner])}, -1, {f(h + 1)}))',
        f'  {MAPX} | move({f(BELT_X[0])}, 0, 0)',
        f'  | {DARK}'])


def parts_scene():
    s = [part_intake().replace("kolektor_ssacy =", "kolektor_ssacy =", 1), part_carb(), part_filter(),
         part_exhaust("L"), part_exhaust("P"), part_distributor() + f'\n  | move({f(DIST_X)}, 0, 0)',
         disc("pompa_wody", PUMP_R, PUMP_X[0], PUMP_X[1], *PUMP_YZ),
         disc("kolo_pompy", PUL_R[0], PUL_X[0], PUL_X[1], *PUMP_YZ, mat=DARK),
         disc("alternator", ALT_R, ALT_X[0], ALT_X[1], *ALT_YZ),
         disc("kolo_alternatora", PUL_R[1], PUL_X[0], PUL_X[1], *ALT_YZ, mat=DARK),
         part_belt()]
    return s


def assembly(theta, eng=1):
    return m12.assembly(theta, eng) + "\n" + "\n".join(parts_scene())


def print_parts():
    p = {}
    p["kolektor_ssacy"] = 'units("mm")\n' + part_intake() + '\n  | align_z0(0)'
    p["gaznik"] = 'units("mm")\n' + part_carb() + '\n  | align_z0(0)'
    p["filtr_powietrza"] = 'units("mm")\n' + part_filter() + '\n  | rot(180, 0, 0) | align_z0(0)'
    p["kolektor_wydechowy"] = 'units("mm")\n' + part_exhaust("L", False).replace("kolektor_wydechowy_L =", "kolektor_wydechowy =") + '\n  | align_z0(0)'
    p["aparat_zaplonowy"] = 'units("mm")\n' + part_distributor() + '\n  | align_z0(0)'
    for nm, r, l in (("pompa_wody", PUMP_R, PUMP_X[1] - PUMP_X[0]), ("alternator", ALT_R, ALT_X[1] - ALT_X[0]),
                     ("kolo_pompy", PUL_R[0], PUL_X[1] - PUL_X[0]), ("kolo_alternatora", PUL_R[1], PUL_X[1] - PUL_X[0])):
        p[nm] = f'units("mm")\n{nm} = cyl({f(r)}, {f(l)}, segs=96, z0=0)\n  | {GREY}'
    p["pasek"] = 'units("mm")\n' + part_belt().replace(f"\n  {MAPX} | move({f(BELT_X[0])}, 0, 0)", "")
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
    print(g1.run(forma, sc, ["--scene", "--out", str(out / "zlozenie" / "silnik_v8_osprzet.glb")], out)[-300:])


if __name__ == "__main__":
    main()
