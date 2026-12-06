"""Sprawdzenie v1.6: korbka (dluzszy trzpien) vs wszystkie czesci silnika v1.5, obrot co KROK st. (korbka jest jedyna zmienna czescia)."""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generuj as g
F = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[3] / ".narzedzia/forma/package/bin/forma.mjs")
KROK = int(sys.argv[2]) if len(sys.argv) > 2 else 30
CZ = [c for c in re.findall(r"^(\w+) = ", g.assembly(0), re.M) if not c.startswith("_") and c != "korbka"]
STYKI = {"wal_prawa_korbka_m3"}   # korbka siedzi na szesciokacie walu

def run(sc):
    return subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout

def kat(th):
    sc0, w = g.assembly(th), {}
    for i in range(0, len(CZ), 150):
        part = CZ[i:i + 150]
        out = run(sc0 + "\n" + "\n".join(f"clearance(korbka, {b})" for b in part))
        for b in part:
            m = re.search(rf"clearance\(korbka, {b}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", out)
            if not m:
                raise SystemExit(f"brak wyniku {th} {b}")
            w[b] = 0.0 if m.group(2) else float(m.group(1))
    return th, w

with ThreadPoolExecutor(4) as ex:
    wyn = list(ex.map(kat, range(0, 360, KROK)))
zle, naj = 0, {}
for th, w in wyn:
    for b, d in w.items():
        if b in STYKI:
            continue
        if d <= 0:
            print(f"KOLIZJA {th} st korbka / {b}"); zle += 1
        if d < naj.get(b, (1e9,))[0]:
            naj[b] = (d, th)
print(f"Korbka vs {len(CZ)} czesci, kroki co {KROK} st. (pelny obrot)")
print("Najmniejsze luzy:")
for b, (d, th) in sorted(naj.items(), key=lambda kv: kv[1][0])[:10]:
    print(f"  korbka / {b:24s} {d:6.3f} mm (przy {th} st)")
print("WYNIK:", "KOLIZJE" if zle else "brak kolizji")
