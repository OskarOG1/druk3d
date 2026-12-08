"""Silnik v0.1 – jeden cylinder. Generator skryptow Forma-Pipe (forma-3d 0.4.5).

Uzycie (z katalogu glownego repo):  python3 projekty/silnik/model/generuj.py
Opcjonalnie: generuj.py <sciezka do forma.mjs> <katalog wyjsciowy>
Wszystkie wymiary w mm. Zmien parametry ponizej i uruchom ponownie.
"""
import math
import subprocess
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[3]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
from narzedzia.kontrakt import zaladuj_luzy  # noqa: E402

_LUZY = zaladuj_luzy()

# ---------------- PARAMETRY ----------------
AX_Z = 46.0                  # wysokosc osi walu nad stolem
R = 15.0                     # promien wykorbienia (skok 30)
L = 57.0                     # dlugosc korbowodu (osie), 1,9 x skok
BORE = 30.0                  # srednica cylindra
CLR_P = _LUZY["CLR_P"]       # luz srednicowy tloka w cylindrze (test 0,2/0,3/0,4)
PIN = 4.0                    # stalowe kolki 4 mm (ISO 8734 / DIN 6325)
CLR_PIN = _LUZY["CLR_PIN"]   # luz otworu, w ktorym kolek sie obraca (test 0,2/0,3/0,4)
PRESS = _LUZY["PRESS"]       # naddatek otworu na wcisk kolka (test -0,1/0,0)
J = 10.0                     # srednica czopa glownego walu
CLR_J = _LUZY["CLR_J"]       # luz czopa w lozysku
HEX = 8.0                    # szesciokat na koncu walu (rozstaw)
CLR_HEX = _LUZY["CLR_HEX"]   # luz szesciokata w korbce
T_W = 6.5          # grubosc ramienia walu
T_R = 6.0          # grubosc korbowodu
GAP = 0.5          # luz osiowy
WALL = 8.0         # grubosc scianek lozyskowych
WY = 20.0          # polowa szerokosci scianek (Y)
ARM = 22.0         # ramie korbki (os walu -> os raczki)
DOWEL_Y = 14.0     # polozenie kolkow ustalajacych 4x16
DOWEL_D = 8.5      # glebokosc otworu na kolek ustalajacy (w kazdej czesci)

# pochodne
X_WEB_IN = T_R / 2 + GAP                   # 3.5
X_WEB_OUT = X_WEB_IN + T_W                 # 10.0 -> sworzen korbowy 2 x 10 = 20 mm
X_WI = X_WEB_OUT + GAP                     # 10.5 wewn. sciana
X_WO = X_WI + WALL                         # 18.5 zewn. sciana
X_WC = (X_WI + X_WO) / 2
J_LEN = X_WO + 1.0 - X_WEB_OUT             # czop wystaje 1 mm za sciane
HEX_LEN = 10.0
P_H = 24.0                                 # wysokosc tloka
P_PIN = 12.0                               # os sworznia od dolu tloka
PIN_TDC = AX_Z + R + L
CROWN_TDC = PIN_TDC + P_H - P_PIN
DECK_Z = AX_Z + 23 + 2                     # 71: ramie walu siega 23 mm od osi
BORE_TOP = CROWN_TDC + 2
TOP = BORE_TOP + 4
WEB_LOBE = 8.0
WEB_CW = 20.0

hole_press = (PIN + PRESS) / 2
hole_run = (PIN + CLR_PIN) / 2


def f(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


def pts(p):
    return "[" + ", ".join(f"({f(x)}, {f(y)})" for x, y in p) + "]"


def hull(points):
    pts_ = sorted(set(points))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts_:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts_):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def circle(cx, cy, r, n=48, a0=0, a1=360):
    k = n if a1 - a0 >= 360 else n + 1
    return [(round(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), 4),
             round(cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), 4)) for i in range(k)]


WEB = hull(circle(0, 0, WEB_CW, 48, 90, 270) + circle(R, 0, WEB_LOBE))
ROD_SHANK = 7.0     # szerokosc trzonu korbowodu


def rod_outline(rb=6.5, rs=5.0, w=ROD_SHANK / 2, n=36):
    yb = math.sqrt(rb ** 2 - w ** 2)
    ys = math.sqrt(rs ** 2 - w ** 2)
    a_s0 = math.degrees(math.atan2(-ys, w))
    a_b0 = math.degrees(math.atan2(yb, -w))
    out = [(w, round(yb, 4))]
    out += circle(0, L, rs, n, a_s0, 180 - a_s0)
    out += [(-w, round(yb, 4))]
    out += circle(0, 0, rb, n, a_b0, 360 + 180 - a_b0)[:-1]
    return out


ROD = rod_outline()
ARMP = hull(circle(0, 0, 9.0) + circle(ARM, 0, 6.5))


