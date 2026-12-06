"""Sprawdzenie skrzyni: kolizje i zazebienie we wszystkich stanach (R N 1 2 3 4) i kilku katach walu wejsciowego.

Uzycie: python3 sprawdz.py [sciezka forma.mjs] [krok_st] [--lista] [--zly-kat]
 --zly-kat : test kontrolny, kolo posrednie przesuniete o pol zeba => musi wykryc kolizje (dowod, ze test dziala).
Styki dozwolone tylko w parach STYKI (wcisk / oparcie); tam liczone jest przekrycie (intersect).
"""
import itertools
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generuj as g

args = [a for a in sys.argv[1:] if not a.startswith("--")]
F = args[0] if args else str(Path(__file__).resolve().parents[3] / ".narzedzia/forma/package/bin/forma.mjs")
KROK = int(args[1]) if len(args) > 1 else 30
ZLY = "--zly-kat" in sys.argv
CZESCI = [c for c in re.findall(r"^(\w+) = ", g.assembly(1, 0), re.M) if not c.startswith("_")]
PRZEKRYCIE_MAX = 3.0   # mm3: artefakt fasetow wcisku (hex 1,7 mm3 z ~3900)


def styki():
    s = set()
    press = {"wal_wejsciowy": ["kolo_wejsciowe", "korbka"],
             "wal_glowny": ["piasta_A", "piasta_B", "pierscien_wal_glowny", "tarcza_wyjsciowa"],
             "pierscien_wal_glowny": ["sciana_tyl"],
             "wal_posredni": ["kolo_posr_0", "kolo_3_posr", "kolo_2_posr", "kolo_1_posr", "kolo_R_posr",
                              "pierscien_posr_przod", "pierscien_posr_tyl"],
             "waleczek_posredni": ["przegroda", "sciana_tyl"],
             "szyna_1": ["sciana_przod", "przegroda", "sciana_tyl"], "szyna_2": ["sciana_przod", "przegroda", "sciana_tyl"],
             "szyna_3": ["przegroda", "sciana_tyl"],
             "kolek_widelek_A": ["widelki_A"], "kolek_widelek_B": ["widelki_B"], "kolek_widelek_I": ["widelki_I"],
             "kolek_plyty_1": ["sciana_przod"], "kolek_plyty_2": ["sciana_tyl"],
             "kolki_zlaczne": ["podstawa", "sciana_przod", "przegroda", "sciana_tyl"],
             "podstawa": ["sciana_przod", "przegroda", "sciana_tyl"],
             "plyta_zmiany": ["sciana_przod", "przegroda", "sciana_tyl"]}
    for a, bs in press.items():
        for b in bs:
            s.add(tuple(sorted((a, b))))
    return s


STYKI = styki()
PARY = [tuple(sorted(p)) for p in itertools.combinations(CZESCI, 2)]


def forma(sc):
    return subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout


def sc_for(state, th):
    sc = g.assembly(state, th)
    if ZLY:   # przesun kolo posrednie o pol zeba
        sc = sc.replace("kolo_posrednie = ", "kolo_posrednie = ", 1)
        sc += f"\nkolo_posrednie = kolo_posrednie | move(0, {-g.Y_ID:.4f}, {-g.Z_ID:.4f}) | rot({180 / g.ZID}, 0, 0) | move(0, {g.Y_ID:.4f}, {g.Z_ID:.4f})"
    return sc


def bboxy(out):
    b = {}
    for m in re.finditer(r"^- (\w+): .*?bbox=\[([-\d.,]+)\]\.\.\[([-\d.,]+)\]", out, re.M):
        b[m.group(1)] = ([float(x) for x in m.group(2).split(",")], [float(x) for x in m.group(3).split(",")])
    return b


def blisko(b, a, c, m=3.0):
    (a0, a1), (c0, c1) = b[a], b[c]
    return all(a0[i] - m <= c1[i] and c0[i] - m <= a1[i] for i in range(3))


def kat(arg):
    state, th = arg
    sc = sc_for(state, th)
    bb = bboxy(forma(sc))
    pary = [p for p in PARY if blisko(bb, *p)]
    out = forma(sc + "\n" + "\n".join(f"clearance({a}, {b})" for a, b in pary))
    w = {}
    for a, b in pary:
        m = re.search(rf"clearance\({a}, {b}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", out)
        if not m:
            raise SystemExit(f"brak wyniku stan {state} {th} st {a}/{b}\n{out[-400:]}")
        w[(a, b)] = 0.0 if m.group(2) else float(m.group(1))
    return state, th, w


def przekrycie(arg):
    (a, b), state, th = arg
    m = re.search(r"- xx: .*?vol=([\d.]+)", forma(g.assembly(state, th) + f"\nxx = {a} | intersect({b})"))
    return (a, b), state, th, float(m.group(1)) if m else 0.0


if __name__ == "__main__":
    zadania = [(s, th) for s in (range(6) if not ZLY else (0,)) for th in (range(0, 360, KROK) if not ZLY else (0,))]
    with ThreadPoolExecutor(4) as ex:
        wyn = list(ex.map(kat, zadania))
        zl = [(p, s, th) for p in sorted(STYKI) for s in (0, 2, 3, 4, 5) for th in (0, 77)] if not ZLY else []
        ov = list(ex.map(przekrycie, zl))
    zle = 0
    najg = {}
    for state, th, w in wyn:
        for p, d in w.items():
            if d <= 0 and p not in STYKI:
                print(f"KOLIZJA stan {g.STATES[state]} {th} st {p[0]} / {p[1]}")
                zle += 1
            if p not in STYKI and d < najg.get(p, (1e9,))[0]:
                najg[p] = (d, g.STATES[state], th)
    ovmax = {}
    for p, s, th, v in ov:
        if v > ovmax.get(p, (-1,))[0]:
            ovmax[p] = (v, g.STATES[s], th)
    print(f"{len(wyn)} konfiguracji (6 stanow x katy co {KROK} st), {len(CZESCI)} czesci, {len(PARY)} par.")
    for p, (v, s, th) in sorted(ovmax.items()):
        if v > PRZEKRYCIE_MAX:
            print(f"KOLIZJA styk {p[0]} / {p[1]} {v:.3f} mm3 (stan {s}, {th} st)")
            zle += 1
    print("Najmniejsze luzy poza stykami (20 najmniejszych par):")
    for p, (d, s, th) in sorted(najg.items(), key=lambda kv: kv[1][0])[:20]:
        print(f"  {p[0]:22s} / {p[1]:22s} {d:6.3f} mm  (stan {s}, {th} st)")
    print("WYNIK:", "KOLIZJE" if zle else "brak kolizji")
    sys.exit(1 if zle else 0)
