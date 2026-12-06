"""Silnik v1.13 (V8 90): korbka z galka poza osprzetem (x=236) i stojak chlodnicy odsuniety o DX = 71 mm.
Baza: silnik-v112. Wymaganie Oga (6.12): pelny obrot jednym chwytem, wolna przestrzen ok. 40 mm wokol galki (palce i kostki).
Zmiany: trzpien korbki 113,5 mm (z kolkiem stalowym Ø4×120), galka kulista Ø16 w x=236 (za alternatorem, x<=199,5);
stojak (plyta, chlodnica, oslona + wentylator, waz gorny, waz dolny) przesuniety o DX w +X, aby czolo bylo wolne.
Przesuniete bez zmiany geometrii: chlodnica, oslona_wentylatora, wentylator, kolek_wentylatora. Nowe STL: korbka, plyta_stojaka, waz_gorny, waz_dolny.
Uzycie: python3 narzedzia/osprzet.py stl silnik-v113 ; python3 narzedzia/osprzet.py test silnik-v113
"""
import importlib.util
import math
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v112", _MY.parents[1] / "silnik-v112" / "model" / "generuj.py")
m112 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m112)
m111 = m112.m111
m15 = m111.m110.m19.m18.m15
m14 = m15.m14
g1, f, pts = m112.g1, m112.f, m112.pts
DX = 71.0
KNOB_R = 8.0
X_KNOB = 236.0
STEM_R = 4.5
ROD_L = 120.0

# --- stojak chlodnicy przesuniety o DX ---
m14.PL_X1 += DX
m14.RAD_X = tuple(x + DX for x in m14.RAD_X)
m14.SH_X = tuple(x + DX for x in m14.SH_X)
m14.HOSE_X = (m14.HOSE_X[0], m14.HOSE_X[1] + DX)
m14.ELB_X = tuple(x + DX for x in m14.ELB_X)
m15.LH_X1 = m14.RAD_X[0]
# waz dolny nisko, na plycie stojaka, y 50..60 (>=40 mm od galki); pion przy pompie jak w v1.5
m15.LH_Y = (50.0, 60.0)
m15.LH_Z = (-16.0, -4.0)

# --- korbka z galka ---
STEM = X_KNOB - (112.5 + g1.HEX_LEN)          # 113,5
m112.STEM = STEM


def part_arm():
    rh = (g1.HEX + g1.CLR_HEX) / (2 * math.cos(math.pi / 6))
    top = g1.HEX_LEN + STEM
    return "\n".join([
        f'korbka = extrude2d({pts(g1.ARMP)}, 0, {f(g1.HEX_LEN)})',
        f'  | cut(cyl({f(rh)}, 30, segs=6))',
        f'  | add(cyl({f(STEM_R)}, {f(STEM + 0.02)}, segs=48, at=({f(g1.ARM)}, 0, 0), z0={f(g1.HEX_LEN - 0.02)}))',
        f'  | add(sphere({f(KNOB_R)}) | move({f(g1.ARM)}, 0, {f(top)}))',
        f'  | cut(cyl({f(m112.ROD_HOLE_D / 2)}, {f(top - 1.5 + 0.01)}, segs=32, at=({f(g1.ARM)}, 0, 0), z0=-0.01))',
        f'  | {g1.PLA2}'])


g1.part_arm = part_arm


def assembly(theta, eng=1):
    return m111.assembly(theta, eng)


DODATKI = m111.DODATKI
NOWE = ["korbka", "plyta_stojaka", "waz_gorny", "waz_dolny", "chlodnica", "oslona_wentylatora", "wentylator", "kolek_wentylatora"]
STYKI = m111.STYKI + [("korbka", "wal_prawa_korbka_*"), ("plyta_stojaka", "chlodnica"), ("plyta_stojaka", "waz_dolny"), ("plyta_stojaka", "oslona_wentylatora"),
                       ("plyta_stojaka", "podstawka_alternatora"), ("waz_gorny", "chlodnica"), ("waz_gorny", "obudowa_termostatu"),
                       ("waz_dolny", "chlodnica"), ("waz_dolny", "pompa_wody"), ("oslona_wentylatora", "chlodnica"), ("oslona_wentylatora", "wentylator"),
                       ("oslona_wentylatora", "kolek_wentylatora"), ("wentylator", "kolek_wentylatora"), ("oslona_wentylatora", "waz_dolny"),
                       ("waz_dolny", "plyta_pompy"), ("waz_dolny", "kolo_pompy")]


def print_parts():
    p = m14.print_parts()
    out = {"korbka": 'units("mm")\n' + part_arm(),
           "plyta_stojaka": p["plyta_stojaka"], "waz_gorny": p["waz_gorny"]}
    lp = m15.print_parts()
    out["waz_dolny"] = lp["waz_dolny"]
    return out
