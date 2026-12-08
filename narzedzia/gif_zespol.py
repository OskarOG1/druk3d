"""GIF calego zespolu (silnik + osprzet v1.7-v1.11 + skrzynia + wydech): cykl 720 st. na 4. biegu i zmiana biegow z obracajacym sie walem napednym.
  python3 narzedzia/gif_zespol.py <projekt> <wyjscie.gif> [przezroczysty]
"""
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osprzet as o

proj, out_gif = sys.argv[1], Path(sys.argv[2])
przezr = len(sys.argv) > 3
mod = o.modul(proj)
TMP = Path(tempfile.gettempdir()) / f"gif_{out_gif.stem}"
TMP.mkdir(parents=True, exist_ok=True)
OBUDOWY = re.compile(r"^(blok_V|glowica|pokrywa|miska|podest|podstawa|plyta|dzwon|sk_sciana|sk_przegroda|sk_podstawa|sk_plyta_zmiany|kolektor|tlumik|podpora|"
                     r"filtr_powietrza|gaznik|chlodnica|oslona|obudowa|waz_|podstawka|lapa|uchwyt|rozrusznik|filtr_oleju|pompa_paliwa|odpowietrzenie|aparat|swieca|przewod|"
                     r"alternator|pompa_wody|plyta_pompy|wentylator|kolo_alternatora|pasek|tarcza_silnika)")
STAN = ["R", "N", "1", "2", "3", "4"]


def glass(sc):
    out = []
    for b in re.split(r"(?m)^(?=[A-Za-z_]\w* = )", sc):
        m = re.match(r"([A-Za-z_]\w*) = ", b)
        if m and not m.group(1).startswith("_") and OBUDOWY.match(m.group(1)):
            b = b.rstrip("\n") + "\n  | color(0.80, 0.84, 0.90, 0.13)\n"
        out.append(b)
    return "".join(out)


klatki = []   # (theta, stan, podpis)
for th in range(0, 720, 20):
    klatki.append((th, 5, f"4 bieg, sprzeglo zalaczone, wal {th % 360}° (cykl 720°)"))
for st in (2, 3, 4, 5, 1, 0):
    for k in range(6):
        klatki.append(((k * 30 + 100 * st) % 720, st, f"zmiana biegow: {STAN[st]}" + (", wal napedowy stoi" if st == 1 else ", wal napedowy sie obraca")))


def render(i):
    th, st, cap = klatki[i]
    sc = o.scena(mod, th, 1, st, mod.DODATKI)
    if przezr:
        sc = glass(sc)
    p = TMP / f"k{i:03d}.png"
    subprocess.run(["node", o.FORMA, "eval", "--strict", "--scene", "--render", str(p), "--view", "iso", "--size", "1100"], input=sc, text=True, capture_output=True)
    return p


with ThreadPoolExecutor(4) as ex:
    pliki = list(ex.map(render, range(len(klatki))))
ims = [Image.open(p).convert("RGB") for p in pliki]
bg = ims[0].getpixel((3, 60))
box = None
for im in ims:
    d = Image.new("RGB", im.size, bg)
    from PIL import ImageChops
    im = im.copy(); ImageDraw.Draw(im).rectangle((0, 0, 90, 40), fill=bg)   # etykieta widoku
    b = ImageChops.difference(im, d).convert("L").point(lambda v: 255 if v > 18 else 0).getbbox()
    if b:
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
pad = 12
box = (max(box[0] - pad, 0), max(box[1] - pad, 0), min(box[2] + pad, ims[0].width), min(box[3] + pad, ims[0].height + 0))
W = 900
fr = []
for im, (th, st, cap) in zip(ims, klatki):
    c = im.crop(box)
    c = c.resize((W, int(c.height * W / c.width)), Image.LANCZOS)
    c2 = Image.new("RGB", (W, c.height + 22), bg)
    c2.paste(c, (0, 0))
    ImageDraw.Draw(c2).text((6, c.height + 5), cap, fill=(30, 30, 30))
    fr.append(c2.quantize(colors=128, method=Image.MEDIANCUT, dither=Image.NONE))
fr[0].save(out_gif, save_all=True, append_images=fr[1:], duration=100, loop=0, optimize=True, disposal=1)
print("OK", out_gif, len(fr), "klatek", out_gif.stat().st_size // 1024, "KB")