def rect_to_circle(a, b, r, n=48):
    sq, ci = [], []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        m = max(abs(c) / a, abs(s) / b)
        sq.append((round(c / m, 4), round(s / m, 4)))
        ci.append((round(r * c, 4), round(s * r, 4)))
    return sq, ci


STEEL = 'mat("stal", color=(0.70, 0.72, 0.76), metallic=0.9, roughness=0.3)'
PLA1 = 'mat("pla_grafit", color=(0.22, 0.24, 0.27), roughness=0.6)'
PLA2 = 'mat("pla_czerwony", color=(0.78, 0.16, 0.14), roughness=0.5)'
PLA3 = 'mat("pla_srebrny", color=(0.80, 0.80, 0.78), roughness=0.45)'


# ---------------- CZESCI (orientacja do druku, lezy na z=0) ----------------
def part_crank_half(name, drive):
    s = [f'{name} = extrude2d({pts(WEB)}, 0, {f(T_W)})',
         f'  | add(cyl({f(J / 2)}, {f(J_LEN + 0.02)}, segs=48, z0={f(T_W - 0.02)}))']
    if drive:
        s.append(f'  | add(cyl({f(HEX / (2 * math.cos(math.pi / 6)))}, {f(HEX_LEN + 0.02)}, segs=6, z0={f(T_W + J_LEN - 0.02)}))')
    s.append(f'  | cut(cyl({f(hole_press)}, 40, segs=32, at=({f(R)}, 0, 0)))')
    s.append(f'  | {PLA2}')
    return "\n".join(s)


def part_rod():
    return "\n".join([
        f'korbowod = extrude2d({pts(ROD)}, 0, {f(T_R)})',
        f'  | cut(cyl({f(hole_run)}, 20, segs=32, at=[(0, 0, 0), (0, {f(L)}, 0)]))',
        f'  | {PLA3}'])


def part_piston_local():
    r = (BORE - CLR_P) / 2
    return "\n".join([
        f'tlok = cyl({f(r)}, {f(P_H)}, segs=96, z0=0)',
        f'  | cut(box({f(T_R + 1)}, 40, {f(P_PIN + 6.5 + 1)}, z0=-1))',
        f'  | cut(cyl({f(hole_press)}, 40, segs=32, axis=x, at=(0, 0, {f(P_PIN)})))',
        f'  | cut(pipe({f(r + 1)}, {f(r - 0.6)}, 1.0, z0={f(P_H - 3.0)}))',
        f'  | cut(pipe({f(r + 1)}, {f(r - 0.6)}, 1.0, z0={f(P_H - 5.5)}))',
        f'  | {PLA3}'])


def part_upper():
    sq, ci = rect_to_circle(X_WO, WY, BORE / 2 + 4)
    deck_top = DECK_Z + 4
    loft_top = deck_top + 10
    walls_h = DECK_Z + 0.5 - AX_Z
    win_lo, win_hi = loft_top + 1, CROWN_TDC - 4
    dowels = [(sx * X_WC, sy * DOWEL_Y) for sx in (-1, 1) for sy in (-1, 1)]
    # faza pod cylindrem: zamiast poziomej polki w sciankach (nawis przy druku do gory nogami)
    faza_h = 5.5
    faza_r0 = X_WI - 0.1
    return "\n".join([
        f'_sc = box({f(WALL)}, {f(2 * WY)}, {f(walls_h)}, at=[({f(X_WC)}, 0, {f(AX_Z + walls_h / 2)}), ({f(-X_WC)}, 0, {f(AX_Z + walls_h / 2)})])',
        f'_rura = loft([({f(DECK_Z)}, {pts(sq)}), ({f(deck_top)}, {pts(sq)}), ({f(loft_top)}, {pts(ci)}), ({f(TOP)}, {pts(ci)})], segs=96)',
        f'blok_cylindra = _sc | add(_rura)',
        f'  | cut(cyl({f(BORE / 2)}, {f(BORE_TOP - DECK_Z)}, segs=96, z0={f(DECK_Z + 0.005)}))',
        f'  | cut(cone({f(faza_r0)}, {f(BORE / 2)}, {f(faza_h + 0.01)}) | align_z0({f(DECK_Z - faza_h)}))',
        f'  | cut(box({f(18)}, 30, {f(win_hi - win_lo)}, at=(0, -15, {f((win_lo + win_hi) / 2)})))',
        f'  | cut(cyl({f((J + CLR_J) / 2)}, 60, segs=64, axis=x, at=(0, 0, {f(AX_Z)})))',
        f'  | cut(cyl({f(hole_press)}, {f(DOWEL_D + 1)}, segs=32, at=[' + ", ".join(
            f'({f(x)}, {f(y)}, {f(AX_Z + DOWEL_D / 2 - 0.5)})' for x, y in dowels) + ']))',
        f'  | {PLA1}'])


