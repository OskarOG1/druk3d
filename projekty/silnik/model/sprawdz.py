"""Sprawdzenie ruchu: pelny obrot walu co 15 st, odleglosci miedzy czesciami (clearance w forma-3d)."""
import subprocess, re, sys
import generuj as g
from pathlib import Path
F = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[3] / ".narzedzia/forma/package/bin/forma.mjs")
pairs = [("wal_A","podstawa"),("wal_A","blok_cylindra"),("wal_B","podstawa"),("wal_B","blok_cylindra"),
         ("korbowod","wal_A"),("korbowod","wal_B"),("korbowod","blok_cylindra"),("korbowod","podstawa"),
         ("tlok","blok_cylindra"),("tlok","korbowod"),("tlok","wal_A"),("tlok","wal_B"),
         ("korbka","podstawa"),("korbka","blok_cylindra"),("sworzen_korbowy","blok_cylindra"),("sworzen_korbowy","podstawa")]
worst = {p: (1e9, None) for p in pairs}
for th in range(0, 360, 15):
    sc = g.assembly(th) + "\n" + "\n".join(f"clearance({a}, {b})" for a, b in pairs)
    out = subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout
    for a, b in pairs:
        m = re.search(rf"clearance\({a}, {b}\): (\S+) min_dist=([-\d.]+)", out)
        if not m:
            print("brak wyniku", th, a, b, out[-500:]); sys.exit(1)
        d = float(m.group(2)) if m.group(1) == "CLEAR" else -1.0
        if m.group(1) != "CLEAR": print("KOLIZJA", th, a, b, m.group(0))
        if d < worst[(a, b)][0]: worst[(a, b)] = (d, th)
for (a, b), (d, th) in worst.items():
    print(f"{a:16s} vs {b:14s} min {d:7.3f} mm  (przy {th} st)")
