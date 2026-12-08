"""Silnik v0.3 - V2 90 st. (klasyczny uklad V, OHV, jeden walek w V). Generator skryptow Forma-Pipe.

Uzycie (z katalogu glownego repo):  python3 projekty/silnik-v03/model/generuj.py
Baza: v0.2 (cylinder, glowica, zawory, dzwignie) - kazdy bank to bank z v0.2 obrocony wokol osi walu o 45 st.
Bank L pochyla sie w -Y (obrot +45 st. wokol X). Bank P = lustro Y banku L, przesuniete w X o +3,25 (L o -3,25).
Konwencja: theta = kat korby od pionu (jak v0.1); wal obraca sie o -theta wokol +X.
Kat lokalny banku: L: theta+45 (GMP L przy theta=-45), P (lustro): 45-theta (GMP P przy theta=+45).
Cylindry sa przesuniete w X o szerokosc korbowodu, bo dwa korbowody siedza obok siebie na jednym czopie.
"""
import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_s2 = importlib.util.spec_from_file_location("generuj_v02", HERE.parents[1] / "silnik-v02" / "model" / "generuj.py")
m2 = importlib.util.module_from_spec(_s2)
_s2.loader.exec_module(m2)
g1 = m2.g1
f, pts = g1.f, g1.pts

# ---------------- PARAMETRY v0.3 (nadpisuja v0.1 / v0.2) ----------------
XOFF = 3.25                      # przesuniecie bankow w X (+-)
X_WEB_IN, X_WEB_OUT = 6.5, 13.0  # dwa korbowody po 6 mm + luzy miedzy policzkami
X_WI, X_WO, X_WC = 13.5, 21.5, 17.5
J_LEN = X_WO + 1.0 - X_WEB_OUT
for mod in (g1, m2):
    for k, v in dict(X_WEB_IN=X_WEB_IN, X_WEB_OUT=X_WEB_OUT, X_WI=X_WI, X_WO=X_WO, X_WC=X_WC, J_LEN=J_LEN).items():
        setattr(mod, k, v)
m2.Z1, m2.Z2, m2.M = 22, 44, 1.5
Z1, Z2, M = m2.Z1, m2.Z2, m2.M
CD = M * (Z1 + Z2) / 2 + m2.BACKLASH          # 49,8 : os walu - os walka (pionowo, na dwusiecznej V)
OFFS = CD * math.sin(math.radians(45))         # 35,22 : przesuniecie popychacza od osi cylindra
CAMH = CD * math.cos(math.radians(45))         # 35,22 : wysokosc osi walka nad osia walu liczona wzdluz osi cylindra
m2.YC = OFFS
m2.PUSH_L = m2.Z_UNDER - (g1.AX_Z + CAMH + m2.CAM_BASE)
m2.X_FLY0 = -(26.25 + 1.0)   # poza rura bloku (r=23 przesunieta o 3,25)
m2.HX_B = 23.0
m2.FLY_R = 35.0
AX_Z, WY, J, CLR_J, PRESS = g1.AX_Z, g1.WY, g1.J, g1.CLR_J, g1.PRESS
RTOP, TOP2, DECK_Z = m2.RTOP, m2.TOP2, g1.DECK_Z
VX, GH, FLY_T, HX_B, X_FLY0 = m2.VX, m2.GH, m2.FLY_T, m2.HX_B, m2.X_FLY0
STEEL = g1.STEEL
Z_CAM = AX_Z + CD
# fazy krzywek (kat globalny plaszczyzny YZ od +Y do +Z) = BASE + theta/2; oś popychacza: L 135, P 45 st.
CAM_BASE_ANG = {"L": (112.5, 202.5), "P": (-22.5, 67.5)}   # (ssacy, wydechowy)
DIR = {"L": 135.0, "P": 45.0}
RIB_Z = (110.0, 116.0)

MAPX = m2.MAPX


def tr(a):
    """obrot o a st. wokol osi walu (y=0, z=AX_Z)."""
    return f"| move(0, 0, {f(-AX_Z)}) | rot({f(a)}, 0, 0) | move(0, 0, {f(AX_Z)})"


def place(side, expr):
    """bank z ukladu 'pionowego' (jak v0.2) do ukladu globalnego."""
    if side == "L":
        return f"{expr}\n  {tr(45)} | move({f(-XOFF)}, 0, 0)"
    return f"{expr}\n  {tr(45)} | scale(1, -1, 1) | move({f(XOFF)}, 0, 0)"


