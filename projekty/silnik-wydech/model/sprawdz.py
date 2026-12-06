"""Kolizje ukladu wydechowego z calym zespolem (silnik v1.5 + skrzynia 4 bieg + podest/dzwon): czesci wydechu kontra wszystkie inne,
pary dobrane po bbox (margines 3 mm). Katy korby co KROK st. (0-720), sprzeglo zalaczone. Uzycie: python3 sprawdz.py [forma.mjs] [krok, domyslnie 90 = 8 katow]
"""
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generuj as g
sys.path.insert(0, str(g.ROOT / "projekty" / "silnik-skrzynia" / "model"))
import zespol as z

F = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].isdigit() else str(g.ROOT / ".narzedzia/forma/package/bin/forma.mjs")
KROK = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 90
MARG = 3.0
NOWE = ("kolek_tlumika_", "kolektor_zbiorczy_", "tlumik_", "podpora_rury_", "podpora_tlumika_", "podpora_stozek_")


def scena(theta):
    return g.m15.assembly(theta, 1) + "\n" + z.gearbox_scene(5, (theta + z.en.PSI[0]) % 360) + "\n" + "\n".join(g.scene())


def forma(sc):
    return subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout


def konf(th):
    sc = scena(th)
    bb = {}
    for m in re.finditer(r"^- (\w+): .*?bbox=\[([-\d.,]+)\]\.\.\[([-\d.,]+)\]", forma(sc), re.M):
        bb[m.group(1)] = ([float(x) for x in m.group(2).split(",")], [float(x) for x in m.group(3).split(",")])
    nowe = [n for n in bb if n.startswith(NOWE)]
    pary = []
    for a in nowe:
        for c in bb:
            if c == a or (c in nowe and c < a):
                continue
            (a0, a1), (c0, c1) = bb[a], bb[c]
            if all(a0[i] - MARG <= c1[i] and c0[i] - MARG <= a1[i] for i in range(3)):
                pary.append((a, c))
    w = {}
    for i in range(0, len(pary), 100):
        part = pary[i:i + 100]
        out = forma(sc + "\n" + "\n".join(f"clearance({a}, {c})" for a, c in part))
        for a, c in part:
            m = re.search(rf"clearance\({a}, {c}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", out)
            if not m:
                raise SystemExit(f"brak wyniku {th} {a}/{c}\n{out[-300:]}")
            w[(a, c)] = 0.0 if m.group(2) else float(m.group(1))
    return th, w, len(nowe), len(bb)


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex:
        wyn = list(ex.map(konf, range(0, 720, KROK)))
    zle, naj = 0, {}
    for th, w, nn, nb in wyn:
        for p, d in w.items():
            if d <= 0:
                print(f"KOLIZJA {th} st {p[0]} / {p[1]}")
                zle += 1
            naj[p] = min(naj.get(p, 1e9), d)
    print(f"{len(wyn)} katow, {wyn[0][2]} czesci wydechu, {wyn[0][3]} czesci w scenie, {len(naj)} par w poblizu (<{MARG} mm bbox)")
    print("Najmniejsze luzy:")
    for p, d in sorted(naj.items(), key=lambda kv: kv[1])[:12]:
        print(f"  {p[0]:26s} / {p[1]:26s} {d:6.3f} mm")
    print("WYNIK:", "KOLIZJE" if zle else "brak kolizji")
    sys.exit(1 if zle else 0)
