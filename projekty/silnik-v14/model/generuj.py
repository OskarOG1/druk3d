"""Silnik v1.4 (V8 90): mocowania i chlodzenie = plyta stojaka, podstawka alternatora, chlodnica, oslona z wentylatorem,
obudowa termostatu, waz gorny z kolankiem. Baza: silnik-v13. Uklad jak v12 (os walu x, z=46, stol z=-24).
Uzycie: python3 projekty/silnik-v14/model/generuj.py [forma.mjs]
"""
import importlib.util
import math
import sys
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v13", _MY.parents[1] / "silnik-v13" / "model" / "generuj.py")
m13 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m13)
m12, g1, f, pts, MAPX = m13.m12, m13.g1, m13.f, m13.pts, m13.MAPX
GREY, DARK = m13.GREY, m13.DARK
TABLE_Z = m12.TABLE_Z
PL_X0, PL_X1, PL_Y = 155.0, 255.0, (-80.0, 60.0)
PL_Z = (TABLE_Z, TABLE_Z + 8.0)
# chlodnica
RAD_X, RAD_Y, RAD_Z = (227.0, 247.0), 55.0, (PL_Z[1], 90.0)
TANK_Z = (90.0, 104.0)
FAN_ZC = (RAD_Z[0] + RAD_Z[1]) / 2.0     # os wentylatora
SH_X = (213.0, 227.0)
SH_RO, SH_RI, FAN_R = 50.0, 46.5, 44.0
# obudowa termostatu i waz
TH_X, TH_R, TH_Z = (95.5, 116.3), 15.0, 147.0
HOSE_Z, HOSE_W = 153.0, 16.0
HOSE_X = (116.8, 227.0)
ELB_X, ELB_Z = (227.0, 243.0), (TANK_Z[1], HOSE_Z + HOSE_W / 2)
# podstawka alternatora
SAD_X, SAD_Y, SAD_ZT = (160.0, 195.0), (-75.0, -45.0), 100.0 - 29.0


def part_plate():
    return "\n".join([
        f'plyta_stojaka = box({f(PL_X1 - PL_X0)}, {f(PL_Y[1] - PL_Y[0])}, 8, at=({f((PL_X0 + PL_X1) / 2)}, {f(sum(PL_Y) / 2)}, {f(sum(PL_Z) / 2)})) | bevel(vertical, 6, segs=4)',
        f'  | {g1.PLA1}'])


def part_saddle():
    return "\n".join([
        f'podstawka_alternatora = box({f(SAD_X[1] - SAD_X[0])}, {f(SAD_Y[1] - SAD_Y[0])}, {f(SAD_ZT - PL_Z[1])}, at=({f(sum(SAD_X) / 2)}, {f(sum(SAD_Y) / 2)}, {f((SAD_ZT + PL_Z[1]) / 2)}))',
        f'  | {g1.PLA1}'])


def part_radiator():
    cx, ex = sum(RAD_X) / 2, RAD_X[1] - RAD_X[0]
    s = [f'chlodnica = box({f(ex)}, {f(2 * RAD_Y)}, {f(RAD_Z[1] - RAD_Z[0])}, at=({f(cx)}, 0, {f(sum(RAD_Z) / 2)}))']
    # zebra rdzenia (rowki od strony wentylatora)
    for k in range(-10, 11):
        s.append(f'  | cut(box(3, 2.0, {f(RAD_Z[1] - RAD_Z[0] - 4)}, at=({f(RAD_X[0] + 1.5)}, {f(k * 5.0)}, {f(sum(RAD_Z) / 2)})))')
    s.append(f'  | add(box({f(ex + 4)}, {f(2 * RAD_Y)}, {f(TANK_Z[1] - TANK_Z[0])}, at=({f(cx)}, 0, {f(sum(TANK_Z) / 2)})) | bevel(vertical, 5, segs=4))')
    s.append(f'  | {GREY}')
    return "\n".join(s)


def ring(r_out, r_in):
    return g1.circle(0.0, 0.0, r_out, 96), g1.circle(0.0, 0.0, r_in, 96)


def part_shroud():
    L = SH_X[1] - SH_X[0]
    o, i = ring(SH_RO, SH_RI)
    s = [f'oslona_wentylatora = extrude2d({pts(o)}, 0, {f(L)})',
         f'  | cut(extrude2d({pts(i)}, -1, {f(L + 2)}))']
    for a in (90.0, 210.0, 330.0):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        r0, r1 = 5.0, SH_RI + 1.0
        w = 3.0
        px, py = -sa * w, ca * w
        poly = [(round(r0 * ca - px, 4), round(r0 * sa - py, 4)), (round(r1 * ca - px, 4), round(r1 * sa - py, 4)),
                (round(r1 * ca + px, 4), round(r1 * sa + py, 4)), (round(r0 * ca + px, 4), round(r0 * sa + py, 4))]
        s.append(f'  | add(extrude2d({pts(poly)}, 0, 3))')
    s.append('  | add(cyl(7, 3, segs=48, z0=0))')
    s.append('  | cut(cyl(2.15, 10, segs=32, z0=-1))')
    s.append(f'  | {DARK}')
    return "\n".join(s)


