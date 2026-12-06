"""(opcjonalnie: promien galki, promien korytarza, dlugosc) Dostep reka do raczki korbki: wolny promien wokol kulki i korytarze O18 (70 mm) z 4 stron, 12 katow co 30 st.
  python3 narzedzia/dostep_korbki.py <projekt> <x_kulki>"""
import math, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import osprzet as o
proj, XB = sys.argv[1], float(sys.argv[2])
RK = float(sys.argv[3]) if len(sys.argv) > 3 else 4.5      # promien galki/kulki
CR = float(sys.argv[4]) if len(sys.argv) > 4 else 9.0       # promien korytarza (dlon: 30)
CL = float(sys.argv[5]) if len(sys.argv) > 5 else 70.0     # dlugosc korytarza
m = o.modul(proj)
ARM, ZAX = 22.0, 46.0
f = lambda x: f"{x:.3f}"
DIRS = {'plus_y': ('y', 1), 'minus_y': ('y', -1), 'plus_z': ('z', 1), 'minus_z': ('z', -1)}

def kat(th):
    sc = o.scena(m, th, 1, 5, m.DODATKI); bb = o.bboxy(o.forma(sc))
    y0, z0 = -ARM * math.sin(math.radians(th)), ZAX - ARM * math.cos(math.radians(th))
    names = [n for n in bb if n != 'korbka' and bb[n][1][0] > XB - 20 and bb[n][0][0] < XB + 20 + 70]
    s = sc + f"\nprobe = sphere({RK}) | move({f(XB)},{f(y0)},{f(z0)})"
    L = CL
    for d, (ax, sg) in DIRS.items():
        pos = (XB, y0 + sg * (RK + L / 2), z0) if ax == 'y' else (XB, y0, z0 + sg * (RK + L / 2))
        s += f"\ncor_{d} = cyl({CR}, {L}, segs=48, axis={ax}, at=({f(pos[0])},{f(pos[1])},{f(pos[2])}))"
    def mn(obj, nm):
        oo = o.forma(s + "\n" + "\n".join(f"clearance({obj}, {n})" for n in nm))
        r = sorted((0.0 if m_.group(3) else float(m_.group(2)), m_.group(1)) for m_ in re.finditer(rf"clearance\({obj}, (\w+)\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", oo))
        return r[0] if r else (99.0, '-')
    near = [n for n in bb if n != 'korbka' and bb[n][1][0] > XB - 60]
    return th, mn('probe', near), {d: mn(f'cor_{d}', names) for d in DIRS}

with ThreadPoolExecutor(4) as ex:
    for th, fr, cor in ex.map(kat, range(0, 360, 30)):
        print(th, "wolny promien", round(fr[0], 1), fr[1], "|", {d: (round(v[0], 1), v[1]) for d, v in cor.items()}, flush=True)
