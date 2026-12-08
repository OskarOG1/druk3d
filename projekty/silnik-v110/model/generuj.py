"""Silnik v1.10 (V8 90): wal napedowy za tarcza wyjsciowa skrzyni (atrapa), podpora na stole.
Baza: silnik-v19. Wymiary to zalozenia. Napeda dalej korbka; wal napedowy obraca sie razem z tarcza wyjsciowa (2 kolki Ø5,6 w otworach Ø6 tarczy).
Czesci wału mocowane w ukladzie tarczy wyjsciowej (powtarzaja jej ruch ze sceny skrzyni), wiec test kolizji uwzglednia ich obrot.
Uzycie: python3 narzedzia/osprzet.py stl silnik-v110 ; python3 narzedzia/osprzet.py test silnik-v110
"""
import importlib.util
import re
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v19", _MY.parents[1] / "silnik-v19" / "model" / "generuj.py")
m19 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m19)
f = m19.f
SHAFT = 'mat("wal_napedowy", color=(0.25, 0.26, 0.3), metallic=0.5, roughness=0.5)'
PIN = 'mat("kolek_walu", color=(0.75, 0.75, 0.78), metallic=0.8, roughness=0.3)'
POST = 'mat("podpora_walu", color=(0.18, 0.18, 0.2), roughness=0.6)'
# uklad tarczy wyjsciowej: oś z, z=0 wewnetrzna plaszczyzna, z=4,7 zewnetrzna (skierowana na -x w scenie)
DISC_T = 4.7
FL_R, FL_T = 22.0, 4.5
HUB_R, HUB_H, SOCK_R, SOCK_D = 10.0, 10.0, 7.2, 12.0
PIN_R, PIN_X, PIN_Z0, PIN_Z1 = 3.0, 15.0, 0.8, DISC_T + FL_T - 0.8
HOLE_R = 3.0
TUBE_RO, TUBE_RI, TUBE_L = 7.0, 4.0, 150.0
POST_HOLE_R, POST_HOLE_Y = 1.6, 14.0
TUBE_Z0 = DISC_T + FL_T + HUB_H - SOCK_D + 1.0      # wsuniecie 11 mm w gniazdo
X_FACE = -391.55                                    # zewnetrzna plaszczyzna tarczy w scenie (-251.55 - 140.0)
POST_X = (-535.0, -525.0)
AX_Z, TABLE_Z = 46.0, -24.0
RING_R, RING_HOLE = 11.0, 7.6


def flange_body():
    return (f"cyl({f(FL_R)}, {f(FL_T)}, segs=96, z0={f(DISC_T)})\n  | add(cyl({f(HUB_R)}, {f(HUB_H + 0.02)}, segs=64, z0={f(DISC_T + FL_T - 0.01)}))"
            f"\n  | cut(cyl({f(SOCK_R)}, {f(SOCK_D + 0.01)}, segs=64, z0={f(DISC_T + FL_T + HUB_H - SOCK_D)}))"
            f"\n  | cut(cyl({f(HOLE_R)}, {f(FL_T + 2)}, segs=32, at=[({f(PIN_X)}, 0, {f(DISC_T + FL_T / 2)}), ({f(-PIN_X)}, 0, {f(DISC_T + FL_T / 2)})]))")


def pin_body():
    return f"cyl({f(PIN_R)}, {f(PIN_Z1 - PIN_Z0)}, segs=32, z0=0)"


def tube_body():
    return f"pipe({f(TUBE_RO)}, {f(TUBE_RI)}, {f(TUBE_L)}, segs=64, z0=0)"


def dodatki(sc):
    """czesci obracajace sie z tarcza wyjsciowa: powtarzamy jej transformacje (linie po materiale)"""
    blk = [b for b in re.split(r"(?m)^(?=[A-Za-z_]\w* = )", sc) if b.startswith("sk_tarcza_wyjsciowa = ")][0]
    lines = blk.rstrip("\n").split("\n")
    i = max(k for k, l in enumerate(lines) if "mat(" in l)
    suf = "\n".join(lines[i + 1:])
    out = [f"kolnierz_walu = {flange_body()}\n  | {SHAFT}\n{suf}",
           f"kolek_walu_1 = {pin_body()}\n  | move({f(PIN_X)}, 0, {f(PIN_Z0)}) | {PIN}\n{suf}",
           f"kolek_walu_2 = {pin_body()}\n  | move({f(-PIN_X)}, 0, {f(PIN_Z0)}) | {PIN}\n{suf}",
           f"rura_walu = {tube_body()}\n  | move(0, 0, {f(TUBE_Z0)}) | {SHAFT}\n{suf}"]
    return "\n".join(out)


def post_scene():
    xa, xb = POST_X
    L, xm = xb - xa, (xa + xb) / 2
    zf0, zf1 = TABLE_Z, TABLE_Z + 6.0
    zc1 = AX_Z - RING_R + 1.0
    foot_holes = ", ".join(f"({f(xm)}, {f(s * POST_HOLE_Y)}, {f((zf0 + zf1) / 2)})" for s in (-1, 1))
    return (f"podpora_walu = box({f(L)}, 40, 6, at=({f(xm)}, 0, {f((zf0 + zf1) / 2)}))\n"
            f"  | add(box({f(L)}, 14, {f(zc1 - zf1 + 0.02)}, at=({f(xm)}, 0, {f((zf1 - 0.01 + zc1) / 2)})))\n"
            f"  | add(cyl({f(RING_R)}, {f(L)}, segs=64, axis=x, at=({f(xm)}, 0, {f(AX_Z)})))\n"
            f"  | cut(cyl({f(RING_HOLE)}, {f(L + 2)}, segs=64, axis=x, at=({f(xm)}, 0, {f(AX_Z)})))\n"
            f"  | cut(cyl({f(POST_HOLE_R)}, 8, segs=24, at=[{foot_holes}]))\n  | {POST}")


def assembly(theta, eng=1):
    return m19.assembly(theta, eng) + "\n" + post_scene()


DODATKI = [dodatki]
NOWE = m19.NOWE + ["kolnierz_walu", "kolek_walu_*", "rura_walu", "podpora_walu"]
STYKI = m19.STYKI + [("kolnierz_walu", "sk_tarcza_wyjsciowa"), ("kolnierz_walu", "sk_wal_glowny"), ("kolek_walu_*", "kolnierz_walu"),
                      ("kolek_walu_*", "sk_tarcza_wyjsciowa"), ("rura_walu", "kolnierz_walu"), ("rura_walu", "podpora_walu")]


def print_parts():
    p = m19.print_parts.__globals__  # nieuzywane
    return {
        "kolnierz_walu": f'units("mm")\nkolnierz_walu = {flange_body()}\n  | align_z0(0) | {SHAFT}',
        "kolek_walu": f'units("mm")\nkolek_walu = {pin_body()}\n  | {PIN}',
        "rura_walu": f'units("mm")\nrura_walu = {tube_body()}\n  | {SHAFT}',
        "podpora_walu": 'units("mm")\n' + post_scene() + '\n  | rot(0, -90, 0) | align_z0(0)',
    }
