"""Silnik v1.7 (V8 90): swiece zaplonowe (8) i przewody do aparatu (8), aparat z 8 wiezyczkami.
Baza: silnik-v16 (korbka z trzpieniem 40 mm). Wszystko nieruchome (atrapa, bez elektryki). Wymiary to zalozenia.
Swiece stoja na polce glowicy (bok zewnetrzny, obok pokrywy zaworow), os swiecy = os cylindra (uklad banku, jak glowica).
Przewod: plaski (w plaszczyznie z_l=Z_W ukladu banku), dwa czopy pionowe (wzdluz osi banku) do gniazd w osłonce swiecy i w wiezyczce aparatu.
Uzycie: python3 narzedzia/osprzet.py stl silnik-v17 ; python3 narzedzia/osprzet.py test silnik-v17
"""
import importlib.util
import math
import re
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v16", _MY.parents[1] / "silnik-v16" / "model" / "generuj.py")
base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(base)
m15 = base.m15
m14, m13, m3, g1, f, pts = m15.m14, m15.m13, m15.m3, m15.g1, m15.f, m15.pts
XC, XOFF, AX_Z = m13.XC, m13.XOFF, m13.AX_Z
DARK, GREY = m13.DARK, m13.GREY
STEEL = m15.STEEL
PORC = 'mat("swieca_ceramika", color=(0.92, 0.92, 0.88), roughness=0.4)'
BOOT = 'mat("oslonka_swiecy", color=(0.12, 0.12, 0.14), roughness=0.7)'
WIRE = 'mat("przewod", color=(0.08, 0.08, 0.1), roughness=0.6)'
S = math.sqrt(0.5)

# swieca (uklad banku): baza na polce glowicy z=150
SW_Y, SW_Z0 = -19.0, 150.0
SW = [  # (promien, z od, z do)
    (3.5, 0.0, 6.0),     # korpus metalowy
    (2.5, 6.0, 10.0),    # izolator
    (3.8, 10.0, 24.0),   # oslonka przewodu
]
SOCK_R, SOCK_D = 1.65, 7.0
PIN_R = 1.5
Z_W = 184.0              # plaszczyzna plaskiej czesci przewodu (z lokalne banku)
SWIECA_TOP = SW_Z0 + SW[-1][2]   # 174
TOWER_R, TOWER_BASE_Y, TOWER_Z0 = 3.0, 8.0, 194.0   # wiezyczka: baza na kolnierzu aparatu (z=194), y=+-8 (globalnie)
TOWER_L, TOWER_IN = 9.0, 8.0                          # wystaje 9, zagłebiona 8 mm w kolnierz
XT = [63.0, 70.0, 80.0, 87.0]    # x lokalne wiezyczek (global: L -3,25, P +3,25)
YC = [58.0, 54.0, 50.0, 46.0]    # y_l odcinka C (wzdluz x) dla przewodow o x_p rosnacych
DIST_X = m13.DIST_X
# punkt bazowy wiezyczki w ukladzie banku (L; P przez lustro)
_gy, _gz = -TOWER_BASE_Y, TOWER_Z0 - AX_Z
TW_YL = (_gy + _gz) * S
TW_ZL = AX_Z + (-_gy + _gz) * S    # z_l bazy
TW_TOP = TW_ZL + TOWER_L
PIN_TOW_Z = TW_TOP - 6.0


def swieca_body():
    s = []
    for i, (r, z0, z1) in enumerate(SW):
        s.append(f'cyl({f(r)}, {f(z1 - z0 + (0.02 if i else 0))}, segs=48, z0={f(z0)})')
    body = s[0] + "".join(f' | add({x})' for x in s[1:])
    return body + f' | cut(cyl({f(SOCK_R)}, {f(SOCK_D + 1)}, segs=24, z0={f(SW[-1][2] - SOCK_D)}))'


