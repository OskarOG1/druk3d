import json, sys
from concurrent.futures import ProcessPoolExecutor
import sprawdz_pelny as s
def job(a):
    st, th, e = a
    return a, s.main(st, th, e)
if __name__ == "__main__":
    zad = [(st, 0, 1) for st in range(6)] + [(5, th, 1) for th in (90, 180, 270, 360, 450, 540, 630)] + [(5, 0, 0), (5, 180, 0)]
    wyn = {}
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        for a, r in ex.map(job, zad):
            wyn[f"{a[0]}_{a[1]}_{a[2]}"] = r["w"]; print(a, flush=True)
            json.dump(wyn, open("sweep.json", "w"))
