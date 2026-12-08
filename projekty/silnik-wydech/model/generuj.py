"""Uklad wydechowy V8 (v1.3): 2 kolektory zbiorcze (4 rury 45 st. z kolnierzami przy kolektorach wydechowych v1.3), 2 tlumiki, podpory na stole.
Nie zmienia plikow silnika. Wspolrzedne jak silnik v1.2/v1.3 (os walu x, z=46, stol z=-24). Nic nie wydrukowano: wymiary to zalozenia.
Uzycie: python3 projekty/silnik-wydech/model/generuj.py [forma.mjs] [katalog_wyjsciowy]
Rury wychodza ze sciany kolektora wydechowego (dolna zewnetrzna sciana romba 22,6 mm), 45 st. w dol i na zewnatrz, do rury zbiorczej
rownoleglej do walu; rura zbiorcza biegnie w strone -X (dzwon/skrzynia), tam wpina sie tlumik. Bez mocowan do silnika (kolnierz opiera sie o kolektor).
"""
import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


m13 = _load("gen_v13", ROOT / "projekty" / "silnik-v13" / "model" / "generuj.py")
m15 = _load("gen_v15", ROOT / "projekty" / "silnik-v15" / "model" / "generuj.py")   # silnik v1.5 (do testu kolizji)
f, g1, XC, XOFF = m13.f, m13.g1, m13.XC, m13.XOFF
PLA1, PLA2, PLA3 = g1.PLA1, g1.PLA2, g1.PLA3
pts = g1.pts
MAPX = m13.MAPX
TABLE_Z = m13.m12.TABLE_Z
EXH = 'mat("wydech", color=(0.50, 0.50, 0.53), metallic=0.6, roughness=0.4)'
EXH2 = 'mat("tlumik", color=(0.30, 0.31, 0.34), metallic=0.5, roughness=0.45)'

# kolektor wydechowy v1.3: romb 22,63 mm, srodek (|y|, z) = (90,51, 88,43); dolna zewnetrzna sciana
M_Y, M_Z, M_HD = 90.51, 88.43, 11.31
F_Y, F_Z = M_Y + M_HD / 2, M_Z - M_HD / 2          # srodek dolnej zewnetrznej sciany: (96,16, 82,77)
DIR = 1 / math.sqrt(2)
GAP = 0.3
STUB_R, STUB_RI, STUB_L = 8.0, 5.0, 30.0         # rura 45 st.: O16/O10, do osi rury zbiorczej
FL_R, FL_T = 12.0, 3.0
COL_R, COL_RI = 12.0, 9.0                         # rura zbiorcza O24 / gniazdo O18
BORE_R = 7.5                                      # kanal O15 (lza)
C_Y, C_Z = F_Y + STUB_L * DIR, F_Z - STUB_L * DIR  # os rury zbiorczej: (117,37, 61,56)
SPIG_R = 8.8                                      # czop tlumika w rurze zbiorczej (luz 0,2 na promien)
MUF_R, MUF_TAIL, MUF_CONE, MUF_BODY, MUF_L = 30.0, 12.0, 18.0, 64.0, 124.0
SPIG_L = 12.0
POST_T = 14.0
PINR = 2.0
BLK_Y = 82.73                     # zewnetrzna sciana bloku V (|y|)
BAR_Z, BAR_H, BAR_W = 66.0, 8.0, 9.0   # zastrzal do bloku: poziomy, pod kolektorem wydechowym (jego dol z=77)
FLANK_C = 13.5                    # skosna dolna sciana bloku V: z = |y| + 13,5
BLK_R, RING_T, RING_W, RING_T0 = 23.0, 3.0, 12.0, 40.0   # opaska: promien cylindra bloku, grubosc, szerokosc, polozenie wzdluz osi (os cylindra: z = |y| + 46)
PAD_T, PAD_S = 3.0, 12.0          # plytka klejona do sciany bloku (luz 0,3 mm na klej)
BAR_STUBS = (1, 2)                # zastrzaly przy rurach 2 i 3: tam leza osie cylindrow bloku (sciana bloku plaska tylko na osi, +-6 mm)


