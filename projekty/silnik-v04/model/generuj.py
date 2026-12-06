"""Silnik v0.4 - V4 90 st. = 2 moduly V2 z v0.3 wzdluz osi walu, wal z 2 czopami co 180 st.
Generator skryptow Forma-Pipe. Konfiguracja na gorze (N, PSI, PITCH) obsluguje tez V8 (4 moduly, wal krzyzowy), patrz v1.0.

Uzycie (z katalogu glownego repo):  python3 projekty/silnik-v04/model/generuj.py
Modul i = V2 z v0.3 przesuniety o xc_i w X. Czop modulu ma kat PSI[i] wzgledem czopu 0 (theta_modulu = theta + PSI[i]).
Polaczenie wału miedzy modulami: tuleja szesciokatna (lacznik) na dwoch szesciokatnych koncówkach policzków.
Uwaga (V8 krzyzowy, PSI = 0/90/270/180): szesciokaty sasiednich czopów nie sa wspolosiowe z faza (90 st. mod 60 = 30),
wiec dla V8 policzki dostana obrot szesciokata o -PSI mod 60 (do zrobienia w v1.0).
"""
import importlib.util
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_s3 = importlib.util.spec_from_file_location("generuj_v03", HERE.parents[1] / "silnik-v03" / "model" / "generuj.py")
m3 = importlib.util.module_from_spec(_s3)
_s3.loader.exec_module(m3)
m2, g1 = m3.m2, m3.g1
f, pts = g1.f, g1.pts

# ---------------- KONFIGURACJA ----------------
import os
_TYP = os.environ.get("SILNIK_TYP", "V4")
if _TYP == "V8":
    N, PSI = 4, [0.0, 90.0, 270.0, 180.0]    # wal krzyzowy; kolejnosc zaplonu patrz wyjscie/zaplon.txt
    # przesuniecie krzywek o 360 st. walu (=180 st. krzywki), zeby zaplon byl rownomierny co 90 st.
    CAM_SHIFT = {("L", 1): 180.0, ("L", 3): 180.0, ("P", 1): 180.0}
else:
    N, PSI = 2, [0.0, 180.0]                 # V4: czopy co 180 st.
    CAM_SHIFT = {}
PITCH = 60.0                # rozstaw modulow w X
GAP = PITCH - 2 * (m3.X_WEB_OUT + m3.J_LEN)   # luka miedzy koncami czopow sasiednich modulow (15)
HX_JOIN = 7.0               # dlugosc szesciokatow w tulei
AX_Z, STEEL = g1.AX_Z, g1.STEEL
XC = [(i - (N - 1) / 2.0) * PITCH for i in range(N)]
MAPX = m3.MAPX
RH = m2.RH
X_ZAM = XC[0] + m3.X_FLY0    # poczatek zebnika (koniec -X)
X_END = XC[-1] + m3.X_WO + 1.0


def mod(script, i, xc, suffix=None):
    """nazwa -> nazwa_m{i}, przesuniecie o xc w X."""
    name = re.match(r"(\w+) = ", script).group(1)
    sfx = f"_m{i}" if suffix is None else suffix
    return script.replace(f"{name} =", f"{name}{sfx} =", 1) + f"\n  | move({f(xc)}, 0, 0)"


def delta_hex(i):
    """obrot szesciokata na policzkach modulu i, zeby sasiednie szesciokaty tulei byly wspolosiowe z faza (mod 60)."""
    return PSI[i] % 60.0


def web(name, hexlen, delta=0.0):
    """policzek wału z szesciokatem hexlen na koncu czopa (jak v0.1/v0.2, zmienna dlugosc)."""
    return "\n".join([
        f'{name} = extrude2d({pts(g1.WEB)}, 0, {f(g1.T_W)})',
        f'  | add(cyl({f(g1.J / 2)}, {f(m3.J_LEN + 0.02)}, segs=48, z0={f(g1.T_W - 0.02)}))',
        f'  | add(cyl({f(g1.HEX / (2 * math.cos(math.pi / 6)))}, {f(hexlen + 0.02)}, segs=6, z0={f(g1.T_W + m3.J_LEN - 0.02)}) | rot(0, 0, {f(delta)}))',
        f'  | cut(cyl({f(g1.hole_press)}, 40, segs=32, at=({f(g1.R)}, 0, 0)))',
        f'  | {g1.PLA2}'])


