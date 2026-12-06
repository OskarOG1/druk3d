"""Sprawdzenie v1.4: mocowania i chlodzenie vs reszta, cykl 720 st. co KROK (osprzet nieruchomy, ruch mechanizmu)."""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generuj as g
F = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[3] / ".narzedzia/forma/package/bin/forma.mjs")
KROK = int(sys.argv[2]) if len(sys.argv) > 2 else 90
NOWE = ["plyta_stojaka", "podstawka_alternatora", "chlodnica", "oslona_wentylatora", "wentylator", "kolek_wentylatora",
        "obudowa_termostatu", "wspornik_pompy", "waz_gorny"]
CZ = [c for c in re.findall(r"^(\w+) = ", g.assembly(0), re.M) if not c.startswith("_")]
PARY = sorted({tuple(sorted((a, b))) for a in NOWE for b in CZ if a != b})
STYKI = {tuple(sorted(p)) for p in [("plyta_stojaka", "podstawka_alternatora"), ("plyta_stojaka", "chlodnica"), ("oslona_wentylatora", "chlodnica"),
         ("wspornik_pompy", "obudowa_termostatu"), ("waz_gorny", "chlodnica"), ("alternator", "podstawka_alternatora"),
         ("oslona_wentylatora", "kolek_wentylatora"), ("wentylator", "kolek_wentylatora"), ("wentylator", "oslona_wentylatora")]}

def run(sc):
    return subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout

def kat(th):
    sc0, w = g.assembly(th), {}
    for i in range(0, len(PARY), 150):
        part = PARY[i:i + 150]
        out = run(sc0 + "\n" + "\n".join(f"clearance({a}, {b})" for a, b in part))
        for a, b in part:
            m = re.search(rf"clearance\({a}, {b}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", out)
            if not m:
                raise SystemExit(f"brak wyniku {th} {a}/{b}\n{out[-300:]}")
            w[(a, b)] = 0.0 if m.group(2) else float(m.group(1))
    return th, w

with ThreadPoolExecutor(4) as ex:
    wyn = list(ex.map(kat, range(0, 720, KROK)))
zle, naj = 0, {}
for th, w in wyn:
    for p, d in w.items():
        if d <= 0 and p not in STYKI:
            print(f"KOLIZJA {th} st {p[0]} / {p[1]}"); zle += 1
        if p not in STYKI and d < naj.get(p, (1e9,))[0]:
            naj[p] = (d, th)
print(f"Czesci nowe: {len(NOWE)}, pary: {len(PARY)}, kroki co {KROK} st.")
print("Najmniejsze luzy:")
for p, (d, th) in sorted(naj.items(), key=lambda kv: kv[1][0])[:15]:
    print(f"  {p[0]:22s} / {p[1]:22s} {d:6.3f} mm (przy {th} st)")
print("WYNIK:", "KOLIZJE" if zle else "brak kolizji")