def sg(side):
    return -1 if side == "L" else 1


def stub_xs(side):
    return [xc + (-XOFF if side == "L" else XOFF) for xc in XC]


def col_x(side):
    xs = stub_xs(side)
    return min(xs) - 10.0, max(xs) + 10.0


def muf_x0(side):
    return col_x(side)[0] + SPIG_L - MUF_L - 0.3   # 0,3 mm luzu przy kolnierzu rury zbiorczej


def vclip(side, x):
    """Kolnierz V: wsuwa sie na zewnetrzna krawedz (90 st.) kolektora wydechowego, obejmuje obie zewnetrzne sciany (luz 0,3 mm), grubosc 2,5 mm."""
    s = sg(side)
    t, La, cl = 2.5, 9.0, GAP
    O = (s * (M_Y + M_HD), M_Z)                                   # zewnetrzna krawedz romba
    u = (s * 1.0, 0.0)
    d1 = (-s * DIR, -DIR)                                          # wzdluz dolnej zewnetrznej sciany od krawedzi
    d2 = (-s * DIR, DIR)                                           # wzdluz gornej zewnetrznej sciany
    n1 = (s * DIR, -DIR)
    n2 = (s * DIR, DIR)
    P0 = (O[0] + u[0] * cl / DIR, O[1])
    P1 = (P0[0] + La * d1[0], P0[1] + La * d1[1])
    P2 = (P0[0] + La * d2[0], P0[1] + La * d2[1])
    Q0 = (P0[0] + u[0] * t / DIR, P0[1])
    Q1 = (P1[0] + t * n1[0], P1[1] + t * n1[1])
    Q2 = (P2[0] + t * n2[0], P2[1] + t * n2[1])
    poly = [P1, P0, P2, Q2, Q0, Q1]
    return f'extrude2d({pts([(round(p[0], 4), round(p[1], 4)) for p in poly])}, -7, 7) {MAPX} | move({f(x)}, 0, 0)'


def part_collector(side):
    s = sg(side)
    xlo, xhi = col_x(side)
    L = xhi - xlo
    ang = -135.0 * s
    cy = s * C_Y
    out = [f'kolektor_zbiorczy_{side} = cyl({f(COL_R)}, {f(L)}, segs=64, axis=x, at=({f((xlo + xhi) / 2)}, {f(cy)}, {f(C_Z)}))']
    for x in stub_xs(side):
        out.append(f'  | add(cyl({f(STUB_R)}, {f(STUB_L)}, segs=48, z0={f(GAP)}) | rot({f(ang)}, 0, 0) | move({f(x)}, {f(s * F_Y)}, {f(F_Z)}))')
        out.append(f'  | add({vclip(side, x)})')
    for i in BAR_STUBS:
        x = stub_xs(side)[i]
        # opaska: pol-pierscien pod cylindrem bloku (os cylindra przez (|y|=t, z=46+t)), luz 0,3 mm
        ri, ro = BLK_R + 0.3, BLK_R + 0.3 + RING_T
        t = RING_T0
        cy_, cz_ = t, 46.0 + t
        out.append(f'  | add((cyl({f(ro)}, {f(RING_W)}, segs=96) | cut(cyl({f(ri)}, {f(RING_W + 2)}, segs=96)) | cut(box(200, 200, 100, at=(0, {f(-100.0 * s)}, 0)))) | rot({f(-45.0 * s)}, 0, 0) | move({f(x)}, {f(s * cy_)}, {f(cz_)}))')
        # ramie: od dolu opaski poziomo do rury zbiorczej (wysokosc osi rury)
        yb = cy_ + (ri + RING_T / 2) * DIR
        zb = cz_ - (ri + RING_T / 2) * DIR
        zfoot = C_Z - COL_R + 3.5                       # plaszczyzna stopy w druku (rura lezy na stopie)
        zt = zb + BAR_H / 2
        out.append(f'  | add(box({f(BAR_W)}, {f(C_Y - yb + 6.0)}, {f(zt - zfoot)}, at=({f(x)}, {f(s * (yb + C_Y + 6.0) / 2)}, {f((zt + zfoot) / 2)})))   # zebro od stopy: bez nawisu pod ramieniem')
    # gniazdo okragle O18 na czop tlumika (14 mm), dalej pelna bryla (wizualnie; kanal wymagalby mostkowania stropu)
    out.append(f'  | cut(cyl({f(COL_RI)}, 15.0, segs=48, axis=x, at=({f(xlo + 6.5)}, {f(cy)}, {f(C_Z)})))')
    out.append(f'  | cut(cyl({f(PINR)}, 30, segs=32, at=({f(xlo + 6.5)}, {f(cy)}, {f(C_Z)})))   # kolek 4x28 przez czop tlumika')
    for x in stub_xs(side):
        out.append(f'  | cut(cyl({f(STUB_RI)}, 7.5, segs=32, z0=-0.5) | rot({f(ang)}, 0, 0) | move({f(x)}, {f(s * F_Y)}, {f(F_Z)}))')
    out.append(f'  | {EXH}')
    return "\n".join(out)


