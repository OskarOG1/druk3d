"""Silnik v1.11 (V8 90): lapy mocowania silnika (4 szt.): plyta przy scianie miski i podestu + stopa na stole z otworami Ø3,4 pod opcjonalne wkrety.
Baza: silnik-v110. Wymiary to zalozenia. Lapy ustalaja silnik bocznie (podest stoi na stole luzem), nie sa mocowaniem nosnym ani gumowym.
Uzycie: python3 narzedzia/osprzet.py stl silnik-v111 ; python3 narzedzia/osprzet.py test silnik-v111
"""
import importlib.util
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v110", _MY.parents[1] / "silnik-v110" / "model" / "generuj.py")
m110 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m110)
f = m110.f
LAP = 'mat("lapa_silnika", color=(0.55, 0.12, 0.1), roughness=0.5)'
WALL_Y = 43.5                       # sciana miski i podestu
Z0, Z1 = -24.0, 21.0                # plyta od stolu do gory miski (21,6)
T = 6.0                             # grubosc plyty i stopy
W = 24.0                            # szerokosc w x
FOOT_L = 30.0                       # stopa od sciany na zewnatrz
XS = [-100.0, 95.0]
HOLE_R = 1.7


def lap_body(sgn, x):
    """sgn=+1: strona P (y>0), -1: L"""
    pad_y = sgn * (WALL_Y + T / 2)
    foot_y = sgn * (WALL_Y + FOOT_L / 2)
    holes = ", ".join(f"({f(x + dx)}, {f(sgn * (WALL_Y + FOOT_L - 8))}, {f(Z0 + T / 2)})" for dx in (-6, 6))
    return (f"box({f(W)}, {f(T)}, {f(Z1 - Z0)}, at=({f(x)}, {f(pad_y)}, {f((Z0 + Z1) / 2)}))"
            f"\n  | add(box({f(W)}, {f(FOOT_L)}, {f(T)}, at=({f(x)}, {f(foot_y)}, {f(Z0 + T / 2)})))"
            f"\n  | cut(cyl({f(HOLE_R)}, {f(T + 2)}, segs=24, at=[{holes}]))")


def parts_scene():
    s = []
    for side, sgn in (("L", -1), ("P", 1)):
        for k, x in enumerate(XS):
            s.append(f"lapa_{side}_{k + 1} = {lap_body(sgn, x)}\n  | {LAP}")
    return s


def assembly(theta, eng=1):
    return m110.assembly(theta, eng) + "\n" + "\n".join(parts_scene())


DODATKI = m110.DODATKI
NOWE = ["lapa_*"]
STYKI = m110.STYKI + [("lapa_*", "miska"), ("lapa_*", "podest_silnika")]


def print_parts():
    return {f"lapa_{side}": f'units("mm")\nlapa_{side} = {lap_body(sgn, 0.0)}\n  | rot(0, -90, 0) | align_z0(0) | {LAP}'
            for side, sgn in (("L", -1), ("P", 1))}
