"""Kolizje zespolu silnik V8 + dzwon + sprzeglo + skrzynia: czesci skrzyni (sk_*) kontra wszystkie czesci silnika i sprzegla,
6 biegow x kilka katow x sprzeglo zalaczone / wylaczone. Pary dobierane po bbox (margines 5 mm), wynik: clearance.
Uzycie: python3 sprawdz_zespol.py [forma.mjs] [krok_st]
"""
import itertools
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import zespol as z

F = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].isdigit() else str(z.ROOT / ".narzedzia/forma/package/bin/forma.mjs")
KROK = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 120
MARG = 5.0
STYKI = {tuple(sorted(p)) for p in [
    ("tuleja_wejsciowa", "sk_wal_wejsciowy"),      # wcisk 13 mm pretu Ø8 w tulei
    ("plyta_dzwonu", "sk_podstawa"),               # plyta dzwonu opiera sie o skraj podstawy skrzyni
    ("tuleja_wejsciowa", "sk_sciana_przod"),       # tuleja opiera sie o sciane skrzyni
]}


def forma(sc):
    return subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout


def bboxy(out):
    b = {}
    for m in re.finditer(r"^- (\w+): .*?bbox=\[([-\d.,]+)\]\.\.\[([-\d.,]+)\]", out, re.M):
        b[m.group(1)] = ([float(x) for x in m.group(2).split(",")], [float(x) for x in m.group(3).split(",")])
    return b


def blisko(b, a, c):
    (a0, a1), (c0, c1) = b[a], b[c]
    return all(a0[i] - MARG <= c1[i] and c0[i] - MARG <= a1[i] for i in range(3))


def konf(arg):
    state, th, eng = arg
    sc = z.assembly(state, th, eng)
    bb = bboxy(forma(sc))
    sk = [n for n in bb if n.startswith("sk_")]
    oth = [n for n in bb if not n.startswith("sk_")]
    pary = [(a, c) for a in sk for c in oth if blisko(bb, a, c)]
    w = {}
    for i in range(0, len(pary), 120):
        part = pary[i:i + 120]
        out = forma(sc + "\n" + "\n".join(f"clearance({a}, {c})" for a, c in part))
        for a, c in part:
            m = re.search(rf"clearance\({a}, {c}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", out)
            if not m:
                raise SystemExit(f"brak wyniku {arg} {a}/{c}\n{out[-300:]}")
            w[(a, c)] = 0.0 if m.group(2) else float(m.group(1))
    return arg, w


if __name__ == "__main__":
    zad = [(s, th, e) for s in range(6) for th in range(0, 360, KROK) for e in (1, 0)]
    with ThreadPoolExecutor(4) as ex:
        wyn = list(ex.map(konf, zad))
    zle, naj, par = 0, {}, set()
    for (s, th, e), w in wyn:
        for p, d in w.items():
            par.add(p)
            key = tuple(sorted((p[0], p[1])))
            if d <= 0 and key not in STYKI:
                print(f"KOLIZJA bieg {z.sk.STATES[s]} {th} st eng={e} {p[0]} / {p[1]}")
                zle += 1
            if key not in STYKI and d < naj.get(p, (1e9,))[0]:
                naj[p] = (d, z.sk.STATES[s], th, e)
    print(f"{len(wyn)} konfiguracji (6 biegow x katy co {KROK} st x sprzeglo zal./wyl.), {len(par)} par czesci skrzyni z czesciami silnika/sprzegla w poblizu (<{MARG} mm bbox).")
    print("Najmniejsze luzy poza stykami zamierzonymi (15):")
    for p, (d, s, th, e) in sorted(naj.items(), key=lambda kv: kv[1][0])[:15]:
        print(f"  {p[0]:22s} / {p[1]:22s} {d:6.3f} mm (bieg {s}, {th} st, eng={e})")
    print("WYNIK:", "KOLIZJE" if zle else "brak kolizji")
    sys.exit(1 if zle else 0)