# ---------------- BLOK V ----------------
def part_block_v():
    xb = X_WO - XOFF
    sq, ci = g1.rect_to_circle(xb, WY, RTOP)
    deck_top = DECK_Z + 4
    loft_top = deck_top + 12
    win_lo, win_hi = loft_top + 1, g1.CROWN_TDC - 4
    faza_h, faza_r0 = 5.5, X_WI - 0.1
    dow = [(sx * X_WC, sy * g1.DOWEL_Y) for sx in (-1, 1) for sy in (-1, 1)]
    zr = (RIB_Z[0] + RIB_Z[1]) / 2
    s = [
        f'_rura = loft([({f(DECK_Z)}, {pts(sq)}), ({f(deck_top)}, {pts(sq)}), ({f(loft_top)}, {pts(ci)}), ({f(TOP2)}, {pts(ci)})], segs=96)',
        f'_rib = box(22, 26, {f(RIB_Z[1] - RIB_Z[0])}, at=(0, 27, {f(zr)}))',
        '_bank = _rura | add(_rib)',
        f'  | cut(cyl(2.15, 20, segs=32, at=[({f(VX)}, {f(OFFS)}, {f(zr)}), ({f(-VX)}, {f(OFFS)}, {f(zr)})]))',
        '_nar = _bank\n  ' + tr(45) + f' | move({f(-XOFF)}, 0, 0)',
        '_nap = _bank\n  ' + tr(45) + f' | scale(1, -1, 1) | move({f(XOFF)}, 0, 0)',
        f'_sciany = box({f(g1.WALL)}, {f(2 * WY)}, {f(Z_CAM + 10 - AX_Z)}, at=[({f(X_WC)}, 0, {f(AX_Z + (Z_CAM + 10 - AX_Z) / 2)}), ({f(-X_WC)}, 0, {f(AX_Z + (Z_CAM + 10 - AX_Z) / 2)})])',
        f'_bore = cyl({f(g1.BORE / 2)}, {f(TOP2 + 1 - DECK_Z)}, segs=96, z0={f(DECK_Z + 0.005)})'
        f' | add(cone({f(faza_r0)}, {f(g1.BORE / 2)}, {f(faza_h + 0.01)}) | align_z0({f(DECK_Z - faza_h)}))'
        f' | add(box(18, 30, {f(win_hi - win_lo)}, at=(0, -15, {f((win_lo + win_hi) / 2)})))'
        f' | add(cyl({f(g1.hole_press)}, 9, segs=32, at=[({f(RTOP - 4)}, 0, {f(TOP2 - 4)}), ({f(-RTOP + 4)}, 0, {f(TOP2 - 4)})]))',
        '_borL = _bore\n  ' + tr(45) + f' | move({f(-XOFF)}, 0, 0)',
        '_borP = _bore\n  ' + tr(45) + f' | scale(1, -1, 1) | move({f(XOFF)}, 0, 0)',
        'blok_V = _nar | add(_nap) | add(_sciany)',
        '  | cut(_borL) | cut(_borP)',
        f'  | cut(cyl({f((J + CLR_J) / 2)}, 60, segs=64, axis=x, at=(0, 0, {f(AX_Z)})))',
        f'  | cut(cyl({f((J + CLR_J) / 2)}, 60, segs=64, axis=x, at=(0, 0, {f(Z_CAM)})))',
        f'  | cut(cyl({f(g1.hole_press)}, {f(g1.DOWEL_D + 1)}, segs=32, at=[' + ", ".join(
            f'({f(x)}, {f(y)}, {f(AX_Z + g1.DOWEL_D / 2 - 0.5)})' for x, y in dow) + ']))',
        f'  | {g1.PLA1}']
    return "\n".join(s)


def part_head_v():
    outline = g1.hull(g1.circle(0, 0, RTOP, 64) + [(-17.0, 23.0), (17.0, 23.0), (-11.0, 44.0), (11.0, 44.0)])
    posts = [(-15.0, 4.0), (0.0, 4.0), (15.0, 4.0)]
    zp = m2.Z_PIV - TOP2
    s = [f'glowica = extrude2d({pts(outline)}, 0, {f(m2.HEAD_T)})']
    for px, w in posts:
        s.append(f'  | add(box({f(w)}, 10, {f(zp + 4.5)}, at=({f(px)}, 18, {f((zp + 4.5) / 2)})))')
    s += [f'  | cut(cyl(2.15, 40, segs=32, at=[({f(VX)}, 0, 0), ({f(-VX)}, 0, 0), ({f(VX)}, {f(OFFS)}, 0), ({f(-VX)}, {f(OFFS)}, 0)]))',
          f'  | cut(cyl({f(g1.hole_press)}, 9, segs=32, at=[({f(RTOP - 4)}, 0, 4), ({f(-RTOP + 4)}, 0, 4)]))',
          f'  | cut(cyl(2.15, 40, segs=32, axis=x, at=(0, {f(OFFS / 2)}, {f(zp)})))',
          f'  | {g1.PLA1}']
    return "\n".join(s)


