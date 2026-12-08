"""Podglady: zlozenie (iso, quad), animacja obrotu (GIF), stol z czesciami do druku.

Uzycie (z katalogu glownego repo):  python3 projekty/silnik/model/podglady.py
Wymaga: Pillow (GIF).
"""
import subprocess
import sys
from pathlib import Path

import generuj as g

TU = Path(__file__).resolve().parent
FORMA = str(TU.parents[3] / ".narzedzia/forma/package/bin/forma.mjs")
OUT = TU.parent / "wyjscie" / "podglad"


def render(script, png, view):
    r = subprocess.run(["node", FORMA, "eval", "--strict", "--scene", "--render", str(png), "--view", view],
                       input=script, text=True, capture_output=True)
    if r.returncode != 0 or "ERR" in r.stdout:
        sys.exit(r.stdout + r.stderr)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    render(g.assembly(60), OUT / "zlozenie_iso.png", "iso")
    render(g.assembly(60), OUT / "zlozenie_quad.png", "quad")

    from PIL import Image
    tmp = TU.parents[3] / ".narzedzia" / "tmp" / "klatki"
    tmp.mkdir(parents=True, exist_ok=True)
    klatki = []
    for th in range(0, 360, 15):
        p = tmp / f"{th:03d}.png"
        render(g.assembly(th), p, "front")
        klatki.append(Image.open(p).convert("P", palette=Image.ADAPTIVE))
    klatki[0].save(OUT / "obrot.gif", save_all=True, append_images=klatki[1:], duration=90, loop=0)

    poz = {"podstawa": (-100, 90), "blok_cylindra": (0, 100), "wal_polowa_napedowa": (70, 100),
           "wal_polowa_wolna": (70, 40), "korbka": (125, 100), "korbowod": (-120, -40), "tlok": (-60, 0)}
    s = ['units("mm")', 'stol = box(320, 330, 1, z0=-1) | color(0.85, 0.85, 0.85)']
    for n, sc in g.print_parts().items():
        x, y = poz[n]
        s.append("\n".join(sc.splitlines()[1:]) + f"\n  | move({x}, {y}, 0)")
    render("\n".join(s), OUT / "stol_wydruku.png", "iso")
    print("Podglady w", OUT)


if __name__ == "__main__":
    main()
