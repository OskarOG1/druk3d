import zipfile, re, sys, glob, numpy as np
import xml.etree.ElementTree as ET
for f in sorted(glob.glob("projekty/*/wydania/*/*.3mf")):
    z = zipfile.ZipFile(f); names = z.namelist()
    mdl = [n for n in names if n.endswith(".model")]
    root = ET.fromstring(z.read("3D/3dmodel.model")); ns = {"m": root.tag.split('}')[0][1:]}
    objs = {}
    for o in root.iter("{%s}object" % ns["m"]):
        vs = o.findall(".//m:vertex", ns)
        if vs: objs[o.get("id")] = np.array([[float(v.get(k)) for k in "xyz"] for v in vs])
    items = root.findall(".//m:build/m:item", ns)
    bb = []
    for it in items:
        T = np.array([float(x) for x in it.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0").split()]).reshape(4, 3)
        v = objs[it.get("objectid")]; w = v @ T[:3] + T[3]
        bb.append((w.min(0), w.max(0), it.get("objectid")))
    mn = np.min([b[0] for b in bb], 0); mx = np.max([b[1] for b in bb], 0)
    # nakladanie bbox XY
    ov = 0
    for i in range(len(bb)):
        for j in range(i+1, len(bb)):
            a, b = bb[i], bb[j]
            if a[0][0] < b[1][0] and b[0][0] < a[1][0] and a[0][1] < b[1][1] and b[0][1] < a[1][1]: ov += 1
    print(f"{f.split('projekty/')[1]:60s} szt={len(bb):3d} x[{mn[0]:.0f},{mx[0]:.0f}] y[{mn[1]:.0f},{mx[1]:.0f}] z[{mn[2]:.1f},{mx[2]:.1f}] nakl={ov}")
