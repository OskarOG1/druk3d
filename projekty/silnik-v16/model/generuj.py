"""Silnik v1.6 (V8 90): dluzszy trzpien raczki korbki (+15 mm) dla dostepu do chwytu obok kola paska i pompy.
Baza: silnik-v15 (zespol bez zmian poza czescia korbka). Uzycie: python3 .../generuj.py [forma.mjs]
"""
import importlib.util
import math
import sys
from pathlib import Path

_MY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("generuj_v15", _MY.parents[1] / "silnik-v15" / "model" / "generuj.py")
m15 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m15)
g1, f, pts = m15.g1, m15.f, m15.pts
EXTRA = 15.0
STEM = 25.0 + EXTRA          # dlugosc trzpienia (bylo 25)


def part_arm():
    rh = (g1.HEX + g1.CLR_HEX) / (2 * math.cos(math.pi / 6))
    return "\n".join([
        f'korbka = extrude2d({pts(g1.ARMP)}, 0, {f(g1.HEX_LEN)})',
        f'  | cut(cyl({f(rh)}, 30, segs=6))',
        f'  | add(cyl(4.5, {f(STEM + 0.02)}, segs=48, at=({f(g1.ARM)}, 0, 0), z0={f(g1.HEX_LEN - 0.02)}))',
        f'  | add(sphere(4.5) | move({f(g1.ARM)}, 0, {f(g1.HEX_LEN + STEM)}))',
        f'  | {g1.PLA2}'])


g1.part_arm = part_arm


def assembly(theta, eng=1):
    return m15.assembly(theta, eng)


def print_parts():
    return {"korbka": 'units("mm")\n' + part_arm()}


def main(out_dir=None):
    forma = sys.argv[1] if len(sys.argv) > 1 else str(_MY.parents[2] / ".narzedzia/forma/package/bin/forma.mjs")
    out = Path(out_dir) if out_dir else _MY.parent / "wyjscie"
    for d in ("stl", "skrypty", "podglad", "zlozenie"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for name, sc in print_parts().items():
        (out / "skrypty" / f"{name}.forma").write_text(sc)
        print(f"--- {name}\n{g1.run(forma, sc, ['--scene', '--out', str(out / 'stl' / f'{name}.stl')], out).strip()[:300]}")
    sc = assembly(60)
    (out / "skrypty" / "zlozenie_60st.forma").write_text(sc)
    print(g1.run(forma, sc, ["--scene", "--out", str(out / "zlozenie" / "silnik_v8_korbka.glb")], out)[-200:])


if __name__ == "__main__":
    main()
