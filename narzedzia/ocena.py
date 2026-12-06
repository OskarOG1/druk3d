"""Ocena techniczna oraz koszt i czas dla czesci STL projektu.

  python3 narzedzia/ocena.py <projekt> [--stol 320x330x330] [--cena 55] [--wypelnienie 15]

Czyta projekty/<projekt>/wyjscie/stl/*.stl i zapisuje projekty/<projekt>/4_ocena.md.
Pliki zaczynajace sie od "test_" (probki pasowan) sa liczone osobno.
"""
import argparse
import math
import re
import shutil
import struct
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORMA = ROOT / ".narzedzia" / "forma" / "package" / "bin" / "forma.mjs"
NAWIS_COS = math.cos(math.radians(45))   # sciana opadajaca bardziej niz 45 st od pionu
# sciany dokladnie 45 st. (n_z = -cos45) nie sa nawisem: tolerancja 0.005 na zaokraglenia STL


def czytaj_stl(p):
    b = p.read_bytes()
    n = struct.unpack("<I", b[80:84])[0] if len(b) >= 84 else 0
    if len(b) == 84 + 50 * n:
        return [struct.unpack("<9f", b[84 + 50 * i + 12:84 + 50 * i + 48]) for i in range(n)]
    v = [tuple(map(float, m)) for m in re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", b)]
    return [v[i] + v[i + 1] + v[i + 2] for i in range(0, len(v), 3)]


def analiza(p):
    tri = czytaj_stl(p)
    kl = lambda x, y, z: (round(x, 5), round(y, 5), round(z, 5))
    krawedzie = Counter()
    vol = 0.0
    xs, ys, zs = [], [], []
    for t in tri:
        a, b, c = kl(*t[0:3]), kl(*t[3:6]), kl(*t[6:9])
        for e in ((a, b), (b, c), (c, a)):
            krawedzie[tuple(sorted(e))] += 1
        vol += (t[0] * (t[4] * t[8] - t[5] * t[7]) - t[1] * (t[3] * t[8] - t[5] * t[6])
                + t[2] * (t[3] * t[7] - t[4] * t[6])) / 6
        xs += t[0::3]; ys += t[1::3]; zs += t[2::3]
    zmin = min(zs)
    nawis = 0.0
    for t in tri:
        u = [t[3 + i] - t[i] for i in range(3)]
        w = [t[6 + i] - t[i] for i in range(3)]
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        dl = math.sqrt(sum(c * c for c in n))
        if dl == 0:
            continue
        if n[2] / dl < -(NAWIS_COS + 0.005) and (t[2] + t[5] + t[8]) / 3 > zmin + 0.05:
            nawis += dl / 2
    zle = sum(1 for c in krawedzie.values() if c != 2)
    return dict(trojkaty=len(tri), szczelny=zle == 0, zle_krawedzie=zle, vol=vol / 1000,
                wym=(max(xs) - min(xs), max(ys) - min(ys), max(zs) - zmin), zmin=zmin, nawis=nawis)


def czas_min(txt):
    m = re.search(r"estimated printing time \(normal mode\) = ([^\n]+)", txt)
    if not m:
        return None
    jedn = dict(d=1440, h=60, m=1, s=1 / 60)
    return sum(float(v) * jedn[u] for v, u in re.findall(r"(\d+)([dhms])", m.group(1)))


def tnij(p, stol, wyp, cena, tmp):
    if not shutil.which("prusa-slicer"):
        return None
    g = tmp / (p.stem + ".gcode")
    x, y, z = stol
    cmd = ["prusa-slicer", "--export-gcode", "--fill-density", f"{wyp}%", "--filament-density", "1.24",
           "--filament-cost", str(cena), "--layer-height", "0.2", "--perimeters", "3",
           "--bed-shape", f"0x0,{x}x0,{x}x{y},0x{y}", "--max-print-height", str(z),
           "--center", f"{x / 2},{y / 2}", "-o", str(g), str(p)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0 or not g.exists():
        return dict(blad=(r.stderr or r.stdout)[-300:])
    txt = g.read_text(errors="ignore")
    gram = float(re.search(r"total filament used \[g\] = ([\d.]+)", txt).group(1))
    return dict(min=czas_min(txt), g=gram, zl=gram * cena / 1000)


def fmt_czas(m):
    return "?" if m is None else f"{int(m // 60)} h {int(round(m % 60))} min"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projekt")
    ap.add_argument("--stol", default="320x330x330", help="X x Y x Z w mm")
    ap.add_argument("--cena", type=float, default=55.0, help="zl za kg filamentu")
    ap.add_argument("--wypelnienie", type=int, default=15)
    ap.add_argument("--ruch-z-pliku", action="store_true",
                    help="zamiast uruchamiac sprawdz.py (dlugo) wczytaj wyjscie/sprawdz_ruchu.txt")
    a = ap.parse_args()
    stol = tuple(float(v) for v in a.stol.split("x"))
    proj = ROOT / "projekty" / a.projekt
    stl = sorted((proj / "wyjscie" / "stl").glob("*.stl"))
    if not stl:
        raise SystemExit(f"Brak plikow STL w {proj / 'wyjscie' / 'stl'}")
    tmp = ROOT / ".narzedzia" / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)

    wiersze, uwagi, suma = [], [], dict(g=0.0, zl=0.0, min=0.0, vol=0.0)
    for p in stl:
        an = analiza(p)
        sl = tnij(p, stol, a.wypelnienie, a.cena, tmp)
        miesci = all(an["wym"][i] <= stol[i] for i in range(3))
        if not an["szczelny"]:
            uwagi.append(f"{p.stem}: bryla nieszczelna ({an['zle_krawedzie']} zlych krawedzi).")
        if not miesci:
            uwagi.append(f"{p.stem}: nie miesci sie na stole {a.stol}.")
        if abs(an["zmin"]) > 0.01:
            uwagi.append(f"{p.stem}: czesc nie lezy na stole (min Z = {an['zmin']:.2f}).")
        if an["nawis"] > 5:
            uwagi.append(f"{p.stem}: {an['nawis']:.0f} mm2 nawisow > 45 st. Sprawdz w slicerze, czy to tylko male otwory/mostki.")
        if sl and "blad" in sl:
            uwagi.append(f"{p.stem}: blad slicera: {sl['blad']}")
        test = p.stem.startswith("test_")
        if sl and "g" in sl and not test:
            suma["g"] += sl["g"]; suma["zl"] += sl["zl"]; suma["min"] += sl["min"] or 0
        if not test:
            suma["vol"] += an["vol"]
        wiersze.append(
            f"| {p.stem} | {'tak' if an['szczelny'] else 'NIE'} | {'tak' if miesci else 'NIE'} | "
            f"{an['wym'][0]:.1f}×{an['wym'][1]:.1f}×{an['wym'][2]:.1f} | {an['vol']:.1f} | {an['nawis']:.0f} | "
            + (f"{fmt_czas(sl['min'])} | {sl['g']:.1f} | {sl['zl']:.2f} |" if sl and "g" in sl else "– | – | – |"))

    kolizje = ""
    spr = proj / "model" / "sprawdz.py"
    gotowy = proj / "wyjscie" / "sprawdz_ruchu.txt"
    if a.ruch_z_pliku and gotowy.exists():
        kolizje = gotowy.read_text(encoding="utf-8").strip()
        if "KOLIZJA" in kolizje:
            uwagi.append("Sprawdzenie ruchu (z pliku) zglosilo kolizje (ponizej).")
    elif spr.exists() and FORMA.exists():
        r = subprocess.run(["python3", str(spr), str(FORMA)], capture_output=True, text=True, cwd=spr.parent)
        kolizje = (r.stdout + r.stderr).strip()
        if "KOLIZJA" in kolizje or r.returncode != 0:
            uwagi.append("Sprawdzenie ruchu zglosilo kolizje lub blad (ponizej).")

    out = [f"# Ocena: {a.projekt}", "",
           f"Stol {a.stol} mm, PLA 1,24 g/cm³, wypelnienie {a.wypelnienie}%, 3 obrysy, warstwa 0,2 mm, "
           f"filament {a.cena:.0f} zł/kg.",
           "Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere "
           "czas bedzie inny, a gramy podobne.", "",
           "| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy >45° mm² | Czas | Gramy | Koszt zł |",
           "|---|---|---|---|---|---|---|---|---|", *wiersze, "",
           f"**Razem czesci (bez probek):** {suma['vol']:.1f} cm³ bryly, {suma['g']:.0f} g, "
           f"{fmt_czas(suma['min'])} druku (jedna po drugiej), filament {suma['zl']:.2f} zł.", "",
           "Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.", "",
           "## Uwagi", ""]
    out += [f"- {u}" for u in uwagi] or ["- Brak."]
    if kolizje:
        out += ["", "## Ruch i kolizje (model/sprawdz.py)", "", "```", kolizje, "```"]
    (proj / "4_ocena.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
