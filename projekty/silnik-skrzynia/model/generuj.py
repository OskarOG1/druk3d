"""Skrzynia biegow v0.1: 4 biegi do przodu + wsteczny, reczna, napedzana korbka. Generator Forma-Pipe (forma-3d 0.4.5).

Uklad (jak klasyczna 4-biegowa skrzynia reczna): waly leza wzdluz osi X.
  wal wejsciowy (stal O8) -> kolo wejsciowe 20 z  -> wal posredni (stal O8) z blokiem kol 28/26/22/17/17
  wal glowny (stal O8, wspolosiowy z wejsciowym): kola wolne 22/26/31 + 2 tuleje przesuwne z zabkami czolowymi
  (3/4 oraz 1/2), tuleja 1/2 ma na obwodzie kolo 24 z (wsteczny), kolo posrednie 15 z na wlasnym waleczku.
Zmiana biegow: plyta z 3 rowkami krzywkowymi przesuwa 3 widelki (R N 1 2 3 4), jedna reka, bez blokad.
Konwencja katow: kat obrotu wokol osi X mierzony od +Y do +Z (jak lokalne X -> Y, Y -> Z po MAPX).
Wszystkie wymiary w mm. Wartosci oznaczone w 1_opis.md jako [zalozenie] potwierdza dopiero wydruk.
"""
import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_REPO_ROOT = HERE.parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
from narzedzia.kontrakt import zaladuj_luzy  # noqa: E402

_LUZY = zaladuj_luzy()
_spec = importlib.util.spec_from_file_location("generuj_v01", HERE.parents[2] / "archiwum" / "projekty" / "silnik" / "model" / "generuj.py")
g1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g1)
f, pts, run = g1.f, g1.pts, g1.run
STEEL, PLA1, PLA2, PLA3 = g1.STEEL, g1.PLA1, g1.PLA2, g1.PLA3
PLA4 = 'mat("pla_zolty", color=(0.90, 0.72, 0.15), roughness=0.5)'
PLA5 = 'mat("pla_niebieski", color=(0.18, 0.40, 0.75), roughness=0.5)'

# ---------------- PARAMETRY ----------------
M = 1.5                  # modul wszystkich kol
GW = 8.0                 # szerokosc kol
BL = _LUZY["BACKLASH"]            # [zalozenie] luz miedzyzebny: przesuniecie osi (jak v0.2)
ROD = 8.0                         # stalowe walki O8
PRESS = _LUZY["PRESS"]            # otwor na wcisk
CLR_J = _LUZY["CLR_J"]            # luz obrotu na walku (otwor 8,3)
CLR_PIN = _LUZY["CLR_PIN"]
PINR = 2.0                        # kolki stalowe O4
HEXAF = 13.0                      # sześciokat piast (rozstaw)
CLR_HEX = _LUZY["CLR_HEX_SKRZYNIA"]  # luz tulei na piascie
RH = HEXAF / (2 * math.cos(math.pi / 6))
RHB = (HEXAF + CLR_HEX) / (2 * math.cos(math.pi / 6))
AZ = 70.0                # os walu glownego nad stolem
S = 48                   # suma zebow pary wspolpracujacej (z1+z2); odleglosc osi 36 + BL
CD = M * S / 2 + BL      # 36,3
ZC = AZ - CD             # os walka posredniego
Z_IN, Z_C0 = 20, 28
Z3M, Z3C = 22, 26        # 3 bieg: kolo na wale glownym / na posrednim
Z2M, Z2C = 26, 22
Z1M, Z1C = 31, 17
ZB, ZRC, ZID = 24, 17, 15   # wsteczny: kolo na tulei 1/2, kolo na posrednim, kolo posrednie
# zabki czolowe (sprzeglo kłowe)
DOG_H = 5.0
DOG_R0, DOG_R1 = 9.0, 12.8
DOG_W = 20.0             # szerokosc zebka (st.); odstep 40 st. => luz katowy 10 st. z kazdej strony
GAP_N = 1.5              # luz osiowy wierzcholkow w neutrze
SHIFT = GAP_N + 4.0      # skok tulei: 5,5 (wchodzi 4 z 5 mm zabka)
IDL_TRAVEL = 14.5        # skok kola posredniego
BOSS_L = 3.0
# plyta zmiany biegow
PITCH_U = 18.0           # skok plyty miedzy biegami
STATES = ["R", "N", "1", "2", "3", "4"]
PLATE_Z0 = AZ + 32.0
PLATE_T = 5.0
RAIL_Z = AZ + 25.0
RAIL_Y = 12.0
FORK_T = 4.6
FORK_TOP = AZ + 31.0
Y_RAIL3, Z_RAIL3 = 34.0, AZ - 5.0
WALL_T = 8.0
WY = 44.0
FLOOR = 8.0
DOWEL_YS = (-36.0, -12.0, 12.0, 36.0)

