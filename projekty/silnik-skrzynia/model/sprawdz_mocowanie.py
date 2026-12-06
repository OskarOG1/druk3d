"""Test zespolu po mocowaniu (v0.2): silnik v1.3 + skrzynia (przesunieta o ZAPAS) + tuleja z kieszenia + laczka podstaw + wydech v1.2.
Kolizje: czesci nowe/zmienione kontra cala scena, kat korby co KROK st., sprzeglo zalaczone. Uzycie: python3 sprawdz_mocowanie.py [krok]"""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / "silnik-wydech" / "model"))
import zespol as z
import mocowanie as m
import generuj as wy
m12 = wy.m13.m12
m.patch(m12); m.patch(z.en)
z.TRANS = f'\n  | rot(0, 0, 180) | move({z.f(z.en.X_GB0)}, 0, {z.f(z.en.TABLE_Z)})'
F = str(z.ROOT / ".narzedzia/forma/package/bin/forma.mjs")
KROK = int(sys.argv[1]) if len(sys.argv) > 1 else 90
NOWE = ("tuleja_wejsciowa", "plyta_dzwonu", "laczka_podstaw", "sk_podstawa", "sk_sciana_przod", "sk_wal_wejsciowy")
STYKI = {tuple(sorted(p)) for p in [("tuleja_wejsciowa", "sk_wal_wejsciowy"), ("tuleja_wejsciowa", "sk_sciana_przod"),
          ("plyta_dzwonu", "sk_podstawa"), ("laczka_podstaw", "sk_podstawa"), ("laczka_podstaw", "plyta_dzwonu"), ("plyta_dzwonu", "dzwon")]}
MARG = 3.0

def scena(th):
    return wy.m13.assembly(th, 1) + "\n" + z.gearbox_scene(5, (th + z.en.PSI[0]) % 360) + "\n" + m.part_bridge(m12) + "\n" + "\n".join(wy.scene())

def forma(sc):
    return subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout

def konf(th):
    sc = scena(th); out = forma(sc)
    bb = {mm.group(1): ([float(x) for x in mm.group(2).split(",")], [float(x) for x in mm.group(3).split(",")])
          for mm in re.finditer(r"^- (\w+): .*?bbox=\[([-\d.,]+)\]\.\.\[([-\d.,]+)\]", out, re.M)}
    for n in NOWE:
        if n not in bb: raise SystemExit(f"brak {n} w scenie\n{out[-400:]}")
    pary = []
    for a in NOWE:
        for c in bb:
            if c == a or (c in NOWE and c < a) or (a.startswith("sk_") and c.startswith("sk_")): continue
            (a0, a1), (c0, c1) = bb[a], bb[c]
            if all(a0[i] - MARG <= c1[i] and c0[i] - MARG <= a1[i] for i in range(3)): pary.append((a, c))
    w = {}
    for i in range(0, len(pary), 100):
        part = pary[i:i + 100]
        o = forma(sc + "\n" + "\n".join(f"clearance({a}, {c})" for a, c in part))
        for a, c in part:
            mm = re.search(rf"clearance\({a}, {c}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", o)
            if not mm: raise SystemExit(f"brak wyniku {th} {a}/{c}")
            w[(a, c)] = 0.0 if mm.group(2) else float(mm.group(1))
    return th, w, len(bb)

if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex: wyn = list(ex.map(konf, range(0, 720, KROK)))
    zle, naj = 0, {}
    for th, w, n in wyn:
        for p, d in w.items():
            if d <= 0 and tuple(sorted(p)) not in STYKI:
                print("KOLIZJA", th, p); zle += 1
            naj[p] = min(naj.get(p, 1e9), d)
    print(f"{len(wyn)} katow, {wyn[0][2]} czesci w scenie, {len(naj)} par")
    print("X_GB0 =", z.en.X_GB0, " X_GB_END =", z.en.X_GB_END, " tuleja L =", z.en.TUL_L)
    for p, d in sorted(naj.items(), key=lambda kv: kv[1])[:14]:
        print(f"  {p[0]:20s} / {p[1]:22s} {d:6.3f}{'  (styk)' if tuple(sorted(p)) in STYKI else ''}")
    print("WYNIK:", "KOLIZJE" if zle else "brak kolizji")
    sys.exit(1 if zle else 0)
