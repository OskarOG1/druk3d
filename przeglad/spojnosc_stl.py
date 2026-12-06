import glob, re, sys, os, numpy as np, hashlib
sys.path.insert(0, "przeglad"); from nawisy import load
for proj in sorted(glob.glob("projekty/*/")):
    name = proj.split('/')[-2]
    oc = open(proj+"4_ocena.md").read()
    rows = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in re.finditer(r"^\| (\w+) \| tak \| (?:tak|nie) \| [\d.×]+ \| ([\d.]+) \| (\d+) \|", oc, re.M)}
    rel = sorted(glob.glob(proj+"wydania/*/stl/*.stl")); wy = {os.path.basename(p): p for p in glob.glob(proj+"wyjscie/stl/*.stl")}
    for p in rel:
        b = os.path.basename(p); st = b[:-4]
        if b in wy and hashlib.md5(open(p,'rb').read()).hexdigest()!=hashlib.md5(open(wy[b],'rb').read()).hexdigest():
            print(name, "ROZNY STL wydanie vs wyjscie:", b)
        t = load(p); v = np.einsum('ij,ij->i', t[:,0], np.cross(t[:,1], t[:,2])).sum()/6/1000
        if st in rows and abs(rows[st][0]-v) > 0.3: print(name, f"objetosc {st}: ocena {rows[st][0]} vs STL {v:.1f}")
        if st not in rows and not st.startswith("test_"): print(name, "brak w ocenie (STL w wydaniu):", st)
    for st in rows:
        if not any(os.path.basename(p)==st+".stl" for p in rel) and not st.startswith("test_"): print(name, "w ocenie, brak STL w wydaniu:", st)
