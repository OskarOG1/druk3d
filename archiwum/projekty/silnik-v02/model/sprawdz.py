"""Sprawdzenie ruchu v0.2: pelny cykl 720 st. walu (2 obroty = jeden cykl zaworow), wszystkie pary czesci.

Uzycie: python3 sprawdz.py [sciezka forma.mjs] [krok_st] [--lista]
Styki dozwolone tylko w parach STYKI (wcisk / oparcie / przylegle); tam liczone jest przekrycie (intersect).
Wypisuje KOLIZJA i konczy sie kodem 1, jesli cos sie przecina poza STYKAMI albo przekrycie > PRZEKRYCIE_MAX.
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
F = args[0] if args else str(Path(__file__).resolve().parents[4] / ".narzedzia/forma/package/bin/forma.mjs")
KROK = int(args[1]) if len(args) > 1 else 10
CZESCI = re.findall(r"^(\w+) = ", g.assembly(0), re.M)
CZESCI = [c for c in CZESCI if not c.startswith("_")]
PARY = list(itertools.combinations(CZESCI, 2))
STYKI = set()
for i in ("1", "2"):
    STYKI |= {("zawor_" + i, "trzonek_" + i), ("kolnierz_" + i, "trzonek_" + i),
              ("dzwignia_" + i, "kolnierz_" + i), ("dzwignia_" + i, "pretow_" + i),
              ("krzywka_" + i, "pretow_" + i), ("krzywka_" + i, "walek_rozrzadu"),
              ("glowica", "sprezyna_" + i), ("glowica", "zawor_" + i), ("dzwignia_" + i, "trzonek_" + i), ("kolnierz_" + i, "sprezyna_" + i)}
STYKI |= {("podstawa", "blok_cylindra"), ("podstawa", "kolki"), ("blok_cylindra", "kolki"),
          ("wal_A", "korbka"), ("wal_A", "sworzen_korbowy"), ("wal_B", "sworzen_korbowy"),
          ("tlok", "sworzen_tlokowy"), ("blok_cylindra", "kolki_glowicy"), ("glowica", "kolki_glowicy"),
          ("blok_cylindra", "glowica"), ("podstawa", "kolki_wspornika"), ("wspornik_rozrzadu", "kolki_wspornika"),
          ("podstawa", "wspornik_rozrzadu"), ("kolo_rozrzadu", "walek_rozrzadu"),
          ("kolo_zamachowe", "wal_B"), ("kolo_zamachowe", "kolo_rozrzadu")}
STYKI = {tuple(sorted(p)) for p in STYKI}
PARY = [tuple(sorted(p)) for p in PARY]
PRZEKRYCIE_MAX = 1.0   # mm3, artefakt fasetowania przy wcisku 0,0 i stykach opartych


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
    return (a, b), th, float(m.group(1)) if m else 0.0


with ThreadPoolExecutor(4) as ex:
    katy = list(ex.map(kat, range(0, 720, KROK)))
    zlista = [(p, th) for p in sorted(STYKI) for th in range(0, 720, 60)]
    ov = list(ex.map(przekrycie, zlista)) if "--bez-styku" not in sys.argv else []

zle = 0
najg = {}
dotyk = {}
for th, w in katy:
    for p, d in w.items():
        if d <= 0 and p not in STYKI:
            print(f"KOLIZJA {th} st {p[0]} / {p[1]}")
            zle += 1
        if p not in STYKI and d < najg.get(p, (1e9,))[0]:
            najg[p] = (d, th)
        if p in STYKI and d <= 0:
            dotyk[p] = dotyk.get(p, 0) + 1
ovmax = {}
for p, th, v in ov:
    if v > ovmax.get(p, (-1,))[0]:
        ovmax[p] = (v, th)

print(f"Cykl 0-720 st co {KROK} st, {len(CZESCI)} czesci, {len(PARY)} par.")
print("Styki zamierzone (wcisk / oparcie), maks. przekrycie co 60 st:")
for p, (v, th) in sorted(ovmax.items()):
    flaga = "  KOLIZJA" if v > PRZEKRYCIE_MAX else ""
    zle += bool(flaga)
    if v > 0 or flaga:
        print(f"  {p[0]:18s} / {p[1]:18s} {v:7.3f} mm3 (przy {th} st){flaga}")
print("Najmniejsze luzy poza stykami (15 najmniejszych par):")
for p, (d, th) in sorted(najg.items(), key=lambda kv: kv[1][0])[:15]:
    print(f"  {p[0]:18s} / {p[1]:18s} {d:6.3f} mm  (przy {th} st)")
print("WYNIK:", "KOLIZJE" if zle else "brak kolizji")
sys.exit(1 if zle else 0)
