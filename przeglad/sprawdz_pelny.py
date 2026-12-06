"""Przeglad: PELNY zespol (v1.4 + skrzynia + wydech v1.2), wszystkie pary czesci o zachodzacych bbox (margines MARG).
Uzycie: python3 sprawdz_pelny.py <bieg 0-5> <theta> <eng> [forma.mjs]  -> JSON na stdout (pary z clearance<=LIM)
"""
import json, re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
P = R / "projekty"
sys.path.insert(0, str(P / "silnik-wydech" / "model")); sys.path.insert(0, str(P / "silnik-skrzynia" / "model"))
import importlib.util
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
import zespol as z
wy = load("wy", P / "silnik-wydech" / "model" / "generuj.py")
v14 = load("v14", P / "silnik-v15" / "model" / "generuj.py")
F = str(R / ".narzedzia/forma/package/bin/forma.mjs")
MARG = 0.5
def forma(sc): return subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout
def scena(state, th, eng):
    return v14.assembly(th, eng) + "\n" + z.gearbox_scene(state, (th + z.en.PSI[0]) % 360) + "\n" + "\n".join(wy.scene())
def main(state, th, eng):
    sc = scena(state, th, eng); out = forma(sc); bb = {}
    for m in re.finditer(r"^- (\w+): .*?bbox=\[([-\d.,]+)\]\.\.\[([-\d.,]+)\]", out, re.M):
        bb[m.group(1)] = ([float(x) for x in m.group(2).split(",")], [float(x) for x in m.group(3).split(",")])
    names = sorted(bb); pary = []
    for i, a in enumerate(names):
        for c in names[i+1:]:
            (a0, a1), (c0, c1) = bb[a], bb[c]
            if all(a0[k] - MARG <= c1[k] and c0[k] - MARG <= a1[k] for k in range(3)): pary.append((a, c))
    w = {}
    for i in range(0, len(pary), 150):
        part = pary[i:i+150]
        o = forma(sc + "\n" + "\n".join(f"clearance({a}, {c})" for a, c in part))
        for a, c in part:
            m = re.search(rf"clearance\({a}, {c}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", o)
            if not m: raise SystemExit(f"brak {a} {c}")
            w[f"{a}|{c}"] = 0.0 if m.group(2) else float(m.group(1))
    return {"n": len(names), "pary": len(pary), "w": w}
if __name__ == "__main__":
    print(json.dumps(main(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))))
