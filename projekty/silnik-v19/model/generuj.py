"""Silnik v1.9 (V8 90): atrapa rozrusznika (BEZ elektryki, nic sie nie kreci) przy dzwonie, strona P, i uchwyt.
Baza: silnik-v18. Wymiary to zalozenia (skala ok. 0,3). Rozrusznik: korpus Ø28 x 40, nos Ø20 w strone silnika, solenoid Ø14 na gorze.
Uchwyt: siodlo na walcu dzwonu (R=39) i siodlo pod korpus rozrusznika, klejony do dzwonu.
Uzycie: python3 narzedzia/osprzet.py stl silnik-v19 ; python3 narzedzia/osprzet.py test silnik-v19
"""
import importlib.util
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v18", _MY.parents[1] / "silnik-v18" / "model" / "generuj.py")
m18 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m18)
m13, f = m18.m13, m18.f
m12 = m13.m12
BELL_RO, AX_Z = m12.BELL_RO, m12.AX_Z
STARTER = 'mat("rozrusznik", color=(0.35, 0.36, 0.4), metallic=0.5, roughness=0.5)'
SOL = 'mat("solenoid", color=(0.15, 0.15, 0.17), roughness=0.6)'
BRK = 'mat("uchwyt_rozrusznika", color=(0.18, 0.18, 0.2), roughness=0.6)'
ST_Y, ST_Z = 59.0, 46.0            # os rozrusznika (y, z), strona P
ST_X0 = -198.0                     # tyl rozrusznika
R_BODY, L_BODY, R_NOSE, L_NOSE = 14.0, 40.0, 10.0, 8.0
R_SOL, L_SOL = 7.0, 30.0
BR_X = (-194.0, -164.0)            # uchwyt w x
BR_Y0 = 32.0


def starter_body():
    """os z (lokalnie), tyl w z=0; solenoid po stronie lokalnego -x (po obrocie: do gory)"""
    xs = -(R_BODY + R_SOL - 1.5)
    return (f"cyl({f(R_BODY)}, {f(L_BODY)}, segs=64, z0=0)\n  | add(cyl({f(R_NOSE)}, {f(L_NOSE + 0.02)}, segs=48, z0={f(L_BODY - 0.01)}))"
            f"\n  | add(cyl({f(R_SOL)}, {f(L_SOL)}, segs=48, at=({f(xs)}, 0, 0), z0=4))"
            f"\n  | add(cyl(2.0, 6.0, segs=24, at=({f(xs)}, 0, 0), z0={f(4 + L_SOL - 0.01)}))"
            f"\n  | add(cyl(10.0, 3.0, segs=48, z0={f(L_BODY + L_NOSE - 0.01)}) | cut(cyl(6, 4, segs=48, z0={f(L_BODY + L_NOSE - 0.02)})))")


def bracket_body():
    """w ukladzie sceny (os x), potem obrocony do druku"""
    xa, xb = BR_X
    L = xb - xa
    xm = (xa + xb) / 2
    h = 24.0
    return (f"box({f(L)}, {f(ST_Y - BR_Y0 + 1.0)}, {f(h)}, at=({f(xm)}, {f((BR_Y0 + ST_Y + 1.0) / 2)}, {f(AX_Z)}))"
            f"\n  | cut(cyl({f(BELL_RO + 0.4)}, {f(L + 2)}, segs=96, axis=x, at=({f(xm)}, 0, {f(AX_Z)})))"
            f"\n  | cut(cyl({f(R_BODY + 0.4)}, {f(L + 2)}, segs=64, axis=x, at=({f(xm)}, {f(ST_Y)}, {f(ST_Z)})))")


def starter_scene():
    return (f"rozrusznik = {starter_body()}\n  | rot(0, 90, 0) | move({f(ST_X0)}, {f(ST_Y)}, {f(ST_Z)}) | {STARTER}")


def bracket_scene():
    return f"uchwyt_rozrusznika = {bracket_body()}\n  | {BRK}"


def assembly(theta, eng=1):
    return m18.assembly(theta, eng) + "\n" + starter_scene() + "\n" + bracket_scene()


NOWE = ["rozrusznik", "uchwyt_rozrusznika"]
STYKI = m18.STYKI + [("uchwyt_rozrusznika", "dzwon"), ("uchwyt_rozrusznika", "rozrusznik")]


def print_parts():
    return {
        "rozrusznik": f'units("mm")\nrozrusznik = {starter_body()}\n  | {STARTER}',
        "uchwyt_rozrusznika": f'units("mm")\nuchwyt_rozrusznika = {bracket_body()}\n  | rot(0, -90, 0) | align_z0(0) | {BRK}',
    }
