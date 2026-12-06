"""Przeglad: odleglosc tlok-zawor w oknach nakladania (TDC wydechu), kat co 15 st. wokol TDC kazdego cylindra. Silnik V8 (v10 assembly)."""
import os, sys, re, subprocess, json
os.environ["SILNIK_TYP"] = "V8"
sys.path.insert(0, "../projekty/silnik-v10/model")
import importlib.util
spec = importlib.util.spec_from_file_location("v10", "../projekty/silnik-v10/model/generuj.py"); v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
F = "../.narzedzia/forma/package/bin/forma.mjs"
def forma(sc): return subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout
from concurrent.futures import ThreadPoolExecutor
ANG = sorted({(45 + 90*k + d) % 720 for k in range(8) for d in (-30, -15, 0, 15, 30)})
def job(th):
    sc = v.assembly(th)
    pairs = [(f"tlok_{s}_m{i}", f"zawor_{s}{k}_m{i}") for s in "LP" for i in range(4) for k in (1, 2)]
    o = forma(sc + "\n" + "\n".join(f"clearance({a}, {b})" for a, b in pairs))
    w = {}
    for a, b in pairs:
        m = re.search(rf"clearance\({a}, {b}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", o)
        w[f"{a}|{b}"] = None if not m else (0.0 if m.group(2) else float(m.group(1)))
    return th, w
with ThreadPoolExecutor(2) as ex: R = list(ex.map(job, ANG))
json.dump(R, open("tlok_zawor.json", "w"))
mn = min((x, th, k) for th, w in R for k, x in w.items() if x is not None)
print("kat", len(ANG), "min:", mn)
for th, w in R:
    for k, x in w.items():
        if x is None or x < 1.0: print(th, k, x)