# ---------------- UKLAD OSIOWY (x) ----------------
X_FW = (-WALL_T, 0.0)
X_GI = 2.0
L_A = DOG_H + 5 + 5.6 + 5 + DOG_H                    # tuleja A: 25,6
L_B = DOG_H + GW + 5.6 + 3 + DOG_H                   # tuleja B: 26,6
X_HUBA = X_GI + GW + DOG_H                           # 15
X_CA0 = X_HUBA + GAP_N                               # tuleja A w neutrze: 16,5
X_M3 = X_CA0 + L_A + GAP_N                           # kolo 3 (zabki od x=43,6)
X_M3G = X_M3 + DOG_H                                 # kolo 3 zebate 48,6..56,6
X_BH = (X_M3G + GW + 1.4, X_M3G + GW + 1.4 + WALL_T)   # przegroda
X_M2G = X_BH[1] + 1.0                                # kolo 2 zebate (zabki za nim)
X_M2D = X_M2G + GW                                   # zabki kola 2
X_CB0 = X_M2D + DOG_H + GAP_N                        # tuleja B w neutrze
X_M1 = X_CB0 + L_B + GAP_N                           # kolo 1: zabki od tego x
X_M1G = X_M1 + DOG_H                                 # kolo 1 zebate
X_RW = (X_M1G + GW + 1.4 + 3.0, X_M1G + GW + 1.4 + 3.0 + WALL_T)   # sciana tylna
LEN_HA = X_M3 - 0.6 - X_HUBA                         # piasta A konczy sie przed kolem 3
X_HB0 = X_M2D + DOG_H
LEN_HB = X_M1 - 0.6 - X_HB0                          # piasta B
X_TEETH = X_CB0 + DOG_H                              # zeby wsteczne tuleji B (neutr): 92,5
X_ID_REV = X_TEETH - (BOSS_L + 5.6)                  # kolo posrednie: kolnierz zaczyna sie 83,9
X_FA = X_CA0 + DOG_H + 5 + 2.8                       # srodek rowka tulei A: 29,3
X_FB = X_CB0 + DOG_H + GW + 2.8                      # srodek rowka tulei B: 103,3
X_FI = X_ID_REV + BOSS_L + 2.8                       # srodek rowka kola posredniego (wsteczny): 89,7

# polozenie kola posredniego (wzgledem osi glownej): trojkat osi
D1 = M * (ZB + ZID) / 2 + BL
D2 = M * (ZRC + ZID) / 2 + BL
Z_ID_REL = (D2 ** 2 - D1 ** 2 - CD ** 2) / (2 * CD)       # wzgledne z (ujemne)
Y_ID = math.sqrt(D1 ** 2 - Z_ID_REL ** 2)
Z_ID = AZ + Z_ID_REL

MAPX = "| rot(0, 90, 0) | rot(90, 0, 0)"


def cylz(r, h, z0, segs=64, extra=""):
    return f"cyl({f(r)}, {f(h)}, segs={segs}, z0={f(z0)}{extra})"


