"""Silnik v1.8 (V8 90): filtr oleju (L), pompa paliwa (P), odpowietrzenia pokryw zaworow (2, z wezami do obudowy filtra powietrza).
Baza: silnik-v17. Atrapy, nieruchome, bez elektryki. Wymiary to zalozenia (skala ok. 0,3 prawdziwego V8).
Filtr i pompa stoja na bocznych scianach miski (y=+-43,5), osie poziome (wzdluz y), klejone. Odpowietrzenia stoja na gorze pokryw zaworow
(uklad banku, z_l=179,5), waz poziomy w osi y_l do bocznej sciany filtra powietrza.
Uzycie: python3 narzedzia/osprzet.py stl silnik-v18 ; python3 narzedzia/osprzet.py test silnik-v18
"""
import importlib.util
import math
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v17", _MY.parents[1] / "silnik-v17" / "model" / "generuj.py")
m16 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m16)
m15, m13, m3, f = m16.m15, m16.m13, m16.m3, m16.f
DARK, GREY = m13.DARK, m13.GREY
OIL = 'mat("filtr_oleju", color=(0.12, 0.25, 0.65), roughness=0.4)'
FUEL = 'mat("pompa_paliwa", color=(0.45, 0.47, 0.5), metallic=0.4, roughness=0.5)'
HOSE = 'mat("waz_odpowietrzenia", color=(0.1, 0.1, 0.12), roughness=0.7)'
PAN_Y, PAN_Z = 43.5, 9.0            # sciana miski (y), os filtra/pompy (z)
OIL_X, FUEL_X = 60.0, 60.0
COVER_TOP = 179.5                   # gora pokrywy zaworow (z_l)
BR_X, BR_Y = 0.0, 16.0              # odpowietrzenie na pokrywie (x_l, y_l)
BR_R, BR_H = 7.0, 13.5
HOSE_Z, HOSE_R, HOSE_RI = 189.5, 2.5, 1.5
AX_Z = m13.AX_Z


def oil_filter_body():
    """os z, podstawa (boss) w z=0; przejscia stozkowe 45 st. bez plaskich progow."""
    return ("cone(9, 13, 4.04, segs=64) | align_z0(0)"
            "\n  | add(cyl(13, 25.0, segs=64, z0=4.0))"
            "\n  | add(cone(13, 13.8, 0.84, segs=64) | align_z0(4.18))"
            "\n  | add(cyl(13.8, 2.5, segs=64, z0=5.0))"
            "\n  | add(cone(13, 9, 4.0, segs=64) | align_z0(28.98))"
            "\n  | add(cyl(3.5, 2.0, segs=6, z0=32.97))")


def fuel_pump_body():
    lever = "extrude2d([(0, 1.0), (8.5, 1.0), (14.0, 6.5), (14.0, 9.5), (0, 9.5)], -1.5, 1.5) | rot(0, 90, 0) | rot(90, 0, 0)"
    return ("cyl(8, 1.02, segs=48, z0=0)"
            "\n  | add(cone(8, 10, 2.04, segs=48) | align_z0(1.0))"
            "\n  | add(cyl(10, 11.0, segs=48, z0=3.0))"
            "\n  | add(cone(10, 11.5, 1.54, segs=48) | align_z0(12.48))"
            "\n  | add(cyl(11.5, 2.5, segs=48, z0=13.98))"
            "\n  | add(cyl(8.5, 8, segs=48, z0=16.46))"
            "\n  | add(cyl(2.5, 10, segs=24, axis=x, at=[(-6, 0, 22), (6, 0, 22)]))"
            f"\n  | add({lever})")


def side_part(name, body, mat, x, sgn):
    rot = "rot(90, 0, 0)" if sgn < 0 else "rot(-90, 0, 0)"
    return f'{name} = {body}\n  | {rot} | move({f(x)}, {f(sgn * PAN_Y)}, {f(PAN_Z)}) | {mat}'