def part_arm():
    rh = (HEX + CLR_HEX) / (2 * math.cos(math.pi / 6))
    return "\n".join([
        f'korbka = extrude2d({pts(ARMP)}, 0, {f(HEX_LEN)})',
        f'  | cut(cyl({f(rh)}, 30, segs=6))',
        f'  | add(cyl(4.5, 25.02, segs=48, at=({f(ARM)}, 0, 0), z0={f(HEX_LEN - 0.02)}))',
        f'  | add(sphere(4.5) | move({f(ARM)}, 0, {f(HEX_LEN + 25)}))',
        f'  | {PLA2}'])


def lower_script():
    pos = [(sx * X_WC, sy * DOWEL_Y) for sx in (-1, 1) for sy in (-1, 1)]
    at = ", ".join(f'({f(x)}, {f(y)}, {f(AX_Z - DOWEL_D / 2 + 0.5)})' for x, y in pos)
    return "\n".join([
        f'_baza = box(74, 80, 6, at=(-13, 0, 3)) | bevel(vertical, 6, segs=4)',
        f'_sciany = box({f(WALL)}, {f(2 * WY)}, {f(AX_Z - 5)}, at=[({f(X_WC)}, 0, {f((AX_Z + 5) / 2)}), ({f(-X_WC)}, 0, {f((AX_Z + 5) / 2)})])',
        f'podstawa = _baza | add(_sciany)',
        f'  | cut(cyl({f((J + CLR_J) / 2)}, 60, segs=64, axis=x, at=(0, 0, {f(AX_Z)})))',
        f'  | cut(cyl({f(hole_press)}, {f(DOWEL_D + 1)}, segs=32, at=[{at}]))',
        f'  | {PLA1}'])


# ---------------- ZLOZENIE dla kata walu theta (0 = GMP) ----------------
def kin(theta):
    t = math.radians(theta)
    py, pz = R * math.sin(t), AX_Z + R * math.cos(t)
    pin_z = pz + math.sqrt(L ** 2 - py ** 2)
    phi = math.degrees(math.asin(py / L))
    return py, pz, pin_z, phi


def assembly(theta):
    py, pz, pin_z, phi = kin(theta)
    a = 180 - theta
    return "\n".join([
        'units("mm")',
        lower_script(),
        part_upper(),
        part_crank_half('wal_A', True) + f'\n  | rot(0, 90, 0) | rot({f(a)}, 0, 0) | move({f(X_WEB_IN)}, 0, {f(AX_Z)})',
        part_crank_half('wal_B', False) + f'\n  | rot(0, -90, 0) | rot({f(-theta)}, 0, 0) | move({f(-X_WEB_IN)}, 0, {f(AX_Z)})',
        part_rod() + f'\n  | rot(90, 0, 0) | rot(0, 0, 90) | move({f(-T_R / 2)}, 0, 0) | rot({f(phi)}, 0, 0) | move(0, {f(py)}, {f(pz)})',
        part_piston_local() + f'\n  | move(0, 0, {f(pin_z - P_PIN)})',
        part_arm() + f'\n  | rot(0, 90, 0) | rot({f(a)}, 0, 0) | move({f(X_WEB_IN + T_W + J_LEN)}, 0, {f(AX_Z)})',
        f'sworzen_korbowy = cyl(2, {f(2 * X_WEB_OUT)}, segs=32, axis=x, at=(0, {f(py)}, {f(pz)})) | {STEEL}',
        f'sworzen_tlokowy = cyl(2, 24, segs=32, axis=x, at=(0, 0, {f(pin_z)})) | {STEEL}',
        f'kolki = cyl(2, 16, segs=24, at=[' + ", ".join(
            f'({f(sx * X_WC)}, {f(sy * DOWEL_Y)}, {f(AX_Z)})' for sx in (-1, 1) for sy in (-1, 1)) + f']) | {STEEL}',
    ])


def print_parts():
    """Kazda czesc osobno, w orientacji do druku (bez podpor)."""
    flip = '\n  | rot(180, 0, 0) | align_z0(0)'
    return {
        'podstawa': 'units("mm")\n' + lower_script(),
        'blok_cylindra': 'units("mm")\n' + part_upper() + flip,
        'wal_polowa_napedowa': 'units("mm")\n' + part_crank_half('wal_A', True),
        'wal_polowa_wolna': 'units("mm")\n' + part_crank_half('wal_B', False),
        'korbowod': 'units("mm")\n' + part_rod(),
        'tlok': 'units("mm")\n' + part_piston_local() + flip,
        'korbka': 'units("mm")\n' + part_arm(),
    }