def sector(r0, r1, a0, a1, n=5):
    o = [(r1 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), r1 * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    i_ = [(r0 * math.cos(math.radians(a1 - (a1 - a0) * i / n)), r0 * math.sin(math.radians(a1 - (a1 - a0) * i / n))) for i in range(n + 1)]
    return o + i_


def dogs(z0, z1, phase, r0=DOG_R0, r1=DOG_R1):
    return "\n".join(f'  | add(extrude2d({pts(sector(r0, r1, phase + 60 * k - DOG_W / 2, phase + 60 * k + DOG_W / 2))}, {f(z0)}, {f(z1)}))'
                     for k in range(6))


BORE_PRESS = (ROD + PRESS) / 2
BORE_RUN = (ROD + CLR_J) / 2


# ---------------- CZESCI OBROTOWE (lokalna os z; druk: z do gory) ----------------
def part_gear_press(name, z, dogs_on=False, mat=PLA3):
    s = [f'{name} = gear({z}, module={f(M)}, h={f(GW)}, z0=0)']
    if dogs_on:
        s.append(f'  | add(cyl({f(DOG_R1 + 0.5)}, 0.02, z0={f(GW - 0.01)}))')
        s.append(dogs(GW - 0.02, GW + DOG_H, 0))
    s.append(f'  | cut(cyl({f(BORE_PRESS)}, 40, segs=48))')
    s.append(f'  | {mat}')
    return "\n".join(s)


def part_gear_free(name, z, dogs_first, mat=PLA2):
    """Kolo wolne na walku: kolo 8 mm + pierscien zabkow 5 mm i piasta O13 x 4 mm po jednej stronie (druk: kolo na stole)."""
    if dogs_first:   # zabki [0,5], kolo [5,13]; piasta [1,5]
        zg, zd, zb = DOG_H, (0, DOG_H + 0.02), 1.0
    else:            # kolo [0,8], piasta [8,12], zabki [8,13]
        zg, zd, zb = 0, (GW - 0.02, GW + DOG_H), GW - 0.02
    s = [f'{name} = gear({z}, module={f(M)}, h={f(GW)}, z0={f(zg)})',
         f'  | add({cylz(6.5, 4.02 if not dogs_first else DOG_H + 0.02 - 1.0, zb)})',
         dogs(zd[0], zd[1], 0),
         f'  | cut(cyl({f(BORE_RUN)}, 40, segs=48))',
         f'  | {mat}']
    return "\n".join(s)


def part_hub(name, L):
    return "\n".join([f'{name} = cyl({f(RH)}, {f(L)}, segs=6, z0=0)',
                      f'  | cut(cyl({f(BORE_PRESS)}, {f(L + 4)}, segs=48, z0=-2))',
                      f'  | {PLA1}'])


def part_collar_A(name="tuleja_A"):
    s = [f'{name} = {cylz(8.7, DOG_H + 0.02, 0)}',
         f'  | add(cone(8.7, 13.5, 4.82, segs=64) | align_z0({f(DOG_H - 0.01)}))',
         f'  | add({cylz(13.5, 0.23, DOG_H + 4.79)})',
         f'  | add({cylz(10.5, 5.62, DOG_H + 5 - 0.01)})',
         f'  | add(cone(10.5, 13.5, 3.02, segs=64) | align_z0({f(DOG_H + 5 + 5.6 - 0.01)}))',
         f'  | add({cylz(13.5, 2.03, DOG_H + 5 + 5.6 + 3.0 - 0.02)})',
         dogs(0, DOG_H + 4.2, 30, 8.5, DOG_R1),
         dogs(L_A - DOG_H - 0.02, L_A, 30),
         f'  | cut(cyl({f(RHB)}, 60, segs=6))',
         f'  | {PLA4}']
    return "\n".join(s)


def part_collar_B(name="tuleja_B"):
    z_t = DOG_H
    roof = (f'((cone(13.34, 11.0, 2.38, segs=64) | align_z0({f(z_t - 0.02)}))'
            f' | cut(cone(8.66, 11.02, 2.40, segs=64) | align_z0({f(z_t - 0.03)})))')
    skirt = (f'((cone(14.5, 19.6, {f(z_t + 0.1)}, segs=64) | align_z0(0))'
             f' | intersect(gear({ZB}, module={f(M)}, h={f(z_t + 0.04)}, z0=0))'
             f' | cut(cyl(13.3, {f(z_t + 2)}, segs=64, z0=-0.5)))')
    s = [f'{name} = gear({ZB}, module={f(M)}, h={f(GW)}, z0={f(z_t)})',
         f'  | cut({roof})',
         f'  | add({cylz(8.7, z_t + 0.04, 0)})',
         f'  | add({skirt})',
         dogs(0, z_t + 2.5, 30, 8.5, DOG_R1),
         f'  | add({cylz(12.0, 5.62, z_t + GW - 0.01)})',
         f'  | add(cone(12.0, 13.5, 1.54, segs=64) | align_z0({f(z_t + GW + 5.6 - 0.02)}))',
         f'  | add({cylz(13.5, 1.54, z_t + GW + 5.6 + 1.5 - 0.02)})',
         dogs(L_B - DOG_H - 0.02, L_B, 30),
         f'  | cut(cyl({f(RHB)}, 60, segs=6))',
         f'  | {PLA4}']
    return "\n".join(s)


def part_idler(name="kolo_posrednie"):
    return "\n".join([f'{name} = cyl(8.5, {f(BOSS_L + 0.02)}, segs=64, z0=0)',
                      f'  | add({cylz(7.0, 5.62, BOSS_L - 0.01)})',
                      f'  | add(gear({ZID}, module={f(M)}, h={f(GW)}, z0={f(BOSS_L + 5.6)}))',
                      f'  | cut(cyl({f(BORE_RUN)}, 40, segs=48))',
                      f'  | {PLA5}'])


def part_ring(name="pierscien"):
    return f'{name} = cyl(8, 3, segs=64, z0=0) | cut(cyl({f(BORE_PRESS)}, 10, segs=48)) | {PLA1}'


def part_disc(name="tarcza_wyjsciowa"):
    return "\n".join([f'{name} = cyl(22, 4.7, segs=96, z0=0)',
                      f'  | cut(cyl({f(BORE_PRESS)}, 20, segs=48))',
                      f'  | cut(cyl(3, 10, segs=32, at=(15, 0, 2.35)))',
                      f'  | cut(cyl(3, 10, segs=32, at=(-15, 0, 2.35)))',
                      f'  | {PLA3}'])


def part_crank(name="korbka"):
    arm = 48.0
    outline = g1.hull(g1.circle(0, 0, 10, 48) + g1.circle(arm, 0, 6.5, 32))
    return "\n".join([f'{name} = extrude2d({pts(outline)}, 0, 8)',
                      f'  | cut(cyl({f(BORE_PRESS)}, 20, segs=48))',
                      f'  | cut(cyl(2.15, 20, segs=32, at=({f(arm)}, 0, 4)))',
                      f'  | {PLA2}'])


def part_handle(name="raczka"):
    return f'{name} = cyl(8, 36, segs=48, z0=0) | cut(cyl(2.15, 40, segs=32)) | {PLA2}'


def part_coupling(name="tuleja_sprzegla"):
    """Laczy walek wejsciowy O8 z szesciokatem 8 mm walu silnika (v0.2/v0.3)."""
    rh8 = (8 + 0.2) / (2 * math.cos(math.pi / 6))
    return "\n".join([f'{name} = cyl(10, 30, segs=64, z0=0)',
                      f'  | cut(cyl({f(rh8)}, 16, segs=6, z0=14.01))',
                      f'  | cut(cyl({f(BORE_PRESS)}, 16, segs=48, z0=-0.01))',
                      f'  | {PLA1}'])


# ---------------- OBUDOWA (wspolrzedne swiata, x = os walow) ----------------
def bore_x(r, x0, x1, y, z):
    return f'  | cut(cyl({f(r)}, {f(x1 - x0)}, segs=48, axis=x, at=({f((x0 + x1) / 2)}, {f(y)}, {f(z)})))'


def wall_common(name, x0, x1, bores):
    h = AZ + 32 - FLOOR
    s = [f'{name} = box({f(x1 - x0)}, {f(2 * WY)}, {f(h)}, at=({f((x0 + x1) / 2)}, 0, {f(FLOOR + h / 2)}))']
    for r, y, z, a, b in bores:   # a,b: zakres x otworu (pelny lub slepy)
        s.append(bore_x(r, a, b, y, z))
    for y in DOWEL_YS:
        s.append(f'  | cut(cyl({f(PINR)}, 6.1, segs=32, at=({f((x0 + x1) / 2)}, {f(y)}, {f(FLOOR + 3 - 0.05)})))')
    return s


def part_wall(kind):
    if kind == "przod":
        x0, x1 = X_FW
        name = "sciana_przod"
        bores = [(BORE_RUN, 0, AZ, x0 - 1, x1 + 1), (BORE_RUN, 0, ZC, x0 - 1, x1 + 1)]
        bores += [(PINR, s * RAIL_Y, RAIL_Z, x0 + 3, x1 + 1) for s in (-1, 1)]
    elif kind == "przegroda":
        x0, x1 = X_BH
        name = "przegroda"
        bores = [(BORE_RUN, 0, AZ, x0 - 1, x1 + 1), (BORE_RUN, 0, ZC, x0 - 1, x1 + 1),
                 (BORE_PRESS, Y_ID, Z_ID, x0 - 1, x1 + 1)]
        bores += [(PINR, s * RAIL_Y, RAIL_Z, x0 - 1, x1 + 1) for s in (-1, 1)]
        bores += [(PINR, Y_RAIL3, Z_RAIL3, x1 - 5, x1 + 1)]
    else:
        x0, x1 = X_RW
        name = "sciana_tyl"
        bores = [(BORE_RUN, 0, AZ, x0 - 1, x1 + 1), (BORE_RUN, 0, ZC, x0 - 1, x1 + 1),
                 (BORE_PRESS, Y_ID, Z_ID, x0 - 1, x0 + 5)]
        bores += [(PINR, s * RAIL_Y, RAIL_Z, x0 - 1, x0 + 5) for s in (-1, 1)]
        bores += [(PINR, Y_RAIL3, Z_RAIL3, x0 - 1, x0 + 5)]
    s = wall_common(name, x0, x1, bores)
    if kind in ("przod", "tyl"):   # kolek prowadzacy plyte (wchodzi w gore sciany)
        xc = (x0 + x1) / 2
        s.append(f'  | cut(cyl({f(PINR)}, 8.1, segs=32, at=({f(xc)}, 0, {f(AZ + 32 - 4 + 0.05)})))')
    s.append(f'  | {PLA1}')
    return "\n".join(s)


X_BASE = (-14.0, X_RW[1] + 6.0)
Y_BASE = 50.0


def part_base():
    xc = (X_BASE[0] + X_BASE[1]) / 2
    s = [f'podstawa = box({f(X_BASE[1] - X_BASE[0])}, {f(2 * Y_BASE)}, {f(FLOOR)}, at=({f(xc)}, 0, {f(FLOOR / 2)}))']
    for xw in ((X_FW[0] + X_FW[1]) / 2, (X_BH[0] + X_BH[1]) / 2, (X_RW[0] + X_RW[1]) / 2):
        for y in DOWEL_YS:
            s.append(f'  | cut(cyl({f(PINR)}, 6.1, segs=32, at=({f(xw)}, {f(y)}, {f(FLOOR - 3 + 0.05)})))')
    s.append(f'  | bevel(vertical, 4, segs=3)')
    s.append(f'  | {PLA1}')
    return "\n".join(s)


# ---------------- WIDELKI ----------------
def fork_top(xf, y, dx_boss0, dx_boss1, dx_pin):
    return [f'  | add(box({f(dx_boss1 - dx_boss0)}, 10, 8, at=({f(xf + (dx_boss0 + dx_boss1) / 2)}, {f(y)}, {f(FORK_TOP - 4)})))']


def part_fork(kind):
    t = FORK_T
    if kind in ("A", "B"):
        xf = X_FA if kind == "A" else X_FB
        rn = 10.5 if kind == "A" else 12.0
        s = [f'widelki_{kind} = cyl({f(rn + 5.8)}, {f(t)}, segs=64, axis=x, at=({f(xf)}, 0, {f(AZ)}))',
             f'  | cut(cyl({f(rn + 0.7)}, {f(t + 2)}, segs=64, axis=x, at=({f(xf)}, 0, {f(AZ)})))',
             f'  | cut(box({f(t + 2)}, 60, 30, at=({f(xf)}, 0, {f(AZ - 15)})))',
             f'  | add(box({f(t)}, 32, {f(FORK_TOP - (AZ + 15))}, at=({f(xf)}, 0, {f((FORK_TOP + AZ + 15) / 2)})))',
             f'  | add(box(12, 10, 8, at=({f(xf + 3.7)}, 0, {f(FORK_TOP - 4)})))']
        s += [f'  | cut(cyl(2.15, 40, segs=32, axis=x, at=({f(xf)}, {f(sg * RAIL_Y)}, {f(RAIL_Z)})))' for sg in (-1, 1)]
        s.append(f'  | cut(cyl({f(PINR)}, 6.2, segs=32, at=({f(xf + 4)}, 0, {f(FORK_TOP - 3)})))')
        s.append(f'  | {PLA3 if kind == "A" else PLA2}')
        return "\n".join(s)
    xf = X_FI
    zlo = Z_ID - 4
    s = [f'widelki_I = cyl(9.5, {f(t)}, segs=64, axis=x, at=({f(xf)}, {f(Y_ID)}, {f(Z_ID)}))',
         f'  | add(box({f(t)}, {f(38 - Y_ID)}, 8, at=({f(xf)}, {f((Y_ID + 38) / 2)}, {f(Z_ID)})))',
         f'  | add(box({f(t)}, 8, {f(FORK_TOP - zlo)}, at=({f(xf)}, {f(Y_RAIL3)}, {f((FORK_TOP + zlo) / 2)})))',
         f'  | add(box(17.8, 8, 8, at=({f(xf - 6.6)}, {f(Y_RAIL3)}, {f(FORK_TOP - 4)})))',
         f'  | cut(cyl(7.6, {f(t + 2)}, segs=64, axis=x, at=({f(xf)}, {f(Y_ID)}, {f(Z_ID)})))',
         f'  | cut(cyl(2.15, 40, segs=32, axis=x, at=({f(xf)}, {f(Y_RAIL3)}, {f(Z_RAIL3)})))',
         f'  | cut(cyl({f(PINR)}, 6.2, segs=32, at=({f(xf - 12)}, {f(Y_RAIL3)}, {f(FORK_TOP - 3)})))',
         f'  | {PLA5}']
    return "\n".join(s)


# ---------------- PLYTA ZMIANY BIEGOW ----------------
# polozenie widelek (przesuniecie x wzgledem neutru) w kolejnosci R N 1 2 3 4
OFF_A = [0, 0, 0, 0, SHIFT, -SHIFT]
OFF_B = [0, 0, SHIFT, -SHIFT, 0, 0]
OFF_I = [0, IDL_TRAVEL, IDL_TRAVEL, IDL_TRAVEL, IDL_TRAVEL, IDL_TRAVEL]
PIN_X = {"A": X_FA + 4, "B": X_FB + 4, "I": X_FI - 12}
PIN_Y = {"A": 0.0, "B": 0.0, "I": Y_RAIL3}
OFFS = {"A": OFF_A, "B": OFF_B, "I": OFF_I}
SLOT_R = 2.5
PL_X = (-20.0, X_RW[1] + 4.0)
PL_U = (-16.0, Y_RAIL3 + 5 * PITCH_U + 10.0)
GUIDE_X = ((X_FW[0] + X_FW[1]) / 2, (X_RW[0] + X_RW[1]) / 2)


def track(k):
    """Linia srodkowa rowka: lista (x, U); stan s ma plateau dlugosci 4 mm wokol U_s."""
    p = []
    for s in range(6):
        u = PIN_Y[k] + PITCH_U * s
        x = PIN_X[k] + OFFS[k][s]
        p += [(x, u - 2.0), (x, u + 2.0)]
    return p


def slot_cut(p0, p1, r=SLOT_R):
    h = g1.hull(g1.circle(p0[0], p0[1], r, 20) + g1.circle(p1[0], p1[1], r, 20))
    return f'  | cut(extrude2d({pts(h)}, -1, {f(PLATE_T + 1)}))'


def part_plate():
    xc, uc = (PL_X[0] + PL_X[1]) / 2, (PL_U[0] + PL_U[1]) / 2
    s = [f'plyta_zmiany = box({f(PL_X[1] - PL_X[0])}, {f(PL_U[1] - PL_U[0])}, {f(PLATE_T)}, at=({f(xc)}, {f(uc)}, {f(PLATE_T / 2)}))']
    for k in ("A", "B", "I"):
        tr = track(k)
        for a, b in zip(tr, tr[1:]):
            s.append(slot_cut(a, b))
    for gx in GUIDE_X:   # rowki prowadzace plyte (kolki 4x16 w scianach)
        s.append(slot_cut((gx, -2.0), (gx, 5 * PITCH_U + 2.0)))
    # drazek zmiany biegow z galka (stoi na plycie), znaki biegow
    s.append(f'  | add(cyl(6, 32, segs=48, z0={f(PLATE_T - 0.02)}, at=(66, -6, 0)))')
    s.append(f'  | add(cone(6, 11, 12, at=(66, -6, {f(PLATE_T + 32 + 5)})))')
    for i, lab in enumerate(STATES):
        s.append(f'  | cut(text3d("{lab}", height=6, depth=1.6) | move({f(PL_X[0] + 6)}, {f(PITCH_U * i - 3)}, {f(PLATE_T - 1.0)}))')
    s.append(f'  | {PLA4}')
    return "\n".join(s)


# ---------------- KINEMATYKA ----------------
def mesh(psi, th1, z1, z2):
    """Kat kola 2 (z2) zazebionego z kolem 1 (z1, kat th1); psi = kierunek od osi 1 do osi 2 (st.)."""
    return psi + 180.0 - 180.0 / z2 + (psi - th1) * z1 / z2


def angles(state, th_in):
    th_i = th_in
    th_c = mesh(-90.0, th_i, Z_IN, Z_C0)
    a = {"i": th_i, "c": th_c}
    a["m3"] = mesh(90.0, th_c, Z3C, Z3M)
    a["m2"] = mesh(90.0, th_c, Z2C, Z2M)
    a["m1"] = mesh(90.0, th_c, Z1C, Z1M)
    psi_ci = math.degrees(math.atan2(Z_ID_REL + CD, Y_ID))
    psi_ib = math.degrees(math.atan2(-Z_ID_REL, -Y_ID))
    a["id"] = mesh(psi_ci, th_c, ZRC, ZID)
    a["b"] = mesh(psi_ib, a["id"], ZID, ZB)
    a["main"] = {0: a["b"], 1: 0.0, 2: a["m1"], 3: a["m2"], 4: a["m3"], 5: th_i}[state]
    return a


def loc(script, theta, x, y, z):
    return f'{script}\n  | rot(0, 0, {f(theta)}) {MAPX} | move({f(x)}, {f(y)}, {f(z)})'


def rod(name, x0, x1, y, z):
    return f'{name} = cyl({f(ROD / 2)}, {f(x1 - x0)}, segs=48, axis=x, at=({f((x0 + x1) / 2)}, {f(y)}, {f(z)})) | {STEEL}'


def pin_v(name, x, y, zc, L):
    return f'{name} = cyl(2, {f(L)}, segs=32, at=({f(x)}, {f(y)}, {f(zc)})) | {STEEL}'


def assembly(state, th_in):
    a = angles(state, th_in)
    ia, ib, ii = OFF_A[state], OFF_B[state], OFF_I[state]
    th = a["main"]
    xr3 = X_RW[0] - 3
    s = ['units("mm")',
         # nieruchome
         part_base(), part_wall("przod"), part_wall("przegroda"), part_wall("tyl"),
         # waly
         rod("wal_wejsciowy", -21.0, X_GI + GW, 0, AZ),
         rod("wal_glowny", X_HUBA, X_RW[1] + 5.0, 0, AZ),
         rod("wal_posredni", -12.0, X_RW[1] + 4.0, 0, ZC),
         rod("waleczek_posredni", X_BH[0] + 4, X_RW[0] + 5, Y_ID, Z_ID),
         rod("szyna_1", -3.0, X_RW[0] + 5, -RAIL_Y, RAIL_Z).replace("cyl(4,", "cyl(2,"),
         rod("szyna_2", -3.0, X_RW[0] + 5, RAIL_Y, RAIL_Z),
         rod("szyna_3", X_BH[1] - 5, X_RW[0] + 5, Y_RAIL3, Z_RAIL3)]
    # rody 4 mm: popraw promien
    s = [x.replace("cyl(4,", "cyl(2,") if x.startswith(("szyna_", )) else x for x in s]
    # kola napedu
    s.append(loc(part_gear_press("kolo_wejsciowe", Z_IN, True), a["i"], X_GI, 0, AZ))
    s.append(loc(part_gear_press("kolo_posr_0", Z_C0), a["c"], X_GI, 0, ZC))
    s.append(loc(part_hub("piasta_A", LEN_HA), th, X_HUBA, 0, AZ))
    s.append(loc(part_collar_A(), th, X_CA0 + ia, 0, AZ))
    s.append(loc(part_gear_free("kolo_3_wal", Z3M, True), a["m3"], X_M3, 0, AZ))
    s.append(loc(part_gear_press("kolo_3_posr", Z3C), a["c"], X_M3G, 0, ZC))
    s.append(loc(part_gear_free("kolo_2_wal", Z2M, False), a["m2"], X_M2G, 0, AZ))
    s.append(loc(part_gear_press("kolo_2_posr", Z2C), a["c"], X_M2G, 0, ZC))
    s.append(loc(part_hub("piasta_B", LEN_HB), th, X_HB0, 0, AZ))
    s.append(loc(part_collar_B(), th, X_CB0 + ib, 0, AZ))
    s.append(loc(part_gear_free("kolo_1_wal", Z1M, True), a["m1"], X_M1, 0, AZ))
    s.append(loc(part_gear_press("kolo_1_posr", Z1C), a["c"], X_M1G, 0, ZC))
    s.append(loc(part_gear_press("kolo_R_posr", ZRC), a["c"], X_TEETH, 0, ZC))
    s.append(loc(part_idler(), a["id"], X_ID_REV + ii, Y_ID, Z_ID))
    # pierscienie oporowe, tarcza, korbka
    s.append(loc(part_ring("pierscien_wal_glowny"), 0, X_RW[0] - 3.0, 0, AZ))
    s.append(loc(part_disc(), 0, X_RW[1] + 0.3, 0, AZ))
    s.append(loc(part_ring("pierscien_posr_przod"), 0, X_FW[0] - 3.2, 0, ZC))
    s.append(loc(part_ring("pierscien_posr_tyl"), 0, X_RW[1] + 0.2, 0, ZC))
    s.append(loc(part_crank(), 0, -18.0, 0, AZ))
    # widelki, kolki, plyta
    s.append(part_fork("A") + f'\n  | move({f(ia)}, 0, 0)')
    s.append(part_fork("B") + f'\n  | move({f(ib)}, 0, 0)')
    s.append(part_fork("I") + f'\n  | move({f(ii)}, 0, 0)')
    s.append(pin_v("kolek_widelek_A", PIN_X["A"] + ia, 0, FORK_TOP, 12))
    s.append(pin_v("kolek_widelek_B", PIN_X["B"] + ib, 0, FORK_TOP, 12))
    s.append(pin_v("kolek_widelek_I", PIN_X["I"] + ii, Y_RAIL3, FORK_TOP, 12))
    for i, gx in enumerate(GUIDE_X):
        s.append(pin_v(f"kolek_plyty_{i + 1}", gx, 0, AZ + 32, 16))
    yp = -PITCH_U * state
    s.append(part_plate() + f'\n  | move(0, {f(yp)}, {f(PLATE_Z0)})')
    s.append(f'kolki_zlaczne = cyl(2, 12, segs=24, at=[' + ", ".join(
        f'({f(xw)}, {f(y)}, {f(FLOOR)})' for xw in ((X_FW[0] + X_FW[1]) / 2, (X_BH[0] + X_BH[1]) / 2, (X_RW[0] + X_RW[1]) / 2)
        for y in DOWEL_YS) + f']) | {STEEL}')
    return "\n".join(s)


def print_parts():
    flat_a = '\n  | rot(0, -90, 0) | align_z0(0)'
    flat_i = '\n  | rot(0, 90, 0) | align_z0(0)'
    wall = '\n  | rot(0, 90, 0) | align_z0(0)'
    p = {
        'podstawa': part_base(),
        'sciana_przod': part_wall("przod") + wall,
        'przegroda': part_wall("przegroda") + wall,
        'sciana_tyl': part_wall("tyl") + wall,
        'plyta_zmiany': part_plate(),
        'widelki_A': part_fork("A") + flat_a,
        'widelki_B': part_fork("B") + flat_a,
        'widelki_I': part_fork("I") + flat_i,
        'kolo_wejsciowe': part_gear_press("kolo_wejsciowe", Z_IN, True),
        'kolo_posr_0': part_gear_press("kolo_posr_0", Z_C0),
        'kolo_3_wal': part_gear_free("kolo_3_wal", Z3M, True) + '\n  | rot(180, 0, 0) | align_z0(0)',
        'kolo_3_posr': part_gear_press("kolo_3_posr", Z3C),
        'kolo_2_wal': part_gear_free("kolo_2_wal", Z2M, False),
        'kolo_2_posr': part_gear_press("kolo_2_posr", Z2C),
        'kolo_1_wal': part_gear_free("kolo_1_wal", Z1M, True) + '\n  | rot(180, 0, 0) | align_z0(0)',
        'kolo_1_posr': part_gear_press("kolo_1_posr", Z1C),
        'kolo_R_posr': part_gear_press("kolo_R_posr", ZRC),
        'kolo_posrednie': part_idler(),
        'piasta_A': part_hub("piasta_A", LEN_HA),
        'piasta_B': part_hub("piasta_B", LEN_HB),
        'tuleja_A': part_collar_A(),
        'tuleja_B': part_collar_B(),
        'pierscien': part_ring(),
        'tarcza_wyjsciowa': part_disc(),
        'korbka': part_crank(),
        'raczka': part_handle(),
        'tuleja_sprzegla': part_coupling(),
    }
    return {k: 'units("mm")\n' + v for k, v in p.items()}


def coupons():
    """Probki nowych pasowan: sześciokat piasty / tuleja przesuwna (luz 0,2 / 0,4 / 0,6) i zabki sprzegla."""
    out = {}
    s = ['units("mm")', 'test_tuleja_szesciokat = box(60, 22, 8, z0=0)']
    for i, c in enumerate((0.2, 0.4, 0.6)):
        rb = (HEXAF + c) / (2 * math.cos(math.pi / 6))
        x = -18 + 18 * i
        s.append(f'  | cut(cyl({f(rb)}, 20, segs=6, at=({f(x)}, -2, 4)))')
        s.append(f'  | cut(text3d("{c:.1f}", height=4, depth=0.8) | move({f(x)}, 7.5, 7.4))')
    out['test_tuleja_szesciokat'] = "\n".join(s)
    out['test_piasta_szesciokat'] = "\n".join([
        'units("mm")', f'test_piasta = cyl({f(RH)}, 14, segs=6, z0=0) | cut(cyl({f(BORE_PRESS)}, 20, segs=48)) | add(cyl(10, 3, segs=48, z0=0))'])
    # zabki: wycinek tulei i wycinek kola (polowy pierscienia) do sprawdzenia luzu katowego
    out['test_zabki_kolo'] = "\n".join([
        'units("mm")', 'test_zabki_kolo = cyl(16, 4, segs=64, z0=0)', dogs(3.98, 3.98 + DOG_H, 0),
        f'  | cut(cyl({f(BORE_RUN)}, 30, segs=48))'])
    out['test_zabki_tuleja'] = "\n".join([
        'units("mm")', 'test_zabki_tuleja = cyl(16, 4, segs=64, z0=0)', dogs(3.98, 3.98 + DOG_H, 30),
        f'  | cut(cyl({f(RHB)}, 30, segs=6))'])
    return out


if __name__ == "__main__":
    forma = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[2] / ".narzedzia/forma/package/bin/forma.mjs")
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE.parent / "wyjscie"
    for d in ("stl", "skrypty", "podglad", "zlozenie"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for name, sc in {**print_parts(), **coupons()}.items():
        (out / "skrypty" / f"{name}.forma").write_text(sc)
        log = run(forma, sc, ["--scene", "--out", str(out / "stl" / f"{name}.stl")], out)
        print(f"--- {name}\n{log.strip()}")
    sc = assembly(5, 40)
    (out / "skrypty" / "zlozenie_4bieg.forma").write_text(sc)
    print(run(forma, sc, ["--scene", "--out", str(out / "zlozenie" / "skrzynia.glb")], out))