def web_names(i):
    """(prawy, lewy) policzek modulu i i dlugosci szesciokatow."""
    d = delta_hex(i)
    sfx = "" if d == 0 else f"_d{int(d)}"
    right = ("wal_prawa_korbka", 10.0, d) if i == N - 1 else ("wal_prawa_lacz" + sfx, HX_JOIN, d)
    left = ("wal_lewa_zamach", m3.HX_B, d) if i == 0 else ("wal_lewa_lacz" + sfx, HX_JOIN, d)
    return right, left


def sleeve():
    return "\n".join([
        f'lacznik = cyl(7, {f(GAP)}, segs=48, z0=0)',
        f'  | cut(cyl({f(RH)}, {f(HX_JOIN + 0.5)}, segs=6, z0=-0.01))',
        f'  | cut(cyl({f(RH)}, {f(HX_JOIN + 0.5)}, segs=6, z0={f(GAP - HX_JOIN - 0.5)}))',
        f'  | {g1.PLA3}'])


def base_script():
    x0, x1 = X_ZAM - m3.GH - m3.FLY_T - 4.0, XC[-1] + m3.X_WO + 6.0
    L_, xm = x1 - x0, (x0 + x1) / 2
    dow = [(xc + sx * m3.X_WC, sy * g1.DOWEL_Y) for xc in XC for sx in (-1, 1) for sy in (-1, 1)]
    walls = [(xc + sx * m3.X_WC, 0, (AX_Z + 5) / 2) for xc in XC for sx in (-1, 1)]
    at = ", ".join(f'({f(x)}, {f(y)}, {f(AX_Z - g1.DOWEL_D / 2 + 0.5)})' for x, y in dow)
    wl = ", ".join(f'({f(x)}, {f(y)}, {f(z)})' for x, y, z in walls)
    return "\n".join([
        f'_baza = box({f(L_)}, 80, 6, at=({f(xm)}, 0, 3)) | bevel(vertical, 6, segs=4)',
        f'_sciany = box({f(g1.WALL)}, {f(2 * g1.WY)}, {f(AX_Z - 5)}, at=[{wl}])',
        'podstawa = _baza | add(_sciany)',
        f'  | cut(cyl({f((g1.J + g1.CLR_J) / 2)}, {f(L_ + 10)}, segs=64, axis=x, at=({f(xm)}, 0, {f(AX_Z)})))',
        f'  | cut(cyl({f(g1.hole_press)}, {f(g1.DOWEL_D + 1)}, segs=32, at=[{at}]))',
        f'  | {g1.PLA1}'])


def block_script(i, xc):
    sc = m3.part_block_v()
    sc = re.sub(r"\b(_\w+)\b", lambda m: f"{m.group(1)}_m{i}", sc)
    sc = sc.replace("blok_V =", f"blok_V_m{i} =", 1)
    return sc + f"\n  | move({f(xc)}, 0, 0)"


