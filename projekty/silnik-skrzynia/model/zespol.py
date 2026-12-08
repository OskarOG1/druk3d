"""Zespol silnik V8 (v1.2: sprzeglo klowe + dzwon + podest) + skrzynia biegow, w jednym ukladzie wspolrzednych (silnik).

Skrzynia stoi na stole (z = -24 w ukladzie silnika), obrocona o 180 st. wokol pionu: x_silnik = X_GB0 - x_skrzyni, y -> -y.
Czesci skrzyni dostaja prefiks sk_. Bez korbki skrzyni (napedza silnik). tuleja_wejsciowa silnika zastepuje tuleje_sprzegla skrzyni.
Uzycie: python3 zespol.py [forma.mjs] [katalog_wyjsciowy]  -> podglady scen
"""
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


sk = _load("gen_skrzynia", HERE / "generuj.py")
en = _load("gen_v12", ROOT / "projekty" / "silnik-v12" / "model" / "generuj.py")
moc = _load("mocowanie", HERE / "mocowanie.py")
moc.patch(en)
f = sk.f
TRANS = f'\n  | rot(0, 0, 180) | move({f(en.X_GB0)}, 0, {f(en.TABLE_Z)})'
SKIP = {"korbka"}


def gearbox_scene(state, th_in):
    sc = sk.assembly(state, th_in)
    blocks = re.split(r"(?m)^(?=[A-Za-z_]\w* = )", sc)
    out = []
    for b in blocks:
        m = re.match(r"([A-Za-z_]\w*) = ", b)
        if not m or m.group(1) in SKIP:
            continue
        b = b.rstrip("\n")
        n = m.group(1)
        out.append(f"sk_{n} = " + b[m.end():] + TRANS)
    return "\n".join(out)


def assembly(state, theta, eng=1):
    """theta: kat korby silnika; kat walu wejsciowego skrzyni sprzezony z walem silnika (sprzeglo zalaczone)."""
    th_in = (theta + en.PSI[0]) % 360   # kat obrotu w ukladzie skrzyni (obrocona o 180 st. => znak przeciwny)
    return en.assembly(theta, eng) + "\n" + gearbox_scene(state, th_in)


if __name__ == "__main__":
    forma = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / ".narzedzia/forma/package/bin/forma.mjs")
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "wyjscie" / "zespol"
    out.mkdir(parents=True, exist_ok=True)
    sc = assembly(5, 60, 1)
    (out / "zespol_4bieg.forma").write_text(sc)
    for view in ("iso", "top", "front"):
        print(sk.g1.run(forma, sc, ["--scene", "--render", str(out / f"zespol_{view}.png"), "--view", view, "--size", "1000"], out)[-200:])
