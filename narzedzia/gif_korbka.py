"""GIF pelnego obrotu korbki (v1.13): obudowy przezroczyste, zielony walec = korytarz dloni Ø60 od gory, pomaranczowa kula = 40 mm wolnego wokol galki.
  python3 narzedzia/gif_korbka.py <projekt> <wyjscie.gif>"""
import math, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import osprzet as o
import importlib.util
proj, out_gif = sys.argv[1], Path(sys.argv[2])
mod = o.modul(proj)
src = Path(__file__).with_name("gif_zespol.py").read_text()
OB = re.search(r'OBUDOWY = re\.compile\((.*?)\)\n', src, re.S).group(1)
OBUDOWY = re.compile(eval("(" + OB + ")"))
TMP = Path(tempfile.gettempdir()) / f"gif_{out_gif.stem}"; TMP.mkdir(parents=True, exist_ok=True)
XB, ARM, ZAX, RK = 236.0, 22.0, 46.0, 8.0
def glass(sc):
    out = []
    for b in re.split(r"(?m)^(?=[A-Za-z_]\w* = )", sc):
        m = re.match(r"([A-Za-z_]\w*) = ", b)
        if m and not m.group(1).startswith("_") and OBUDOWY.match(m.group(1)):
            b = b.rstrip("\n") + "\n  | color(0.80, 0.84, 0.90, 0.13)\n"
        out.append(b)
    return "".join(out)
def render(a):
    i, th = a
    y0, z0 = -ARM * math.sin(math.radians(th)), ZAX - ARM * math.cos(math.radians(th))
    sc = glass(o.scena(mod, th, 1, 5, mod.DODATKI))
    sc += f"\nstrefa = sphere({RK+40}) | move({XB},{y0:.3f},{z0:.3f}) | color(1.0,0.6,0.1,0.10)"
    sc += f"\nreka = cyl(30, 60, segs=48, axis=z, at=({XB},{y0:.3f},{z0+RK+30:.3f})) | color(0.2,0.8,0.3,0.30)"
    ps = []
    for v in ("iso", "right"):
        p = TMP / f"k{i:03d}_{v}.png"
        subprocess.run(["node", o.FORMA, "eval", "--strict", "--scene", "--render", str(p), "--view", v, "--size", "1100"], input=sc, text=True, capture_output=True)
        ps.append(p)
    return ps
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(render, list(enumerate(range(0, 360, 15)))))
def crop_all(ims):
    bg = ims[0].getpixel((3, 60)); box = None
    for im in ims:
        im = im.copy(); ImageDraw.Draw(im).rectangle((0, 0, 90, 40), fill=bg)
        b = ImageChops.difference(im, Image.new("RGB", im.size, bg)).convert("L").point(lambda v: 255 if v > 18 else 0).getbbox()
        if b: box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    return bg, (max(box[0]-12, 0), max(box[1]-12, 0), min(box[2]+12, ims[0].width), min(box[3]+12, ims[0].height))
cols = []
for k in range(2):
    ims = [Image.open(r[k]).convert("RGB") for r in res]
    bg, box = crop_all(ims); W = 600
    cols.append((bg, [(lambda c: c.resize((W, int(c.height * W / c.width)), Image.LANCZOS))(im.crop(box)) for im in ims]))
bg = cols[0][0]; fr = []
for i in range(len(res)):
    a, b = cols[0][1][i], cols[1][1][i]
    h = max(a.height, b.height)
    f = Image.new("RGB", (1200, h + 24), bg); f.paste(a, (0, 0)); f.paste(b, (600, 0))
    ImageDraw.Draw(f).text((6, h + 6), f"v1.13: korbka {i*15} z 360 st., jeden chwyt od gory (zielony walec Ø60), pomaranczowa kula = 40 mm wolnego od galki", fill=(30, 30, 30))
    fr.append(f.quantize(colors=128, method=Image.MEDIANCUT, dither=Image.NONE))
fr[0].save(out_gif, save_all=True, append_images=fr[1:], duration=120, loop=0, optimize=True, disposal=1)
print("OK", out_gif, len(fr), out_gif.stat().st_size // 1024, "KB")
