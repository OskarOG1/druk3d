"""Podglady: PNG (zlozenie z plyta i bez, widok z gory) oraz GIF-y: obrot korbki na kazdym biegu i cykl zmiany biegow.

Uzycie: python3 podglad.py [forma.mjs] [katalog_wyjsciowy]
"""
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generuj as g
from PIL import Image

HERE = Path(__file__).resolve().parent
F = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[2] / ".narzedzia/forma/package/bin/forma.mjs")
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "wyjscie" / "podglad"
OUT.mkdir(parents=True, exist_ok=True)
CUT = '\ndel("plyta_zmiany")\ndel("kolek_plyty_1")\ndel("kolek_plyty_2")\ndel("sciana_przod")'


def render(sc, png, view="iso", size=480):
    p = subprocess.run(["node", F, "eval", "--strict", "--scene", "--render", str(png), "--view", view, "--size", str(size)],
                       input=sc, text=True, capture_output=True)
    if p.returncode:
        raise SystemExit(p.stderr + p.stdout[-500:])


def gif(frames_sc, name, view="iso", ms=70):
    tmp = Path(tempfile.mkdtemp())
    paths = [tmp / f"{i:03d}.png" for i in range(len(frames_sc))]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda a: render(a[0], a[1], view), zip(frames_sc, paths)))
    ims = [Image.open(p).convert("P", palette=Image.ADAPTIVE) for p in paths]
    ims[0].save(OUT / name, save_all=True, append_images=ims[1:], duration=ms, loop=0, optimize=True)


if __name__ == "__main__":
    render(g.assembly(5, 20), OUT / "zlozenie_z_plyta_iso.png", "iso", 900)
    render(g.assembly(5, 20) + CUT, OUT / "zlozenie_bez_plyty_iso.png", "iso", 900)
    render(g.assembly(5, 20) + CUT, OUT / "zlozenie_gora.png", "top", 900)
    render(g.assembly(2, 20) + CUT, OUT / "zlozenie_1bieg_gora.png", "top", 900)
    render(g.assembly(0, 20) + CUT, OUT / "zlozenie_wsteczny_gora.png", "top", 900)
    # GIF 1: obrot korbki (36 klatek co 10 st) na 1 biegu i na wstecznym, bez plyty
    gif([g.assembly(2, t) + CUT for t in range(0, 360, 10)], "obrot_1bieg.gif", "top")
    gif([g.assembly(0, t) + CUT for t in range(0, 360, 10)], "obrot_wsteczny.gif", "top")
    # GIF 2: zmiana biegow R-N-1-2-3-4, plyta widoczna, jedna klatka na stan
    gif([g.assembly(s, 30 * s) + CUT.replace('\ndel("plyta_zmiany")\ndel("kolek_plyty_1")\ndel("kolek_plyty_2")', '') for s in range(6)] * 1,
        "zmiana_biegow.gif", "top", 600)