def breather_body():
    return (f"cyl({f(BR_R)}, {f(BR_H)}, segs=48, z0=0)\n  | add(cyl({f(BR_R + 1)}, 2.0, segs=48, z0={f(BR_H - 2.0 - 0.0)}))\n"
            f"  | add(cyl(3.0, 2.0, segs=24, z0={f(BR_H - 0.02)}))")


def hose_body(y1):
    """waz od odpowietrzenia (os y_l) do sciany filtra powietrza; lokalnie w ukladzie banku"""
    L = y1 - BR_Y
    return (f"cyl({f(HOSE_R)}, {f(L)}, segs=32, axis=y, at=({f(BR_X)}, {f(BR_Y + L / 2)}, {f(HOSE_Z)}))"
            f" | cut(cyl({f(HOSE_RI)}, {f(L + 2)}, segs=24, axis=y, at=({f(BR_X)}, {f(BR_Y + L / 2)}, {f(HOSE_Z)})))")


# ściana filtra powietrza (R=50 wokol (0,0)) w ukladzie banku: punkt (y=-50, z=199,4)
FILT_YL = (-math.sqrt(50.0 ** 2 - (3.25) ** 2) + (HOSE_Z + 0 - AX_Z) * 0 + 0)  # tylko szkic


def filt_y1(side):
    """y_l, przy ktorym waz (os w z_l=HOSE_Z) styka sie z walcem filtra powietrza R=50, x_global = -+3,25"""
    # punkt globalny na walcu filtra: |y| = sqrt(50^2 - x^2); z = zawartosc z hose: wyznaczamy numerycznie przez przeciecie prostej z_l=HOSE_Z
    s = math.sqrt(0.5)
    ygl = math.sqrt(50.0 ** 2 - 3.25 ** 2)
    # prosta w ukladzie banku: z_l=HOSE_Z => (-gy + gz_rel)*s = HOSE_Z-AX_Z, gdzie gy=-ygl
    gzrel = (HOSE_Z - AX_Z) / s - ygl
    return (-ygl + gzrel) * s * 0 + (-ygl + gzrel) * s  # y_l = (gy+gz_rel)*s


def parts_scene():
    s = [side_part("filtr_oleju", oil_filter_body(), OIL, OIL_X, -1), side_part("pompa_paliwa", fuel_pump_body(), FUEL, FUEL_X, +1)]
    y1 = filt_y1("L") - 0.5
    for side in ("L", "P"):
        s.append(m3.place(side, f'odpowietrzenie_{side} = {breather_body()}\n  | move({f(BR_X)}, {f(BR_Y)}, {f(COVER_TOP)}) | {DARK}'))
        s.append(m3.place(side, f'waz_odpowietrzenia_{side} = {hose_body(y1)}\n  | {HOSE}'))
    return s


def assembly(theta, eng=1):
    return m16.assembly(theta, eng) + "\n" + "\n".join(parts_scene())


NOWE = ["filtr_oleju", "pompa_paliwa", "odpowietrzenie_*", "waz_odpowietrzenia_*"]
STYKI = m16.STYKI + [("filtr_oleju", "miska"), ("pompa_paliwa", "miska"), ("odpowietrzenie_*", "pokrywa_zaworow_*"),
                      ("waz_odpowietrzenia_*", "odpowietrzenie_*"), ("waz_odpowietrzenia_*", "filtr_powietrza")]


def print_parts():
    y1 = filt_y1("L") - 0.5
    return {
        "filtr_oleju": f'units("mm")\nfiltr_oleju = {oil_filter_body()}\n  | {OIL}',
        "pompa_paliwa": f'units("mm")\npompa_paliwa = {fuel_pump_body()}\n  | {FUEL}',
        "odpowietrzenie": f'units("mm")\nodpowietrzenie = {breather_body()}\n  | {DARK}',
        "waz_odpowietrzenia": f'units("mm")\nwaz_odpowietrzenia = {hose_body(y1)}\n  | rot(0, 0, 0) | align_z0(0) | {HOSE}'.replace(" | rot(0, 0, 0)", ""),
    }