def part_muffler(name="tlumik"):
    c1 = MUF_TAIL + MUF_CONE
    c2 = c1 + MUF_BODY
    c3 = c2 + MUF_CONE
    prof = [(MUF_TAIL, 0), (MUF_TAIL, MUF_TAIL), (MUF_R, c1), (MUF_R, c2), (MUF_TAIL, c3), (SPIG_R, c3), (SPIG_R, MUF_L)]
    # rura przelotowa przez tlumik (wizualnie: otwor wylotowy)
    zp = MUF_L - 5.2
    return "\n".join([f'{name} = revolve({prof}, segs=64)', f'  | cut(cyl(5, 14, segs=32, z0=-1))',
                      f'  | cut(cyl({f(PINR)}, 30, segs=32, axis=y, at=(0, 0, {f(zp)})))', f'  | {EXH2}'])


def place_muffler(side, name):
    return part_muffler(name) + f'\n  {MAPX} | move({f(muf_x0(side))}, {f(sg(side) * C_Y)}, {f(C_Z)})'


def part_post(name, xp, yc, zc, r, tag):
    """podpora na stole: stopa, zebro, kolyska pod walec o promieniu r (os w (yc, zc))."""
    z_top = zc
    z_bot_blk = zc - r - 8.0
    zf = TABLE_Z
    w = 2 * r + 10.0
    return "\n".join([
        f'{name} = box({f(POST_T)}, 46, 4, at=({f(xp)}, {f(yc)}, {f(zf + 2)}))',
        f'  | add(box({f(POST_T)}, 12, {f(z_bot_blk - zf - 3.9)}, at=({f(xp)}, {f(yc)}, {f((z_bot_blk + zf + 3.9) / 2)})))',
        f'  | add(box({f(POST_T)}, {f(w)}, {f(z_top - z_bot_blk)}, at=({f(xp)}, {f(yc)}, {f((z_top + z_bot_blk) / 2)})))',
        f'  | cut(cyl({f(r + 0.2)}, {f(POST_T + 2)}, segs=64, axis=x, at=({f(xp)}, {f(yc)}, {f(zc)})))',
        f'  | {PLA1}'])


def part_post_cone(name, xp, yc, zc, mx, th=10.0):
    """podpora z kolyska o profilu stozka tlumika (+0,3 mm): blokuje tlumik w osi X. mx = x poczatku tlumika wzgledem srodka podpory."""
    c1 = MUF_TAIL + MUF_CONE
    c2 = c1 + MUF_BODY
    c3 = c2 + MUF_CONE
    o = 0.3
    prof = [(0, -5), (MUF_TAIL + o, -5), (MUF_TAIL + o, MUF_TAIL), (MUF_R + o, c1), (MUF_R + o, c2), (MUF_TAIL + o, c3), (MUF_TAIL + o, c3 + 5), (0, c3 + 5)]
    z_bot = zc - MUF_R - 8.0
    zf = TABLE_Z
    w = 2 * MUF_R + 10.0
    return "\n".join([
        f'{name} = box({f(th)}, 46, 4, at=({f(xp)}, {f(yc)}, {f(zf + 2)}))',
        f'  | add(box({f(th)}, 12, {f(z_bot - zf - 3.9)}, at=({f(xp)}, {f(yc)}, {f((z_bot + zf + 3.9) / 2)})))',
        f'  | add(box({f(th)}, {f(w)}, {f(zc - z_bot)}, at=({f(xp)}, {f(yc)}, {f((zc + z_bot) / 2)})))',
        f'  | cut(revolve({prof}, segs=64) {MAPX} | move({f(xp + mx)}, {f(yc)}, {f(zc)}))',
        f'  | {PLA1}'])


