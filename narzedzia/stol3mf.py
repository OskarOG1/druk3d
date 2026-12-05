"""Ukladanie czesci STL na stole i eksport 3MF ze sprawdzeniem.

  python3 narzedzia/stol3mf.py --stol 350x320 -o stol.3mf czesc1.stl czesc2.stl ...

Czesci sa ukladane rzedami (odstep 10 mm, margines 10 mm), przesuwane we wlasnym zakresie,
eksportowane przez PrusaSlicer z --dont-arrange, a potem gotowy 3MF jest czytany z powrotem.
Skrypt sprawdza, czy kazdy obiekt lezy na stole i czy zadne dwa sie nie nakladaja.
"""
import argparse
import re
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ODSTEP, MARGINES = 10.0, 10.0


def czytaj(p):
    b = Path(p).read_bytes()
    n = struct.unpack("<I", b[80:84])[0]
    if len(b) != 84 + 50 * n:
        sys.exit(f"{p}: oczekiwano binarnego STL")
    return b, n


def granice(b, n):
    xs, ys = [], []
    for i in range(n):
        v = struct.unpack("<9f", b[84 + 50 * i + 12:84 + 50 * i + 48])
        xs += v[0::3]; ys += v[1::3]
    return min(xs), max(xs), min(ys), max(ys)


def przesun(b, n, dx, dy, out):
    o = bytearray(b)
    for i in range(n):
        off = 84 + 50 * i + 12
        v = list(struct.unpack("<9f", b[off:off + 36]))
        for k in range(3):
            v[3 * k] += dx; v[3 * k + 1] += dy
        o[off:off + 36] = struct.pack("<9f", *v)
    Path(out).write_bytes(bytes(o))


def uloz(czesci, sx, sy):
    """Rzedy wzdluz X, najwyzsze (w Y) najpierw. Zwraca {plik: (x0, y0)} lewego dolnego rogu."""
    kol = sorted(czesci, key=lambda c: -(c[2]))
    poz, x, y, rzad = {}, MARGINES, MARGINES, 0.0
    for p, w, h in kol:
        if x + w > sx - MARGINES and x > MARGINES:
            x, y, rzad = MARGINES, y + rzad + ODSTEP, 0.0
        if x + w > sx - MARGINES or y + h > sy - MARGINES:
            sys.exit(f"Nie miesci sie: {Path(p).name} ({w:.1f} x {h:.1f}) na stole {sx:.0f} x {sy:.0f}")
        poz[p] = (x, y)
        x += w + ODSTEP
        rzad = max(rzad, h)
    return poz


def sprawdz_3mf(plik, sx, sy):
    m = zipfile.ZipFile(plik).read("3D/3dmodel.model").decode()
    obj = {}
    for oid, body in re.findall(r'<object id="(\d+)"[^>]*>(.*?)</object>', m, re.S):
        obj[oid] = [tuple(map(float, v)) for v in
                    re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', body)]
    pud = []
    for oid, tr in re.findall(r'<item objectid="(\d+)" transform="([^"]+)"', m):
        t = [float(v) for v in tr.split()]
        X = [x * t[0] + y * t[3] + z * t[6] + t[9] for x, y, z in obj[oid]]
        Y = [x * t[1] + y * t[4] + z * t[7] + t[10] for x, y, z in obj[oid]]
        pud.append((min(X), max(X), min(Y), max(Y)))
    bledy = []
    for i, b in enumerate(pud):
        if b[0] < -0.01 or b[2] < -0.01 or b[1] > sx + 0.01 or b[3] > sy + 0.01:
            bledy.append(f"obiekt {i + 1} poza stolem: X {b[0]:.1f}..{b[1]:.1f}, Y {b[2]:.1f}..{b[3]:.1f}")
        for j in range(i + 1, len(pud)):
            c = pud[j]
            if b[0] < c[1] and c[0] < b[1] and b[2] < c[3] and c[2] < b[3]:
                bledy.append(f"obiekty {i + 1} i {j + 1} nakladaja sie")
    X0 = min(b[0] for b in pud); X1 = max(b[1] for b in pud)
    Y0 = min(b[2] for b in pud); Y1 = max(b[3] for b in pud)
    return len(pud), (X0, X1, Y0, Y1), bledy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stol", required=True, help="X x Y w mm, np. 350x320")
    ap.add_argument("-o", required=True)
    ap.add_argument("stl", nargs="+")
    a = ap.parse_args()
    sx, sy = (float(v) for v in a.stol.split("x")[:2])
    dane = {p: czytaj(p) for p in a.stl}
    gr = {p: granice(*dane[p]) for p in a.stl}
    poz = uloz([(p, g[1] - g[0], g[3] - g[2]) for p, g in gr.items()], sx, sy)
    with tempfile.TemporaryDirectory() as tmp:
        pliki = []
        for p in a.stl:
            x0, y0 = poz[p]
            out = Path(tmp) / Path(p).name
            przesun(*dane[p], x0 - gr[p][0], y0 - gr[p][2], out)
            pliki.append(str(out))
        r = subprocess.run(["prusa-slicer", "--export-3mf", "--merge", "--dont-arrange",
                            "--bed-shape", f"0x0,{sx:g}x0,{sx:g}x{sy:g},0x{sy:g}", "-o", a.o, *pliki],
                           capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(r.stdout + r.stderr)
    n, (X0, X1, Y0, Y1), bledy = sprawdz_3mf(a.o, sx, sy)
    print(f"{a.o}: {n} obiektow, zajete X {X0:.1f}..{X1:.1f}, Y {Y0:.1f}..{Y1:.1f} na stole {sx:g} x {sy:g}")
    if bledy:
        print("BLEDY:\n  " + "\n  ".join(bledy))
        sys.exit(1)
    print("OK: wszystko na stole, bez nakladania")


if __name__ == "__main__":
    main()
