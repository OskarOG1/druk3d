"""Przeglad: histogram nawisow (kat powierzchni od poziomu) dla STL; pomija sciany na zmin."""
import sys, numpy as np, struct
def load(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[80:84])[0]
    if len(b) == 84 + 50 * n:
        a = np.frombuffer(b[84:], dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]), count=n)
        return a['v'].astype(np.float64)
    import re
    v = np.array(re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", b), dtype=np.float64); return v.reshape(-1,3,3)
def main(p):
    t = load(p); u = t[:,1]-t[:,0]; w = t[:,2]-t[:,0]; n = np.cross(u,w); A = np.linalg.norm(n,axis=1)/2
    nz = n[:,2]/np.maximum(np.linalg.norm(n,axis=1),1e-12); zc = t[:,:,2].mean(1); zmin = t[:,:,2].min()
    ok = (zc > zmin+0.05)&(nz<0)
    ang = np.degrees(np.arccos(np.clip(-nz,-1,1)))   # kat normalnej od -Z; 0 = sufit plaski, 45 = sciana 45st od poziomu
    out = {}
    for lo, hi in [(0,1),(1,30),(30,44.9),(44.9,45.1),(45.1,50),(50,70),(70,89.9)]:
        m = ok&(ang>=lo)&(ang<hi); out[f"{lo}-{hi}"] = round(A[m].sum(),1)
    return out
for p in sys.argv[1:]: print(p.split('/')[-1], main(p))
