"""Skladanie wydania osprzetu: ocena, STL, stol 3MF, podglady calego zespolu, ZIP. INSTRUKCJA.md i ZMIANY.md pisze czlowiek/Claude wczesniej.

  python3 narzedzia/wydanie_osprzet.py <projekt> <wersja>      np. silnik-v16 v1.6-test
"""
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osprzet as o

proj, wer = sys.argv[1], sys.argv[2]
dodatki = []
mod = o.modul(proj)
if hasattr(mod, "DODATKI"):
    dodatki = mod.DODATKI
R = o.P / proj
W = R / "wydania" / wer
(W / "stl").mkdir(parents=True, exist_ok=True)
(W / "podglad").mkdir(exist_ok=True)
subprocess.run(["python3", str(o.ROOT / "narzedzia/ocena.py"), proj, "--stol", "350x320x325", "--ruch-z-pliku"], check=True, stdout=subprocess.DEVNULL)
for f in (R / "wyjscie" / "stl").glob("*.stl"):
    shutil.copy(f, W / "stl" / f.name)
stl = sorted(str(p) for p in (W / "stl").glob("*.stl"))
subprocess.run(["python3", str(o.ROOT / "narzedzia/stol3mf.py"), "--stol", "350x320", "-o", str(W / "stol_czesci.3mf"), *stl], check=True)
sc = o.scena(mod, 60, 1, 5, dodatki)
(R / "wyjscie" / "skrypty").mkdir(exist_ok=True)
(R / "wyjscie" / "skrypty" / "zlozenie_60st.forma").write_text(sc)
for view in ("iso", "top"):
    out = R / "wyjscie" / "podglad" / f"zlozenie_{view}.png"
    out.parent.mkdir(exist_ok=True)
    subprocess.run(["node", o.FORMA, "eval", "--strict", "--scene", "--render", str(out), "--view", view, "--size", "1200"],
                   input=sc, text=True, capture_output=True)
    shutil.copy(out, W / "podglad" / out.name)
zp = R / "wydania" / f"{proj}_{wer}.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(W.rglob("*")):
        if p.is_file():
            z.write(p, f"{wer}/{p.relative_to(W)}")
print("OK", zp)