CONE_Z = (MUF_TAIL + MUF_CONE / 2, MUF_TAIL + MUF_CONE + MUF_BODY + MUF_CONE / 2)   # srodki stozkow (lokalnie)


def posts(side):
    s = sg(side)
    yc = s * C_Y
    x0 = muf_x0(side)
    return [("podpora_rury_" + side + "1", -60.0, yc, C_Z, COL_R),
            ("podpora_rury_" + side + "2", 60.0, yc, C_Z, COL_R),
            ("podpora_tlumika_" + side, x0 + MUF_TAIL + MUF_CONE + MUF_BODY / 2, yc, C_Z, MUF_R)]


def pin(side):
    xlo = col_x(side)[0]
    return (f'kolek_tlumika_{side} = cyl(1.9, 28, segs=32, at=({f(xlo + 6.5)}, {f(sg(side) * C_Y)}, {f(C_Z)}))\n'
            f'  | mat("stal", color=(0.7, 0.7, 0.72), metallic=0.9, roughness=0.3)')


def scene():
    s = []
    for side in ("L", "P"):
        s.append(part_collector(side))
        s.append(pin(side))
        s.append(place_muffler(side, f"tlumik_{side}"))
        for n, xp, yc, zc, r in posts(side):
            s.append(part_post(n, xp, yc, zc, r, side))
        for k, cz in enumerate(CONE_Z):
            xp = muf_x0(side) + cz
            s.append(part_post_cone(f"podpora_stozek_{side}{k + 1}", xp, sg(side) * C_Y, C_Z, -cz))
    return s


def print_parts():
    # kolektor drukowany w pozycji montazowej: rura zbiorcza na plaskiej stopie (3,5 mm sciete od dolu), rury 45 st. w gore
    flip = f'\n  | cut(box(600, 600, 20, at=(0, 0, {f(C_Z - COL_R - 10 + 3.5)}))) | align_z0(0)   # plaska stopa: rura lezy bez nawisu'
    p = {"kolektor_zbiorczy_L": part_collector("L") + flip,
         "kolektor_zbiorczy_P": part_collector("P") + flip,
         "tlumik": part_muffler("tlumik"),
         "podpora_rury": part_post("podpora_rury", 0.0, 0.0, C_Z, COL_R, "x") + '\n  | rot(0, 90, 0) | align_z0(0)',
         "podpora_stozek": part_post_cone("podpora_stozek", 0.0, 0.0, C_Z, -CONE_Z[0]) + '\n  | rot(0, -90, 0) | align_z0(0)',
         "podpora_tlumika": part_post("podpora_tlumika", 0.0, 0.0, C_Z, MUF_R, "x") + '\n  | rot(0, 90, 0) | align_z0(0)'}
    return {k: 'units("mm")\n' + v for k, v in p.items()}


def main(out_dir=None):
    forma = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / ".narzedzia/forma/package/bin/forma.mjs")
    out = Path(out_dir) if out_dir else HERE.parent / "wyjscie"
    for d in ("stl", "skrypty", "podglad", "zlozenie"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for name, sc in print_parts().items():
        (out / "skrypty" / f"{name}.forma").write_text(sc)
        print(f"--- {name}\n{g1.run(forma, sc, ['--scene', '--out', str(out / 'stl' / f'{name}.stl')], out).strip()[:300]}")


if __name__ == "__main__":
    main()