# ---------------- ZLOZENIE ----------------
def bank_parts(side, th):
    """czesci jednego banku; th = kat korby lokalny banku (v0.2)."""
    py, pz, pin_z, phi = g1.kin(th)
    s = []
    s.append(place(side, f'korbowod_{side} = ' + g1.part_rod().split(' = ', 1)[1] +
                   f'\n  | rot(90, 0, 0) | rot(0, 0, 90) | move({f(-g1.T_R / 2)}, 0, 0) | rot({f(phi)}, 0, 0) | move(0, {f(py)}, {f(pz)})'))
    s.append(place(side, f'tlok_{side} = ' + g1.part_piston_local().split(' = ', 1)[1] +
                   f'\n  | move(0, 0, {f(pin_z - g1.P_PIN)})'))
    s.append(place(side, f'sworzen_tlokowy_{side} = cyl(2, 24, segs=32, axis=x, at=(0, 0, {f(pin_z)})) | {STEEL}'))
    s.append(place(side, m2.part_head().replace("glowica =", f"glowica_{side} =") if False else
                   part_head_v().replace("glowica =", f"glowica_{side} =") + f'\n  | move(0, 0, {f(TOP2)})'))
    s.append(place(side, f'kolki_glowicy_{side} = cyl(2, 16, segs=24, at=[({f(RTOP - 4)}, 0, {f(TOP2)}), ({f(-RTOP + 4)}, 0, {f(TOP2)})]) | {STEEL}'))
    s.append(place(side, f'os_dzwigni_{side} = cyl(2, 34, segs=32, axis=x, at=(0, {f(OFFS / 2)}, {f(m2.Z_PIV)})) | {STEEL}'))
    return s


def valve_parts(side, theta, k, x, g):
    """k = 1 ssacy / 2 wydechowy; g = kat krzywki (globalny)."""
    lift = max(m2.cam_lift(g - DIR[side] + 90.0), 0.0)
    psi, drop = m2.rocker_solve(lift)
    zc = TOP2 - drop
    t = f"{side}{k}"
    s = []
    s.append(place(side, f'pretow_{t} = cyl(2, {f(m2.PUSH_L)}, segs=32, at=({f(x)}, {f(OFFS)}, {f(AX_Z + CAMH + m2.CAM_BASE + lift + m2.PUSH_L / 2)})) | {STEEL}'))
    s.append(place(side, m2.part_rocker().replace("dzwignia =", f"dzwignia_{t} =") +
                   f'\n  {MAPX} | rot({f(psi)}, 0, 0) | move({f(x)}, {f(OFFS / 2)}, {f(m2.Z_PIV)})'))
    s.append(place(side, m2.part_valve().replace("zawor =", f"zawor_{t} =") + f'\n  | move({f(x)}, 0, {f(zc - m2.VD_T)})'))
    s.append(place(side, f'trzonek_{t} = cyl(2, {f(m2.STEM_L)}, segs=32, at=({f(x)}, 0, {f(zc - m2.VD_T + m2.STEM_L / 2)})) | {STEEL}'))
    s.append(place(side, m2.part_collar().replace("kolnierz =", f"kolnierz_{t} =") +
                   f'\n  | move({f(x)}, 0, {f(zc - m2.VD_T + m2.STEM_L - m2.COL_T)})'))
    sl = zc - m2.VD_T + m2.STEM_L - m2.COL_T - m2.HEAD_TOP
    s.append(place(side, f'sprezyna_{t} = pipe(3.5, 2.9, {f(sl)}, at=({f(x)}, 0, {f(m2.HEAD_TOP)}), z0={f(m2.HEAD_TOP)}) | {STEEL}'))
    return s


