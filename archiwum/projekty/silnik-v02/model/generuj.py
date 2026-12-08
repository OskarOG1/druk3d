"""Silnik v0.2 - 1 cylinder + kolo zamachowe, glowica z 2 zaworami, rozrzad OHV (drazki popychaczy).
Generator skryptow Forma-Pipe (forma-3d 0.4.5). Baza: projekty/silnik/model/generuj.py (v0.1).

Uzycie (z katalogu glownego repo):  python3 projekty/silnik-v02/model/generuj.py
Wszystkie wymiary w mm. Wartosci oznaczone w 1_opis.md jako [zalozenie] potwierdza dopiero wydruk.
Konwencja walu: kat theta = kat korby od GMP (jak w v0.1); wal obraca sie o -theta wokol +X.
Czesci obrotowe buduje sie w osi lokalnej Z i mapuje MAPX: lokalne Z->X, X->Y, Y->Z.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_REPO_ROOT = HERE.parents[3]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
from narzedzia.kontrakt import zaladuj_luzy  # noqa: E402

_LUZY = zaladuj_luzy()
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("generuj_v01", HERE.parents[1] / "silnik" / "model" / "generuj.py")
g1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g1)
AX_Z = g1.AX_Z
R = g1.R
L = g1.L
BORE = g1.BORE
CLR_P = g1.CLR_P
PIN = g1.PIN
CLR_PIN = g1.CLR_PIN
PRESS = g1.PRESS
J = g1.J
CLR_J = g1.CLR_J
HEX = g1.HEX
CLR_HEX = g1.CLR_HEX
WALL = g1.WALL
WY = g1.WY
X_WEB_IN = g1.X_WEB_IN
X_WEB_OUT = g1.X_WEB_OUT
X_WI = g1.X_WI
X_WO = g1.X_WO
X_WC = g1.X_WC
J_LEN = g1.J_LEN
HEX_LEN = g1.HEX_LEN
P_PIN = g1.P_PIN
CROWN_TDC = g1.CROWN_TDC
DECK_Z = g1.DECK_Z
DOWEL_Y = g1.DOWEL_Y
DOWEL_D = g1.DOWEL_D
T_W = g1.T_W
hole_press = g1.hole_press
hole_run = g1.hole_run
f = g1.f
pts = g1.pts
circle = g1.circle
hull = g1.hull
kin = g1.kin
STEEL = g1.STEEL
PLA1 = g1.PLA1
PLA2 = g1.PLA2
PLA3 = g1.PLA3

# ---------------- PARAMETRY v0.2 ----------------
TOP2 = 140.0          # gora bloku (otwarta), na niej glowica
RTOP = BORE / 2 + 8   # promien rury bloku u gory (sciana 8 mm pod kolki glowicy)
HX_B = 19.0           # dlugosc szesciokata na wale (zebnik + kolo zamachowe)
X_FLY0 = -(X_WO + 1.0 + 1.0)   # -20.5 : poczatek zebnika od strony bloku (porownaj J_LEN)
GH = 8.0              # grubosc kol zebatych
M = 1.5               # modul
Z1, Z2 = 16, 32
BACKLASH = _LUZY["BACKLASH"]  # [zalozenie] luz miedzyzebny (przesuniecie osi)
YC = M * (Z1 + Z2) / 2 + BACKLASH   # 36,3 : os wałka rozrzadu (y)
FLY_R, FLY_T = 30.0, 10.0           # kolo zamachowe
C1 = 30.0             # faza zebnika wzgledem szesciokata (z geometrii, patrz docstring)
CAM_BASE, CAM_LIFT, CAM_HALF = 8.0, 4.0, 50.0   # krzywka: R podst., wznios, polowa kata (st. wałka)
CAM_W = 5.0
VX = 7.0              # polozenie zaworow/popychaczy w X (+-)
HEAD_T = 10.0         # grubosc plyty glowicy
HEAD_TOP = TOP2 + HEAD_T
VD_R, VD_T = 5.0, 1.5 # talerzyk zaworu
STEM_L = 24.0
COL_T, COL_R = 3.0, 4.5   # kolnierz na trzonku
Z_UNDER = TOP2 + 22.5     # 162,5 : spod dzwigni (zawor zamkniety)
ROCK_H, ROCK_L = 6.0, 24.0
Z_PIV = Z_UNDER + ROCK_H / 2   # 165,5
PUSH_L = Z_UNDER - (AX_Z + CAM_BASE)   # 108,5
UP_X0, UP_X1 = 10.0, 17.0     # slupy wspornika
UP_Y0, UP_Y1 = YC - 8.0, YC + 8.0
BR1 = (66.0, 72.0)    # dolny mostek (prowadzenie popychaczy)
BR2 = (HEAD_TOP - 2.0, HEAD_TOP + 4.0)    # gorny mostek
DOW2 = 12.0           # kolki 4x12 slupow
BASE_X, BASE_Y, BASE_L, BASE_W = -13.0, 13.0, 74.0, 106.0

MAPX = "| rot(0, 90, 0) | rot(90, 0, 0)"
RH = (HEX + CLR_HEX) / (2 * math.cos(math.pi / 6))


def cylz(r, h, x, y, zc, axis="z", segs=48):
    ax = "" if axis == "z" else f", axis={axis}"
    return f"cyl({f(r)}, {f(h)}, segs={segs}{ax}, at=({f(x)}, {f(y)}, {f(zc)}))"


# ---------------- BLOK I PODSTAWA ----------------
def part_block():
    sq, ci = g1.rect_to_circle(X_WO, WY, RTOP)
    deck_top = DECK_Z + 4
    loft_top = deck_top + 12
    walls_h = DECK_Z + 0.5 - AX_Z
    win_lo, win_hi = loft_top + 1, CROWN_TDC - 4
    dowels = [(sx * X_WC, sy * DOWEL_Y) for sx in (-1, 1) for sy in (-1, 1)]
    faza_h, faza_r0 = 5.5, X_WI - 0.1
    return "\n".join([
        f'_sc = box({f(WALL)}, {f(2 * WY)}, {f(walls_h)}, at=[({f(X_WC)}, 0, {f(AX_Z + walls_h / 2)}), ({f(-X_WC)}, 0, {f(AX_Z + walls_h / 2)})])',
        f'_rura = loft([({f(DECK_Z)}, {pts(sq)}), ({f(deck_top)}, {pts(sq)}), ({f(loft_top)}, {pts(ci)}), ({f(TOP2)}, {pts(ci)})], segs=96)',
        'blok_cylindra = _sc | add(_rura)',
        f'  | cut(cyl({f(BORE / 2)}, {f(TOP2 + 1 - DECK_Z)}, segs=96, z0={f(DECK_Z + 0.005)}))',
        f'  | cut(cone({f(faza_r0)}, {f(BORE / 2)}, {f(faza_h + 0.01)}) | align_z0({f(DECK_Z - faza_h)}))',
        f'  | cut(box(18, 30, {f(win_hi - win_lo)}, at=(0, -15, {f((win_lo + win_hi) / 2)})))',
        f'  | cut(cyl({f((J + CLR_J) / 2)}, 60, segs=64, axis=x, at=(0, 0, {f(AX_Z)})))',
        f'  | cut(cyl({f(hole_press)}, {f(DOWEL_D + 1)}, segs=32, at=[' + ", ".join(
            f'({f(x)}, {f(y)}, {f(AX_Z + DOWEL_D / 2 - 0.5)})' for x, y in dowels) + ']))',
        f'  | cut(cyl({f(hole_press)}, 9, segs=32, at=[({f(RTOP - 4)}, 0, {f(TOP2 - 4)}), ({f(-RTOP + 4)}, 0, {f(TOP2 - 4)})]))',
        f'  | {PLA1}'])


def part_base():
    pos = [(sx * X_WC, sy * DOWEL_Y) for sx in (-1, 1) for sy in (-1, 1)]
    at = ", ".join(f'({f(x)}, {f(y)}, {f(AX_Z - DOWEL_D / 2 + 0.5)})' for x, y in pos)
    up = [(sx * (UP_X0 + UP_X1) / 2, y) for sx in (-1, 1) for y in (UP_Y0 + 3, UP_Y1 - 3)]
    at2 = ", ".join(f'({f(x)}, {f(y)}, 3.25)' for x, y in up)
    return "\n".join([
        f'_baza = box({f(BASE_L)}, {f(BASE_W)}, 6, at=({f(BASE_X)}, {f(BASE_Y)}, 3)) | bevel(vertical, 6, segs=4)',
        f'_sciany = box({f(WALL)}, {f(2 * WY)}, {f(AX_Z - 5)}, at=[({f(X_WC)}, 0, {f((AX_Z + 5) / 2)}), ({f(-X_WC)}, 0, {f((AX_Z + 5) / 2)})])',
        'podstawa = _baza | add(_sciany)',
        f'  | cut(cyl({f((J + CLR_J) / 2)}, 60, segs=64, axis=x, at=(0, 0, {f(AX_Z)})))',
        f'  | cut(cyl({f(hole_press)}, {f(DOWEL_D + 1)}, segs=32, at=[{at}]))',
        f'  | cut(cyl({f(hole_press)}, 5.5, segs=32, at=[{at2}]))',
        f'  | {PLA1}'])


# ---------------- WAL, ZEBATKI, KOLO ZAMACHOWE ----------------
def part_crank_B():
    """wolna polowa walu z szesciokatem HX_B (kolo zamachowe + zebnik)."""
    s = [f'wal_B = extrude2d({pts(g1.WEB)}, 0, {f(T_W)})',
         f'  | add(cyl({f(J / 2)}, {f(J_LEN + 0.02)}, segs=48, z0={f(T_W - 0.02)}))',
         f'  | add(cyl({f(HEX / (2 * math.cos(math.pi / 6)))}, {f(HX_B + 0.02)}, segs=6, z0={f(T_W + J_LEN - 0.02)}))',
         f'  | cut(cyl({f(hole_press)}, 40, segs=32, at=({f(R)}, 0, 0)))',
         f'  | {PLA2}']
    return "\n".join(s)


def part_flywheel():
    return "\n".join([
        f'kolo_zamachowe = cyl({f(FLY_R)}, {f(FLY_T)}, segs=96, z0=0)',
        f'  | add(gear({Z1}, module={f(M)}, h={f(GH + 0.02)}, z0={f(FLY_T - 0.02)}))',
        f'  | cut(cyl({f(RH)}, 40, segs=6))',
        f'  | {PLA3}'])


def part_cam_gear():
    return "\n".join([
        f'kolo_rozrzadu = gear({Z2}, module={f(M)}, h={f(GH - 0.5)}, z0=0)',
        f'  | cut(cyl({f((J - 2 + PRESS) / 2)}, 40, segs=48))',
        f'  | {PLA3}'])


def cam_profile(n=180):
    out = []
    for i in range(n):
        a = 360.0 * i / n
        d = (a + 180) % 360 - 180
        r = CAM_BASE + (CAM_LIFT * (1 + math.cos(math.pi * d / CAM_HALF)) / 2 if abs(d) < CAM_HALF else 0)
        out.append((round(r * math.cos(math.radians(a)), 4), round(r * math.sin(math.radians(a)), 4)))
    return out


CAM = cam_profile()


def cam_lift(gamma):
    """Wznios popychacza [mm] dla krzywki obroconej o gamma (st.): najwyzszy punkt w pasie |y|<2."""
    best = 0.0
    for x, y in CAM:
        c, s = math.cos(math.radians(gamma)), math.sin(math.radians(gamma))
        xr, yr = x * c - y * s, x * s + y * c
        if abs(xr) < 2.2:
            best = max(best, yr)
    return best - CAM_BASE


def part_cam(name="krzywka"):
    return "\n".join([
        f'{name} = extrude2d({pts(CAM)}, {f(-CAM_W / 2)}, {f(CAM_W / 2)})',
        f'  | cut(cyl({f((J - 2 + PRESS) / 2)}, 40, segs=48))',
        f'  | {PLA2}'])


# ---------------- GLOWICA I ROZRZAD ----------------
def part_head():
    outline = hull(circle(0, 0, RTOP, 64) + [(-17.0, 23.0), (17.0, 23.0)])
    posts = [(-15.0, 4.0), (0.0, 4.0), (15.0, 4.0)]
    zp = Z_PIV - TOP2
    s = [f'glowica = extrude2d({pts(outline)}, 0, {f(HEAD_T)})']
    for px, w in posts:
        s.append(f'  | add(box({f(w)}, 10, {f(zp + 4.5)}, at=({f(px)}, 18, {f((zp + 4.5) / 2)})))')
    s += [f'  | cut(cyl(2.15, 40, segs=32, at=[({f(VX)}, 0, 0), ({f(-VX)}, 0, 0)]))',
          f'  | cut(cyl({f(hole_press)}, 9, segs=32, at=[({f(RTOP - 4)}, 0, 4), ({f(-RTOP + 4)}, 0, 4)]))',
          f'  | cut(cyl(2.15, 40, segs=32, axis=x, at=(0, {f(YC / 2)}, {f(zp)})))',
          f'  | {PLA1}']
    return "\n".join(s)


def part_rocker():
    return "\n".join([
        f'dzwignia = box({f(2 * ROCK_L)}, {f(ROCK_H)}, {f(CAM_W + 1)}, at=(0, 0, 0))'
        f' | cut(cyl(2.15, 20, segs=32, at=(0, 0, 0)))'
        f' | bevel(vertical, 1.5, segs=3)'
        f' | {PLA2}'])


def part_frame():
    zt = BR2[1]
    up = [(UP_X0, UP_X1), (-UP_X1, -UP_X0)]
    boxes = ", ".join(
        f'({f((a + b) / 2)}, {f(YC)}, {f(6 + (zt - 6) / 2)})' for a, b in up)
    dow = ", ".join(f'({f((a + b) / 2)}, {f(y)}, 9.5)' for a, b in up for y in (UP_Y0 + 3, UP_Y1 - 3))
    return "\n".join([
        f'wspornik_rozrzadu = box({f(UP_X1 - UP_X0)}, {f(UP_Y1 - UP_Y0)}, {f(zt - 6)}, at=[{boxes}])',
        f'  | add(box({f(2 * UP_X0 + 0.04)}, {f(UP_Y1 - UP_Y0)}, {f(BR1[1] - BR1[0])}, at=(0, {f(YC)}, {f((BR1[0] + BR1[1]) / 2)})))',
        f'  | add(box({f(2 * UP_X0 + 0.04)}, {f(UP_Y1 - UP_Y0)}, {f(BR2[1] - BR2[0])}, at=(0, {f(YC)}, {f((BR2[0] + BR2[1]) / 2)})))',
        f'  | cut(cyl(2.15, 200, segs=32, at=[({f(VX)}, {f(YC)}, 100), ({f(-VX)}, {f(YC)}, 100)]))',
        f'  | cut(cyl({f((J + CLR_J) / 2)}, 60, segs=64, axis=x, at=(0, {f(YC)}, {f(AX_Z)})))',
        f'  | cut(cyl({f(hole_press)}, 7, segs=32, at=[{dow}]))',
        f'  | {PLA1}'])


def part_valve():
    return "\n".join([
        f'zawor = cyl({f(VD_R)}, {f(VD_T)}, segs=64, z0=0)'
        f' | cut(cyl({f(hole_press)}, 6, segs=32)) | {PLA3}'])


def part_collar():
    return "\n".join([
        f'kolnierz = cyl({f(COL_R)}, {f(COL_T)}, segs=64, z0=0)'
        f' | cut(cyl({f(hole_press)}, 6, segs=32)) | {PLA3}'])


# ---------------- KINEMATYKA ROZRZADU ----------------
def rocker_solve(delta):
    """kat dzwigni psi [st.] tak, by spod dzwigni stykal sie z koncem popychacza (wysokosc Z_UNDER+delta);
    zwraca psi i opuszczenie zaworu (liczone na krawedzi kolnierza)."""
    ay = YC / 2
    lo, hi = 0.0, 40.0

    def under(psi, yrel_target):
        p = math.radians(psi)
        s = (yrel_target - 3 * math.sin(p)) / math.cos(p)
        return s * math.sin(p) - ROCK_H / 2 * math.cos(p)

    for _ in range(60):
        mid = (lo + hi) / 2
        if Z_PIV + under(mid, ay - 2.0) < Z_UNDER + delta:
            lo = mid
        else:
            hi = mid
    psi = (lo + hi) / 2
    p = math.radians(psi)
    # punkt podspodu nad krawedzia kolnierza (y = -COL_R, najnizej polozona przy psi > 0)
    yt = -COL_R
    sx = (yt - ay - ROCK_H / 2 * math.sin(p)) / math.cos(p)
    z_edge = Z_PIV + sx * math.sin(p) - ROCK_H / 2 * math.cos(p)
    drop = max(0.0, Z_UNDER - z_edge)
    return psi, drop


def timing(theta):
    a1 = -theta + C1
    a2 = 180.0 / Z2 - a1 / 2.0
    cam_int = 45.0 + theta / 2.0   # wylot ma +90 st.
    cam_exh = 135.0 + theta / 2.0
    return a1, a2, cam_int, cam_exh


def assembly(theta):
    py, pz, pin_z, phi = kin(theta)
    a = 180 - theta
    a1, a2, g_in, g_ex = timing(theta)
    s = ['units("mm")', part_base(), part_block(),
         g1.part_crank_half('wal_A', True) + f'\n  | rot(0, 90, 0) | rot({f(a)}, 0, 0) | move({f(X_WEB_IN)}, 0, {f(AX_Z)})',
         part_crank_B() + f'\n  | rot(0, -90, 0) | rot({f(-theta)}, 0, 0) | move({f(-X_WEB_IN)}, 0, {f(AX_Z)})',
         g1.part_rod() + f'\n  | rot(90, 0, 0) | rot(0, 0, 90) | move({f(-g1.T_R / 2)}, 0, 0) | rot({f(phi)}, 0, 0) | move(0, {f(py)}, {f(pz)})',
         g1.part_piston_local() + f'\n  | move(0, 0, {f(pin_z - P_PIN)})',
         g1.part_arm() + f'\n  | rot(0, 90, 0) | rot({f(a)}, 0, 0) | move({f(X_WEB_IN + T_W + J_LEN)}, 0, {f(AX_Z)})',
         f'sworzen_korbowy = cyl(2, {f(2 * X_WEB_OUT)}, segs=32, axis=x, at=(0, {f(py)}, {f(pz)})) | {STEEL}',
         f'sworzen_tlokowy = cyl(2, 24, segs=32, axis=x, at=(0, 0, {f(pin_z)})) | {STEEL}',
         'kolki = cyl(2, 16, segs=24, at=[' + ", ".join(
             f'({f(sx * X_WC)}, {f(sy * DOWEL_Y)}, {f(AX_Z)})' for sx in (-1, 1) for sy in (-1, 1)) + f']) | {STEEL}',
         # kolo zamachowe + zebnik (lokalne z=0 na zewnatrz) i kolo rozrzadu
         part_flywheel() + f'\n  | rot(0, 0, {f(a1)}) {MAPX} | move({f(X_FLY0 - GH - FLY_T)}, 0, {f(AX_Z)})',
         part_cam_gear() + f'\n  | rot(0, 0, {f(a2)}) {MAPX} | move({f(X_FLY0 - GH + 0.5)}, {f(YC)}, {f(AX_Z)})',
         f'walek_rozrzadu = cyl({f(J / 2 - 1)}, 47, segs=48, axis=x, at=({f((X_FLY0 - GH + 18.5) / 2)}, {f(YC)}, {f(AX_Z)})) | {STEEL}',
         part_frame(), part_head() + f'\n  | move(0, 0, {f(TOP2)})',
         'kolki_wspornika = cyl(2, 12, segs=24, at=[' + ", ".join(
             f'({f(sx * (UP_X0 + UP_X1) / 2)}, {f(y)}, {f(6.5)})' for sx in (-1, 1) for y in (UP_Y0 + 3, UP_Y1 - 3)) + f']) | {STEEL}',
         f'kolki_glowicy = cyl(2, 16, segs=24, at=[({f(RTOP - 4)}, 0, {f(TOP2)}), ({f(-RTOP + 4)}, 0, {f(TOP2)})]) | {STEEL}']
    cams = [("1", VX, g_in), ("2", -VX, g_ex)]
    for k, x, gam in cams:
        lift = cam_lift(gam)
        psi, drop = rocker_solve(max(lift, 0.0))
        s.append(part_cam(f"krzywka_{k}") + f'\n  | rot(0, 0, {f(gam)}) {MAPX} | move({f(x)}, {f(YC)}, {f(AX_Z)})')
        s.append(f'pretow_{k} = cyl(2, {f(PUSH_L)}, segs=32, at=({f(x)}, {f(YC)}, {f(AX_Z + CAM_BASE + lift + PUSH_L / 2)})) | {STEEL}')
        s.append(part_rocker().replace("dzwignia =", f"dzwignia_{k} =") +
                 f'\n  {MAPX} | rot({f(psi)}, 0, 0) | move({f(x)}, {f(YC / 2)}, {f(Z_PIV)})')
        zc = TOP2 - drop
        s.append(part_valve().replace("zawor =", f"zawor_{k} =") + f'\n  | move({f(x)}, 0, {f(zc - VD_T)})')
        s.append(f'trzonek_{k} = cyl(2, {f(STEM_L)}, segs=32, at=({f(x)}, 0, {f(zc - VD_T + STEM_L / 2)})) | {STEEL}')
        s.append(part_collar().replace("kolnierz =", f"kolnierz_{k} =") +
                 f'\n  | move({f(x)}, 0, {f(zc - VD_T + STEM_L - COL_T)})')
        sl = zc - VD_T + STEM_L - COL_T - HEAD_TOP
        s.append(f'sprezyna_{k} = pipe(3.5, 2.9, {f(sl)}, at=({f(x)}, 0, {f(HEAD_TOP)}), z0={f(HEAD_TOP)}) | {STEEL}')
    s.append(f'os_dzwigni = cyl(2, 34, segs=32, axis=x, at=(0, {f(YC / 2)}, {f(Z_PIV)})) | {STEEL}')
    return "\n".join(s)


def print_parts():
    flip = '\n  | rot(180, 0, 0) | align_z0(0)'
    p = {
        'podstawa': 'units("mm")\n' + part_base(),
        'blok_cylindra': 'units("mm")\n' + part_block() + flip,
        'wal_polowa_napedowa': 'units("mm")\n' + g1.part_crank_half('wal_A', True),
        'wal_polowa_wolna': 'units("mm")\n' + part_crank_B(),
        'korbowod': 'units("mm")\n' + g1.part_rod(),
        'tlok': 'units("mm")\n' + g1.part_piston_local() + flip,
        'korbka': 'units("mm")\n' + g1.part_arm(),
        'kolo_zamachowe': 'units("mm")\n' + part_flywheel(),
        'kolo_rozrzadu': 'units("mm")\n' + part_cam_gear(),
        'krzywka': 'units("mm")\n' + part_cam() + '\n  | align_z0(0)',
        'glowica': 'units("mm")\n' + part_head(),
        'dzwignia': 'units("mm")\n' + part_rocker() + '\n  | rot(0, 0, 0) | align_z0(0)',
        'wspornik_rozrzadu': 'units("mm")\n' + part_frame().replace(f"{f(AX_Z)})))", f"{f(AX_Z)})))") + '\n  | align_z0(0)',
        'zawor': 'units("mm")\n' + part_valve(),
        'kolnierz': 'units("mm")\n' + part_collar(),
    }
    return p


def coupons():
    """Probki nowych pasowan v0.2 (v0.1 ma test_tlok, test_sworznie_*, test_czop_i_szesciokat)."""
    out = {}
    # walek Ø8: wcisk (krzywki, kolo z=32) i obrot (lozyska wspornika)
    s = ['units("mm")', '_p = box(84, 22, 10, z0=0)']
    cuts = []
    for i, d in enumerate((0.0, 0.1, 0.2)):
        x = -33 + 13 * i
        cuts.append(f'cut(cyl({f((J - 2 + d) / 2)}, 14, segs=64, at=({f(x)}, -3, 5)))')
        cuts.append(f'cut(text3d("{d:.1f}", height=4, depth=0.8) | move({f(x)}, 7, 9.6))')
    for i, c in enumerate((0.2, 0.3, 0.4)):
        x = 7 + 13 * i
        cuts.append(f'cut(cyl({f((J - 2 + c) / 2)}, 14, segs=64, at=({f(x)}, -3, 5)))')
        cuts.append(f'cut(text3d("{c:.1f}", height=4, depth=0.8) | move({f(x)}, 7, 9.6))')
    s.append('test_walek_8mm = _p | ' + " | ".join(cuts))
    out['test_walek_8mm'] = "\n".join(s)
    # zebatki 16/32: trzy kolki dla z=32 w odleglosciach 36,1 / 36,3 / 36,5 (luz miedzyzebny 0,1 / 0,3 / 0,5)
    cds = (M * (Z1 + Z2) / 2 + 0.1, M * (Z1 + Z2) / 2 + 0.3, M * (Z1 + Z2) / 2 + 0.5)
    s = ['units("mm")', '_pl = cyl(56, 3, segs=96, z0=0)', '_k = cyl(1.9, 8, segs=24, z0=2.9)']
    peg = ['cyl(1.9, 8, segs=24, z0=2.9)']
    s.append('plyta_zebatek = _pl | add(' + ") | add(".join(
        f'cyl(1.9, 8.1, segs=24, at=({f(c * math.cos(math.radians(a)))}, {f(c * math.sin(math.radians(a)))}, 6.95))'
        for c, a in zip(cds, (0, 120, 240))) + f") | add(cyl(1.9, 8.1, segs=24, at=(0, 0, 6.95)))")
    out['test_zebatki_plyta'] = "\n".join(s)
    out['test_zebatka_16'] = ('units("mm")\n' + f'zebatka_16 = gear({Z1}, module={f(M)}, h=4, z0=0) | cut(cyl(2.15, 10, segs=32))')
    out['test_zebatka_32'] = ('units("mm")\n' + f'zebatka_32 = gear({Z2}, module={f(M)}, h=4, z0=0) | cut(cyl(2.15, 10, segs=32))')
    return out


if __name__ == "__main__":
    forma = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[3] / ".narzedzia/forma/package/bin/forma.mjs")
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE.parent / "wyjscie"
    for d in ("stl", "skrypty", "podglad", "zlozenie"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for name, sc in {**print_parts(), **coupons()}.items():
        (out / "skrypty" / f"{name}.forma").write_text(sc)
        log = g1.run(forma, sc, ["--scene", "--out", str(out / "stl" / f"{name}.stl")], out)
        print(f"--- {name}\n{log.strip()}")
    sc = assembly(60)
    (out / "skrypty" / "zlozenie_60st.forma").write_text(sc)
    print(g1.run(forma, sc, ["--scene", "--out", str(out / "zlozenie" / "silnik_v02.glb")], out))