def part_fan():
    s = ['wentylator = cyl(8, 6, segs=48, z0=0)']
    for k in range(6):
        a = math.radians(60 * k)
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa * 6.0, ca * 6.0
        r0, r1 = 7.0, FAN_R
        poly = [(round(r0 * ca - px, 4), round(r0 * sa - py, 4)), (round(r1 * ca - 1.2 * px, 4), round(r1 * sa - 1.2 * py, 4)),
                (round(r1 * ca + 1.2 * px, 4), round(r1 * sa + 1.2 * py, 4)), (round(r0 * ca + px, 4), round(r0 * sa + py, 4))]
        s.append(f'  | add(extrude2d({pts(poly)}, 0, 2))')
    s.append('  | cut(cyl(2.15, 10, segs=32, z0=-1))')
    s.append(f'  | {GREY}')
    return "\n".join(s)


def part_thermostat():
    return "\n".join([
        f'obudowa_termostatu = cyl({f(TH_R)}, {f(TH_X[1] - TH_X[0])}, segs=64, z0=0)',
        f'  | {DARK}'])


def part_strap():
    """wspornik pompy: pas nad pompa, przylega do obudowy termostatu"""
    return "\n".join([
        f'wspornik_pompy = box({f(m13.PUMP_X[1] - TH_X[1])}, 20, 3.0, at=({f((TH_X[1] + m13.PUMP_X[1]) / 2)}, 0, {f(m13.PUMP_YZ[1] + m13.PUMP_R + 0.3 + 1.5)}))',
        f'  | add(box(3, 20, {f(TH_Z - TH_R * 0.0 - (m13.PUMP_YZ[1] + m13.PUMP_R) + 14.0)}, at=({f(m13.PUMP_X[1] + 1.5)}, 0, {f((m13.PUMP_YZ[1] + m13.PUMP_R + 0.3 + 3.0 + m13.PUMP_YZ[1] + m13.PUMP_R - 10.0) / 2)})))' if False else '',
        f'  | {DARK}'])


def part_hose():
    return "\n".join([
        f'waz_gorny = box({f(HOSE_X[1] - HOSE_X[0])}, {f(HOSE_W)}, {f(HOSE_W)}, at=({f(sum(HOSE_X) / 2)}, 0, {f(HOSE_Z)}))',
        f'  | add(box({f(ELB_X[1] - ELB_X[0])}, {f(HOSE_W)}, {f(ELB_Z[1] - ELB_Z[0])}, at=({f(sum(ELB_X) / 2)}, 0, {f(sum(ELB_Z) / 2)})))',
        f'  | {DARK}'])


def parts_scene():
    ax = lambda s, x0: s + f'\n  {MAPX} | move({f(x0)}, 0, {f(FAN_ZC)})'
    return [part_plate(), part_saddle(), part_radiator(),
            ax(part_shroud(), SH_X[0]),
            ax(part_fan(), SH_X[0] + 3.5),
            f'kolek_wentylatora = cyl(2, 12, segs=24, axis=x, at=({f(SH_X[0] + 6)}, 0, {f(FAN_ZC)})) | {m12.STEEL}',
            part_thermostat().replace("obudowa_termostatu = cyl", "obudowa_termostatu = cyl") + f'\n  {MAPX} | move({f(TH_X[0])}, 0, {f(TH_Z)})',
            part_strap(), part_hose()]


def assembly(theta, eng=1):
    return m13.assembly(theta, eng) + "\n" + "\n".join(parts_scene())


def print_parts():
    return {
        "plyta_stojaka": 'units("mm")\n' + part_plate() + '\n  | align_z0(0)',
        "podstawka_alternatora": 'units("mm")\n' + part_saddle() + '\n  | align_z0(0)',
        "chlodnica": 'units("mm")\n' + part_radiator() + '\n  | rot(0, 180, 0) | align_z0(0)',
        "oslona_wentylatora": 'units("mm")\n' + part_shroud(),
        "wentylator": 'units("mm")\n' + part_fan(),
        "obudowa_termostatu": 'units("mm")\n' + part_thermostat(),
        "wspornik_pompy": 'units("mm")\n' + part_strap() + '\n  | align_z0(0)',
        "waz_gorny": 'units("mm")\n' + part_hose() + '\n  | rot(90, 0, 0) | align_z0(0)',
    }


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
    print(g1.run(forma, sc, ["--scene", "--out", str(out / "zlozenie" / "silnik_v8_chlodzenie.glb")], out)[-300:])


if __name__ == "__main__":
    main()