def assembly(theta):
    py, pz, pin_z, phi = g1.kin(theta)
    a = 180 - theta
    a1 = -theta                       # kat zebnika wzgledem +Y (oś zebatek pionowa po obrocie o 90 st.)
    a2 = 180.0 / Z2 + theta / 2.0
    s = ['units("mm")', g1.lower_script(), part_block_v(),
         g1.part_crank_half('wal_A', True) + f'\n  | rot(0, 90, 0) | rot({f(a)}, 0, 0) | move({f(X_WEB_IN)}, 0, {f(AX_Z)})',
         m2.part_crank_B() + f'\n  | rot(0, -90, 0) | rot({f(-theta)}, 0, 0) | move({f(-X_WEB_IN)}, 0, {f(AX_Z)})',
         g1.part_arm() + f'\n  | rot(0, 90, 0) | rot({f(a)}, 0, 0) | move({f(X_WEB_IN + g1.T_W + J_LEN)}, 0, {f(AX_Z)})',
         f'sworzen_korbowy = cyl(2, {f(2 * X_WEB_OUT)}, segs=32, axis=x, at=(0, {f(py)}, {f(pz)})) | {STEEL}',
         'kolki = cyl(2, 16, segs=24, at=[' + ", ".join(
             f'({f(sx * X_WC)}, {f(sy * g1.DOWEL_Y)}, {f(AX_Z)})' for sx in (-1, 1) for sy in (-1, 1)) + f']) | {STEEL}',
         m2.part_flywheel() + f'\n  | rot(0, 0, {f(a1)}) {MAPX} | rot(90, 0, 0) | move({f(X_FLY0 - GH - FLY_T)}, 0, {f(AX_Z)})',
         m2.part_cam_gear() + f'\n  | rot(0, 0, {f(a2)}) {MAPX} | rot(90, 0, 0) | move({f(X_FLY0 - GH + 0.5)}, 0, {f(Z_CAM)})',
         f'walek_rozrzadu = cyl({f(J / 2 - 1)}, {f(X_WO + 1.0 - (X_FLY0 - GH))}, segs=48, axis=x, at=({f((X_FLY0 - GH + X_WO + 1.0) / 2)}, 0, {f(Z_CAM)})) | {STEEL}']
    for side, th in (("L", theta + 45.0), ("P", 45.0 - theta)):
        s += bank_parts(side, th)
        xo = -XOFF if side == "L" else XOFF
        for k, (x, base) in enumerate(((VX, CAM_BASE_ANG[side][0]), (-VX, CAM_BASE_ANG[side][1])), start=1):
            g = base + theta / 2.0
            s += valve_parts(side, theta, k, x, g)
            s.append(m2.part_cam(f"krzywka_{side}{k}") +
                     f'\n  | rot(0, 0, {f(g)}) {MAPX} | move({f(xo + x)}, 0, {f(Z_CAM)})')
    return "\n".join(s)


def print_parts():
    p = {
        'podstawa': 'units("mm")\n' + g1.lower_script(),
        'blok_V': 'units("mm")\n' + part_block_v() + f'\n  | align_z0(0)',
        'wal_polowa_napedowa': 'units("mm")\n' + g1.part_crank_half('wal_A', True),
        'wal_polowa_wolna': 'units("mm")\n' + m2.part_crank_B(),
        'korbowod': 'units("mm")\n' + g1.part_rod(),
        'tlok': 'units("mm")\n' + g1.part_piston_local() + '\n  | rot(180, 0, 0) | align_z0(0)',
        'korbka': 'units("mm")\n' + g1.part_arm(),
        'kolo_zamachowe': 'units("mm")\n' + m2.part_flywheel(),
        'kolo_rozrzadu': 'units("mm")\n' + m2.part_cam_gear(),
        'krzywka': 'units("mm")\n' + m2.part_cam() + '\n  | align_z0(0)',
        'glowica': 'units("mm")\n' + part_head_v(),
        'dzwignia': 'units("mm")\n' + m2.part_rocker() + '\n  | align_z0(0)',
        'zawor': 'units("mm")\n' + m2.part_valve(),
        'kolnierz': 'units("mm")\n' + m2.part_collar(),
    }
    return p


if __name__ == "__main__":
    forma = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[3] / ".narzedzia/forma/package/bin/forma.mjs")
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE.parent / "wyjscie"
    for d in ("stl", "skrypty", "podglad", "zlozenie"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for name, sc in {**print_parts(), **m2.coupons()}.items():
        (out / "skrypty" / f"{name}.forma").write_text(sc)
        log = g1.run(forma, sc, ["--scene", "--out", str(out / "stl" / f"{name}.stl")], out)
        print(f"--- {name}\n{log.strip()}")
    sc = assembly(60)
    (out / "skrypty" / "zlozenie_60st.forma").write_text(sc)
    print(g1.run(forma, sc, ["--scene", "--out", str(out / "zlozenie" / "silnik_v03.glb")], out))
