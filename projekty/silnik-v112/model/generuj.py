"""Silnik v1.12 (V8 90): dluzszy trzpien korbki (+25 mm wzgledem v1.6, razem 65 mm) i stalowy kolek Ø4 w srodku trzpienia.
Baza: silnik-v111. Kulka rączki w x=187,5 (bylo 162,5), 25 mm przed oslona wentylatora (x=213). Zmienia sie tylko czesc korbka.
Kolek stalowy Ø4×70 (kupny) wchodzi od tylu (strona silnika) do otworu Ø4,2, konczy sie 1 mm od tylnej plaszczyzny.
Uzycie: python3 narzedzia/osprzet.py stl silnik-v112 ; python3 narzedzia/osprzet.py test silnik-v112
"""
import importlib.util
import math
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v111", _MY.parents[1] / "silnik-v111" / "model" / "generuj.py")
m111 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m111)
g1 = m111.m110.m19.m13.g1
f, pts = g1.f, g1.pts
EXTRA = 40.0
STEM = 25.0 + EXTRA            # 65 mm
ROD_D, ROD_HOLE_D = 4.0, 4.2
ROD_L = 70.0


def part_arm():
    rh = (g1.HEX + g1.CLR_HEX) / (2 * math.cos(math.pi / 6))
    top = g1.HEX_LEN + STEM
    return "\n".join([
        f'korbka = extrude2d({pts(g1.ARMP)}, 0, {f(g1.HEX_LEN)})',
        f'  | cut(cyl({f(rh)}, 30, segs=6))',
        f'  | add(cyl(4.5, {f(STEM + 0.02)}, segs=48, at=({f(g1.ARM)}, 0, 0), z0={f(g1.HEX_LEN - 0.02)}))',
        f'  | add(sphere(4.5) | move({f(g1.ARM)}, 0, {f(top)}))',
        f'  | cut(cyl({f(ROD_HOLE_D / 2)}, {f(top - 1.5 + 0.01)}, segs=32, at=({f(g1.ARM)}, 0, 0), z0=-0.01))',
        f'  | {g1.PLA2}'])


g1.part_arm = part_arm


def assembly(theta, eng=1):
    return m111.assembly(theta, eng)


DODATKI = m111.DODATKI
NOWE = ["korbka"]
STYKI = m111.STYKI + [("korbka", "wal_prawa_korbka_*")]


def print_parts():
    return {"korbka": 'units("mm")\n' + part_arm()}
