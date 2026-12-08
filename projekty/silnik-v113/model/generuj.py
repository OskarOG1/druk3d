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
STEM_R = 6.0
HALF_T = 7.5
ROD_L = 120.0
M3_HOLE_R = 1.5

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

# --- korbka z galka (Etap 3: druk poziomy XY w PETG, zebro usztywniajace + retencja M3) ---
STEM = X_KNOB - (112.5 + g1.HEX_LEN)          # 113,5
m112.STEM = STEM


def _teardrop_neg_y(cx, cy, r, n=20):
    """Profil kropelkowy (wierzcholek 45 st. w -y, czyli +Z_print po rot(-90,0,0))."""
    a0, a1 = -45.0, 225.0
    poly = [
        (round(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), 4),
         round(cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), 4))
        for i in range(n + 1)
    ]
    poly.append((round(cx, 4), round(cy - r * math.sqrt(2.0), 4)))
    return poly


def _hex_teardrop_neg_y(rh):
    """Szesciokat AF=8.2 z 45-stopniowym daszkiem nad gorna (w druku) scianka (-y)."""
    af_half = rh * math.sin(math.pi / 3.0)
    verts = [
        (round(rh * math.cos(math.radians(a)), 4), round(rh * math.sin(math.radians(a)), 4))
        for a in (0, 60, 120, 180, 240)
    ]
    verts.append((0.0, round(-af_half - rh * 0.5, 4)))
    verts.append((round(rh * math.cos(math.radians(300)), 4), round(rh * math.sin(math.radians(300)), 4)))
    return verts


def _crank_profile_xz(top):
    """Jednolity obrys 2D korbki w plaszczyznie ramienia i trzpienia (XZ) z zebrem i galka Ø16."""
    dx_out = 5.5   # ARM + 5.5 = 27.5 mm (bezpieczny luz do paska i pompy wody)
    dx_in = 5.5    # ARM - 5.5 = 16.5 mm (symetryczna szyjka 11.0 mm)
    ang_r = math.degrees(math.atan2(-math.sqrt(KNOB_R**2 - dx_out**2), dx_out))
    ang_l = math.degrees(math.atan2(-math.sqrt(KNOB_R**2 - dx_in**2), -dx_in)) + 360.0
    n_knob = 32
    knob_arc = [
        (round(g1.ARM + KNOB_R * math.cos(math.radians(ang_r + (ang_l - ang_r) * i / n_knob)), 4),
         round(top + KNOB_R * math.sin(math.radians(ang_r + (ang_l - ang_r) * i / n_knob)), 4))
        for i in range(n_knob + 1)
    ]
    return [
        (-9.0, 0.0),
        (g1.ARM + dx_out, 0.0),
    ] + knob_arc + [
        (g1.ARM - dx_in, 96.0),
        (11.0, 72.0),
        (0.0, 32.0),
        (-9.0, 12.0),
    ]


def part_arm():
    rh = (g1.HEX + g1.CLR_HEX) / (2 * math.cos(math.pi / 6))
    top = g1.HEX_LEN + STEM
    prof = _crank_profile_xz(top)
    hex_poly = _hex_teardrop_neg_y(rh)
    pin_poly = _teardrop_neg_y(g1.ARM, 0.0, m112.ROD_HOLE_D / 2, n=20)
    return "\n".join([
        f'korbka = extrude2d({pts(prof)}, {f(-HALF_T)}, {f(HALF_T)}) | rot(90, 0, 0)',
        f'  | cut(extrude2d({pts(hex_poly)}, -0.05, {f(g1.HEX_LEN + 0.5)}))',
        f'  | cut(extrude2d({pts(pin_poly)}, -0.05, {f(top - 1.5)}))',
        f'  | cut(cyl({f(M3_HOLE_R)}, 5.5, segs=20, axis=y, at=(0, {f(HALF_T - 1.2)}, {f(g1.HEX_LEN / 2)})))',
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
    out = {"korbka": 'units("mm")\n' + part_arm() + '\n  | rot(-90, 0, 0) | align_z0(0)',
           "plyta_stojaka": p["plyta_stojaka"], "waz_gorny": p["waz_gorny"]}
    lp = m15.print_parts()
    out["waz_dolny"] = lp["waz_dolny"]
    return out
