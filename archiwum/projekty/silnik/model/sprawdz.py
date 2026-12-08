"""Sprawdzenie ruchu: pelny obrot walu (domyslnie co 1 st), wszystkie pary czesci (clearance w forma-3d).

Uzycie: python3 sprawdz.py [sciezka forma.mjs] [krok_st]
Styki dozwolone tylko w parach STYKI (wcisk / oparcie); tam liczone jest przekrycie (intersect) co 30 st.
Wypisuje KOLIZJA i konczy sie kodem 1, jesli cos sie przecina poza STYKAMI albo przekrycie > PRZEKRYCIE_MAX.
"""
import itertools
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import generuj as g

F = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[4] / ".narzedzia/forma/package/bin/forma.mjs")
KROK = int(sys.argv[2]) if len(sys.argv) > 2 else 1
CZESCI = ["podstawa", "blok_cylindra", "wal_A", "wal_B", "korbowod", "tlok", "korbka",
          "sworzen_korbowy", "sworzen_tlokowy", "kolki"]
STYKI = {("podstawa", "blok_cylindra"), ("podstawa", "kolki"), ("blok_cylindra", "kolki"),
         ("wal_A", "korbka"), ("wal_A", "sworzen_korbowy"), ("wal_B", "sworzen_korbowy"),
         ("tlok", "sworzen_tlokowy")}
PRZEKRYCIE_MAX = 0.5   # mm3, artefakt fasetowania przy wcisku 0,0
PARY = list(itertools.combinations(CZESCI, 2))


def forma(sc):
    return subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout


def kat(th):
    out = forma(g.assembly(th) + "\n" + "\n".join(f"clearance({a}, {b})" for a, b in PARY))
    wynik = {}
    for a, b in PARY:
        m = re.search(rf"clearance\({a}, {b}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", out)
        if not m:
            raise SystemExit(f"brak wyniku {th} st {a}/{b}\n{out[-500:]}")
        wynik[(a, b)] = 0.0 if m.group(2) else float(m.group(1))
    return th, wynik


def przekrycie(arg):
    (a, b), th = arg
    m = re.search(r"- xx: .*?vol=([\d.]+)", forma(g.assembly(th) + f"\nxx = {a} | intersect({b})"))
    return (a, b), th, float(m.group(1)) if m else 0.0   # brak wyniku = puste przeciecie


with ThreadPoolExecutor(4) as ex:
    katy = list(ex.map(kat, range(0, 360, KROK)))
    ov = list(ex.map(przekrycie, [(p, th) for p in sorted(STYKI) for th in range(0, 360, 30)]))

zle = 0
najg = {}
for th, w in katy:
    for p, d in w.items():
        if d <= 0 and p not in STYKI:
            print(f"KOLIZJA {th} st {p[0]} / {p[1]}")
            zle += 1
        if p not in STYKI and d < najg.get(p, (1e9,))[0]:
            najg[p] = (d, th)
ovmax = {}
for p, th, v in ov:
    if v > ovmax.get(p, (-1,))[0]:
        ovmax[p] = (v, th)

print(f"Obrot 0-360 st co {KROK} st, {len(PARY)} par.")
print("Styki zamierzone (wcisk / oparcie), maks. przekrycie co 30 st:")
for p, (v, th) in sorted(ovmax.items()):
    flaga = "  KOLIZJA" if v > PRZEKRYCIE_MAX else ""
    zle += bool(flaga)
    print(f"  {p[0]:16s} / {p[1]:16s} {v:6.3f} mm3{flaga}")
print("Najmniejsze luzy (10 najmniejszych par):")
for p, (d, th) in sorted(najg.items(), key=lambda kv: kv[1][0])[:10]:
    print(f"  {p[0]:16s} / {p[1]:16s} {d:6.3f} mm  (przy {th} st)")
print("WYNIK:", "KOLIZJE" if zle else "brak kolizji")
sys.exit(1 if zle else 0)
