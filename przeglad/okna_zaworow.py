"""Przeglad: okna zaworow V8 z kodu (cam_lift z generatora) vs ruch tloka (kin). Wynik: zapłon, centra okien ssanie/wydech w cyklu 720."""
import os, sys, importlib.util, math
os.environ["SILNIK_TYP"] = "V8"
sys.path.insert(0, "projekty/silnik-v10/model")
spec = importlib.util.spec_from_file_location("v10", "projekty/silnik-v10/model/generuj.py"); v=importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
m3, m2, g1 = v.m3, v.m2, v.g1
def lift(side, i, k, th):
    base = m3.CAM_BASE_ANG[side][k-1]
    g = base + v.PSI[i]/2 + v.CAM_SHIFT.get((side,i),0.0) + th/2
    return max(m2.cam_lift(g - m3.DIR[side] + 90.0), 0.0)
def pist(side, i, th):
    te = th + v.PSI[i]; t = te+45 if side=="L" else 45-te
    return g1.kin(t)[0:2]
import numpy as np
res = {}
cyl = {("L",i): i+1 for i in range(4)}; cyl.update({("P",i): i+5 for i in range(4)})
for (side,i),n in sorted(cyl.items(), key=lambda kv: kv[1]):
    ths = np.arange(0,720,2.0)
    out = {}
    for k,name in ((1,"ssanie"),(2,"wydech")):
        L = np.array([lift(side,i,k,t) for t in ths]); on = ths[L>0.05]
        # srodek okna kolowo
        c = math.degrees(math.atan2(np.sin(np.radians(on*1)).mean(), np.cos(np.radians(on)).mean())) % 360 if False else None
        out[name] = (on.min(), on.max(), L.max())
    # TDC (gora): minimalne y?; kin(t) = py,pz ; TDC gdy t=0 (te+45=0)
    tdc = [t for t in ths if abs(((t + v.PSI[i] + 45) + 180) % 360 - 180) < 1.0] if side=="L" else [t for t in ths if abs(((45-(t+v.PSI[i])) + 180) % 360 - 180) < 1.0]
    res[n] = (side,i,out,tdc)
    print(n, side, "m%d"%i, {k:(f"{a:.0f}-{b:.0f} lift {c:.2f}") for k,(a,b,c) in out.items()}, "TDC@", tdc[:2], tdc[-2:])

print("--- analiza wzgledem TDC")
def center(ths, L):
    on = L > 0.05
    # srodek luku kolowego (okres 720)
    ang = np.radians(ths[on]/2)  # 720 -> 360
    c = math.degrees(math.atan2(np.sin(ang).sum(), np.cos(ang).sum()))*2 % 720
    return c, on.sum()*2.0
tab = {}
for (side,i),n in sorted(cyl.items(), key=lambda kv: kv[1]):
    ths = np.arange(0,720,1.0)
    tdc = (-45 - v.PSI[i]) % 360 if side=="L" else (45 - v.PSI[i]) % 360
    cs = center(ths, np.array([lift(side,i,1,t) for t in ths])); ce = center(ths, np.array([lift(side,i,2,t) for t in ths]))
    # TDC kandydaci tdc, tdc+360. Wydech centrowany F+270 => F = ce-270; ssanie F+450
    F_e = (ce[0]-270) % 720; F_s = (cs[0]-450) % 720
    tab[n] = (F_e, F_s, tdc)
    print(f"cyl{n} TDC mod360={tdc:3.0f} | wydech centrum {ce[0]:5.1f} (szer {ce[1]:.0f}) => F={F_e:5.1f} | ssanie centrum {cs[0]:5.1f} (szer {cs[1]:.0f}) => F={F_s:5.1f} | TDC zgodne z F: {(F_e-tdc)%360<1 or (tdc-F_e)%360<1}")
order = sorted(tab, key=lambda n: tab[n][0])
print("kolejnosc zaplonu wg okien wydechu:", "-".join(map(str,order)), "odstepy:", [round((tab[order[(j+1)%8]][0]-tab[order[j]][0])%720,1) for j in range(8)])
