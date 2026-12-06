import json, sys
from concurrent.futures import ProcessPoolExecutor
import sprawdz_pelny as s
def job(a): return a, s.main(*a)
if __name__ == "__main__":
    old = json.load(open("sweep.json")); base = {p for p, v in old["5_0_1"].items() if v <= 0}
    zad = [(5, 0, 1), (5, 90, 1), (5, 180, 1), (5, 270, 1)]
    with ProcessPoolExecutor(4) as ex:
        for a, r in ex.map(job, zad):
            nowe = sorted(p for p, v in r["w"].items() if v <= 0 and p not in base)
            print(a, "n", r["n"], "nowe kolizje/styki vs v1.4:", nowe)
            print("  male luzy <1mm (nie styki):", sorted((round(v,3), p) for p, v in r["w"].items() if 0 < v < 0.5)[:8])