def part_plug(name, side, xc):
    expr = f'{name} = {swieca_body()}\n  | move({f(xc)}, {f(SW_Y)}, {f(SW_Z0)}) | {PORC}'
    return m3.place(side, expr)


def wire_path(xp, yc, xt):
    return [(xp, SW_Y, SWIECA_TOP - SOCK_D + 1.0), (xp, SW_Y, Z_W), (xp, yc, Z_W), (xt, yc, Z_W), (xt, TW_YL, Z_W), (xt, TW_YL, PIN_TOW_Z)]


def wire_local(name, k, xp):
    p = wire_path(xp, YC[k], XT[k])
    # sciecie grzbietu przewodu o 0,45 mm (z_l <= Z_W + 1,05): plaska stopa na stole (>=45,6 st. wyjscia), czopy pionowe bez zmian
    return f'{name} = tube({pts3(p)}, r={f(PIN_R)}) | cut(box(500, 500, 10, at=(0, 0, {f(Z_W + 1.05 + 5.0)}))) | {WIRE}'


def pts3(p):
    return "[" + ", ".join(f"({f(a)}, {f(b)}, {f(c)})" for a, b, c in p) + "]"


def wire_k(k):
    return k  # wiazanie: indeks po rosnacym x_p (xc)


def parts_scene():
    s = []
    for side in ("L", "P"):
        for k, xc in enumerate(XC):
            s.append(part_plug(f"swieca_{side}_m{k}", side, xc))
            s.append(m3.place(side, wire_local(f"przewod_{side}_{k + 1}", k, xc)))
    return s


def tower_solids(side):
    ats = ", ".join(f'({f(x)}, {f(TW_YL)}, {f(TW_ZL - TOWER_IN + (TOWER_L + TOWER_IN) / 2)})' for x in XT)
    ho = ", ".join(f'({f(x)}, {f(TW_YL)}, {f(TW_TOP - 3.5 + 0.01)})' for x in XT)
    return m3.place(side, f'_tw{side} = cyl({f(TOWER_R)}, {f(TOWER_L + TOWER_IN)}, segs=32, at=[{ats}])'
                          f' | cut(cyl({f(SOCK_R)}, 7.0, segs=24, at=[{ho}]))')


def part_distributor_v16():
    base = m13.part_distributor().rsplit("\n  | ", 1)[0]      # bez materialu
    return (base.replace("aparat_zaplonowy =", "aparat_zaplonowy =") + f'\n  | move({f(DIST_X)}, 0, 0)\n  | add(_twL) | add(_twP)\n  | {DARK}')


def assembly(theta, eng=1):
    sc = base.assembly(theta, eng)
    blocks = re.split(r"(?m)^(?=[A-Za-z_]\w* = )", sc)
    for i, b in enumerate(blocks):
        if b.startswith("aparat_zaplonowy = "):
            blocks[i] = tower_solids("L") + "\n" + tower_solids("P") + "\n" + part_distributor_v16() + "\n"
    return "".join(blocks) + "\n" + "\n".join(parts_scene())


NOWE = ["swieca_*", "przewod_*", "aparat_zaplonowy"]
STYKI = [("swieca_*", "glowica_*"), ("przewod_*", "swieca_*"), ("przewod_*", "aparat_zaplonowy"),
         ("aparat_zaplonowy", "kolektor_ssacy")]


def print_parts():
    p = {"swieca": 'units("mm")\nswieca = ' + swieca_body() + f'\n  | {PORC}',
         "aparat_zaplonowy": 'units("mm")\n' + tower_solids("L") + "\n" + tower_solids("P") + "\n" + part_distributor_v16() + "\n  | align_z0(0)"}
    for k, xc in enumerate(XC):
        p[f"przewod_{k + 1}"] = 'units("mm")\n' + wire_local(f"przewod_{k + 1}", k, xc) + '\n  | rot(180, 0, 0) | align_z0(0)'
    return p