def assembly(theta):
    s = ['units("mm")', base_script()]
    for i, xc in enumerate(XC):
        te = theta + PSI[i]
        py, pz, _, _ = g1.kin(te)
        a = 180 - te
        right, left = web_names(i)
        s.append(block_script(i, xc))
        s.append(web(right[0] + f"_m{i}", right[1], right[2]) + f'\n  | rot(0, 90, 0) | rot({f(a)}, 0, 0) | move({f(xc + m3.X_WEB_IN)}, 0, {f(AX_Z)})')
        s.append(web(left[0] + f"_m{i}", left[1], left[2]) + f'\n  | rot(0, -90, 0) | rot({f(-te)}, 0, 0) | move({f(xc - m3.X_WEB_IN)}, 0, {f(AX_Z)})')
        s.append(f'sworzen_korbowy_m{i} = cyl(2, {f(2 * m3.X_WEB_OUT)}, segs=32, axis=x, at=({f(xc)}, {f(py)}, {f(pz)})) | {STEEL}')
        s.append(f'kolki_m{i} = cyl(2, 16, segs=24, at=[' + ", ".join(
            f'({f(xc + sx * m3.X_WC)}, {f(sy * g1.DOWEL_Y)}, {f(AX_Z)})' for sx in (-1, 1) for sy in (-1, 1)) + f']) | {STEEL}')
        if i < N - 1:
            x_j = xc + m3.X_WEB_OUT + m3.J_LEN
            s.append(sleeve().replace("lacznik =", f"lacznik_m{i} =") +
                     f'\n  | rot(0, 90, 0) | rot({f(180 - theta)}, 0, 0) | move({f(x_j)}, 0, {f(AX_Z)})')
        for side, th in (("L", te + 45.0), ("P", 45.0 - te)):
            for sc in m3.bank_parts(side, th):
                s.append(mod(sc, i, xc))
            xo = -m3.XOFF if side == "L" else m3.XOFF
            for k, (x, base) in enumerate(((m3.VX, m3.CAM_BASE_ANG[side][0]), (-m3.VX, m3.CAM_BASE_ANG[side][1])), start=1):
                g = base + PSI[i] / 2.0 + CAM_SHIFT.get((side, i), 0.0) + theta / 2.0
                for sc in m3.valve_parts(side, theta, k, x, g):
                    s.append(mod(sc, i, xc))
                s.append(mod(m2.part_cam(f"krzywka_{side}{k}") +
                             f'\n  | rot(0, 0, {f(g)}) {MAPX} | move({f(xo + x)}, 0, {f(m3.Z_CAM)})', i, xc))
    # koniec +X: korbka; koniec -X: kolo zamachowe z zebnikiem, kolo rozrzadu, walek
    te = theta + PSI[-1]
    s.append(g1.part_arm() + f'\n  | rot(0, 90, 0) | rot({f(180 - te)}, 0, 0) | move({f(XC[-1] + m3.X_WEB_IN + g1.T_W + m3.J_LEN)}, 0, {f(AX_Z)})')
    a1 = -(theta + PSI[0])
    a2 = 180.0 / m3.Z2 + (theta + PSI[0]) / 2.0
    s.append(m2.part_flywheel() + f'\n  | rot(0, 0, {f(a1)}) {MAPX} | rot(90, 0, 0) | move({f(X_ZAM - m3.GH - m3.FLY_T)}, 0, {f(AX_Z)})')
    s.append(m2.part_cam_gear() + f'\n  | rot(0, 0, {f(a2)}) {MAPX} | rot(90, 0, 0) | move({f(X_ZAM - m3.GH + 0.5)}, 0, {f(m3.Z_CAM)})')
    xs = X_ZAM - m3.GH
    s.append(f'walek_rozrzadu = cyl({f(g1.J / 2 - 1)}, {f(X_END - xs)}, segs=48, axis=x, at=({f((xs + X_END) / 2)}, 0, {f(m3.Z_CAM)})) | {STEEL}')
    return "\n".join(s)


def print_parts():
    p = {
        'podstawa': 'units("mm")\n' + base_script(),
        'blok_V': 'units("mm")\n' + m3.part_block_v() + '\n  | align_z0(0)',
        'wal_prawa_korbka': 'units("mm")\n' + web('wal_prawa_korbka', 10.0, delta_hex(N - 1)),
        'wal_lewa_zamach': 'units("mm")\n' + web('wal_lewa_zamach', m3.HX_B, delta_hex(0)),
        **{f"{nm}": 'units("mm")\n' + web(nm, hl, dd)
           for i in range(N) for (nm, hl, dd) in web_names(i) if nm not in ("wal_prawa_korbka", "wal_lewa_zamach")},
        'lacznik': 'units("mm")\n' + sleeve(),
        'korbowod': 'units("mm")\n' + g1.part_rod(),
        'tlok': 'units("mm")\n' + g1.part_piston_local() + '\n  | rot(180, 0, 0) | align_z0(0)',
        'korbka': 'units("mm")\n' + g1.part_arm(),
        'kolo_zamachowe': 'units("mm")\n' + m2.part_flywheel(),
        'kolo_rozrzadu': 'units("mm")\n' + m2.part_cam_gear(),
        'krzywka': 'units("mm")\n' + m2.part_cam() + '\n  | align_z0(0)',
        'glowica': 'units("mm")\n' + m3.part_head_v(),
        'dzwignia': 'units("mm")\n' + m2.part_rocker() + '\n  | align_z0(0)',
        'zawor': 'units("mm")\n' + m2.part_valve(),
        'kolnierz': 'units("mm")\n' + m2.part_collar(),
    }
    return p


def main(out_dir=None):
    forma = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[2] / ".narzedzia/forma/package/bin/forma.mjs")
    out = Path(out_dir) if out_dir else (Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE.parent / "wyjscie")
    for d in ("stl", "skrypty", "podglad", "zlozenie"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for name, sc in {**print_parts(), **m2.coupons()}.items():
        (out / "skrypty" / f"{name}.forma").write_text(sc)
        log = g1.run(forma, sc, ["--scene", "--out", str(out / "stl" / f"{name}.stl")], out)
        print(f"--- {name}\n{log.strip()}")
    sc = assembly(60)
    (out / "skrypty" / "zlozenie_60st.forma").write_text(sc)
    print(g1.run(forma, sc, ["--scene", "--out", str(out / "zlozenie" / f"silnik_{_TYP.lower()}.glb")], out))


if __name__ == "__main__":
    main()