def coupons():
    out = {}
    s = ['units("mm")',
         f'pierscien = cyl({f(BORE / 2 + 4)}, 12, segs=96, z0=0) | cut(cyl({f(BORE / 2)}, 14, segs=96, z0=-1))'
         f' | cut(text3d("D30", height=4, depth=1.2) | rot(90, 0, 0) | move(0, {f(-(BORE / 2 + 4) + 0.6)}, 6))']
    for i, c in enumerate((0.2, 0.3, 0.4)):
        s.append(f'tlok_{int(c * 10)} = cyl({f((BORE - c) / 2)}, 10, segs=96, z0=0)'
                 f' | cut(text3d("{c:.1f}", height=8, depth=1.0) | move(0, 0, 9.5))'
                 f' | move({f(40 * (i + 1))}, 0, 0)')
    out['test_tlok_w_cylindrze'] = "\n".join(s)

    holes = [(PIN - 0.1, "-.1"), (PIN, "0"), (PIN + 0.2, ".2"), (PIN + 0.3, ".3"), (PIN + 0.4, ".4")]
    s = ['units("mm")', '_p = box(72, 18, 8, z0=0)']
    cuts = []
    for i, (d, lab) in enumerate(holes):
        x = -28 + 14 * i
        cuts.append(f'cut(cyl({f(d / 2)}, 12, segs=32, at=({f(x)}, -3, 4)))')
        cuts.append(f'cut(text3d("{lab}", height=4, depth=0.8) | move({f(x)}, 5, 7.6))')
    s.append('test_sworznie = _p | ' + " | ".join(cuts))
    out['test_sworznie_4mm'] = "\n".join(s)

    # otwory poziome: tak jak sworzen w tloku (tlok drukowany denkiem do stolu)
    s = ['units("mm")', '_p = box(72, 12, 12, z0=0)']
    cuts = []
    for i, (d, lab) in enumerate(holes):
        x = -28 + 14 * i
        cuts.append(f'cut(cyl({f(d / 2)}, 20, segs=32, axis=y, at=({f(x)}, 0, 6)))')
        cuts.append(f'cut(text3d("{lab}", height=4, depth=0.8) | move({f(x)}, 0, 11.6))')
    s.append('test_sworznie_poziome = _p | ' + " | ".join(cuts))
    out['test_sworznie_poziome_4mm'] = "\n".join(s)

    s = ['units("mm")', '_p = box(84, 22, 10, z0=0)']
    cuts = []
    for i, c in enumerate((0.2, 0.3, 0.4)):
        x = -33 + 13 * i
        cuts.append(f'cut(cyl({f((J + c) / 2)}, 14, segs=64, at=({f(x)}, -3, 5)))')
        cuts.append(f'cut(text3d("{c:.1f}", height=4, depth=0.8) | move({f(x)}, 7, 9.6))')
    for i, c in enumerate((0.1, 0.2, 0.3)):
        x = 7 + 13 * i
        rh = (HEX + c) / (2 * math.cos(math.pi / 6))
        cuts.append(f'cut(cyl({f(rh)}, 14, segs=6, at=({f(x)}, -3, 5)))')
        cuts.append(f'cut(text3d("{c:.1f}", height=4, depth=0.8) | move({f(x)}, 7, 9.6))')
    s.append('test_czop_i_szesciokat = _p | ' + " | ".join(cuts))
    s.append(f'trzpien = cyl({f(J / 2)}, 15, segs=48, z0=0)'
             f' | add(cyl({f(HEX / (2 * math.cos(math.pi / 6)))}, 10.02, segs=6, z0=14.98)) | move(0, 30, 0)')
    out['test_czop_i_szesciokat'] = "\n".join(s)
    return out


def run(forma, script, args, cwd):
    p = subprocess.run(["node", forma, "eval", "--strict", *args], input=script, text=True,
                       capture_output=True, cwd=cwd)
    if p.returncode != 0 or "WT=ok" not in p.stdout:
        print(script[:3000])
        print(p.stdout, p.stderr)
        raise SystemExit(f"blad forma: {args}")
    return p.stdout


if __name__ == "__main__":
    tu = Path(__file__).resolve().parent
    forma = sys.argv[1] if len(sys.argv) > 1 else str(tu.parents[2] / ".narzedzia/forma/package/bin/forma.mjs")
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else tu.parent / "wyjscie"
    for d in ("stl", "skrypty", "podglad", "zlozenie"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for name, sc in {**print_parts(), **coupons()}.items():
        (out / "skrypty" / f"{name}.forma").write_text(sc)
        log = run(forma, sc, ["--scene", "--out", str(out / "stl" / f"{name}.stl")], out)
        print(f"--- {name}\n{log.strip()}")
    sc = assembly(60)
    (out / "skrypty" / "zlozenie_60st.forma").write_text(sc)
    print(run(forma, sc, ["--scene", "--out", str(out / "zlozenie" / "silnik_v01.glb"),
                          ], out))
