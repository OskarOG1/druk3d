"""Wspolne narzedzia dla wydan osprzetu V8 (silnik-v16 i dalsze): test kolizji CALEGO zespolu, eksport czesci, stol 3MF, pakiet.

Modul wydania (projekty/silnik-v1x/model/generuj.py) musi miec:
  assembly(theta, eng) -> skrypt forma silnika (wszystko z poprzednich wydan + nowe)
  NOWE -> lista nazw nowych czesci w scenie
  STYKI -> lista par wzorcow fnmatch (zamierzone styki, np. ("swieca_*", "glowica_*"))
  print_parts() -> {nazwa: skrypt forma jednej czesci w pozycji do druku}
Uzycie:
  python3 narzedzia/osprzet.py test  <projekt> [krok=90]       # 720 st., caly zespol (silnik + skrzynia + wydech)
  python3 narzedzia/osprzet.py stl   <projekt>                 # STL czesci nowych do wyjscie/stl
"""
import fnmatch
import importlib.util
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "projekty"
FORMA = str(ROOT / ".narzedzia/forma/package/bin/forma.mjs")
MARG = 0.5


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def modul(projekt):
    return load("gen_" + projekt.replace("-", "_"), P / projekt / "model" / "generuj.py")


_cache = {}


def _zewn():
    if not _cache:
        sys.path.insert(0, str(P / "silnik-wydech" / "model"))
        sys.path.insert(0, str(P / "silnik-skrzynia" / "model"))
        import zespol as z
        _cache["z"] = z
        _cache["wy"] = load("wy", P / "silnik-wydech" / "model" / "generuj.py")
    return _cache["z"], _cache["wy"]


def forma(sc, args=()):
    return subprocess.run(["node", FORMA, "eval", "--strict", *args], input=sc, text=True, capture_output=True).stdout


def scena(mod, th, eng=1, bieg=5, dodatki=()):
    """caly zespol: silnik (mod) + skrzynia + wydech + dodatki (skrypty forma, np. wal napedowy, ktory zalezy od skrzyni)."""
    z, wy = _zewn()
    sc = mod.assembly(th, eng) + "\n" + z.gearbox_scene(bieg, (th + z.en.PSI[0]) % 360) + "\n" + "\n".join(wy.scene())
    for d in dodatki:
        sc += "\n" + (d(sc) if callable(d) else d)   # callable dostaje caly skrypt sceny (np. by powtorzyc ruch czesci skrzyni)
    return sc


def bboxy(out):
    bb = {}
    for m in re.finditer(r"^- (\w+): .*?bbox=\[([-\d.,]+)\]\.\.\[([-\d.,]+)\]", out, re.M):
        bb[m.group(1)] = ([float(x) for x in m.group(2).split(",")], [float(x) for x in m.group(3).split(",")])
    return bb


def styk(a, b, styki):
    for p, q in styki:
        if (fnmatch.fnmatch(a, p) and fnmatch.fnmatch(b, q)) or (fnmatch.fnmatch(b, p) and fnmatch.fnmatch(a, q)):
            return True
    return False


def kat(mod, th, eng, bieg, lim, dodatki=()):
    sc = scena(mod, th, eng, bieg, dodatki)
    out = forma(sc)
    bb = bboxy(out)
    nowe = [n for n in bb if any(fnmatch.fnmatch(n, w) for w in mod.NOWE)]
    pary = set()
    for a in nowe:
        for c in bb:
            if c == a:
                continue
            (a0, a1), (c0, c1) = bb[a], bb[c]
            if all(a0[k] - MARG - lim <= c1[k] and c0[k] - MARG - lim <= a1[k] for k in range(3)):
                pary.add(tuple(sorted((a, c))))
    pary = sorted(pary)
    w = {}
    for i in range(0, len(pary), 150):
        part = pary[i:i + 150]
        o = forma(sc + "\n" + "\n".join(f"clearance({a}, {c})" for a, c in part))
        for a, c in part:
            m = re.search(rf"clearance\({a}, {c}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", o)
            if not m:
                raise SystemExit(f"brak wyniku {th} {a}/{c}\n{o[-400:]}")
            w[(a, c)] = 0.0 if m.group(2) else float(m.group(1))
    return th, len(nowe), w


def test(projekt, krok=90, bieg=5, eng=1, lim=3.0, dodatki=None):
    mod = modul(projekt)
    if dodatki is None:
        dodatki = getattr(mod, "DODATKI", ())
    with ThreadPoolExecutor(4) as ex:
        wyn = list(ex.map(lambda th: kat(mod, th, eng, bieg, lim, dodatki), range(0, 720, krok)))
    zle, naj = 0, {}
    linie = []
    for th, n, w in wyn:
        for p, d in w.items():
            if styk(*p, mod.STYKI):
                continue
            if d <= 0:
                linie.append(f"KOLIZJA {th} st {p[0]} / {p[1]}")
                zle += 1
            if d < naj.get(p, (1e9,))[0]:
                naj[p] = (d, th)
    linie.append(f"Czesci nowe w scenie: {wyn[0][1]}, kroki co {krok} st. (0-{720 - krok}), caly zespol: silnik + skrzynia (bieg {bieg}) + wydech.")
    linie.append("Najmniejsze luzy (poza zamierzonymi stykami):")
    for p, (d, th) in sorted(naj.items(), key=lambda kv: kv[1][0])[:15]:
        linie.append(f"  {p[0]:26s} / {p[1]:26s} {d:6.3f} mm (przy {th} st)")
    linie.append("WYNIK: " + ("KOLIZJE" if zle else "brak kolizji"))
    txt = "\n".join(linie)
    (P / projekt / "wyjscie").mkdir(exist_ok=True)
    (P / projekt / "wyjscie" / "sprawdz_ruchu.txt").write_text(txt + "\n")
    print(txt)
    return zle == 0


def stl(projekt):
    mod = modul(projekt)
    out = P / projekt / "wyjscie"
    for d in ("stl", "skrypty", "podglad"):
        (out / d).mkdir(parents=True, exist_ok=True)
    for name, sc in mod.print_parts().items():
        (out / "skrypty" / f"{name}.forma").write_text(sc)
        o = subprocess.run(["node", FORMA, "eval", "--strict", "--scene", "--out", str(out / "stl" / f"{name}.stl")],
                           input=sc, text=True, capture_output=True)
        if o.returncode != 0 or "WT=ok" not in o.stdout:
            print(sc[:2500], o.stdout[-800:], o.stderr[-400:])
            raise SystemExit(f"blad {name}")
        print(name, re.search(r"size=\S+", o.stdout).group(0) if re.search(r"size=\S+", o.stdout) else "")


if __name__ == "__main__":
    cmd, proj = sys.argv[1], sys.argv[2]
    if cmd == "test":
        sys.exit(0 if test(proj, int(sys.argv[3]) if len(sys.argv) > 3 else 90) else 1)
    elif cmd == "stl":
        stl(proj)


def lista(projekt, wersja, opis, ilosci, kupne=""):
    """dopisuje sekcje do /mnt/project-files/silnik-zestaw/lista_czesci.md na podstawie 4_ocena.md"""
    rows = []
    for l in (P / projekt / "4_ocena.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in l.strip("|").split("|")]
        if l.startswith("|") and len(c) >= 9 and c[0] not in ("Czesc", "---") and not c[0].startswith("---"):
            rows.append(c)
    out, sg, st = [f"\n## Osprzęt {wersja} ({opis})", "| Część | Szt. | Wydanie | Wymiary mm | Czas/szt. | g/szt. | g razem |", "|---|---|---|---|---|---|---|"], 0.0, 0
    for c in rows:
        n = ilosci.get(c[0], 1)
        g = float(c[7])
        sg += g * n
        st += n
        out.append(f"| {c[0]} | {n} | {wersja} | {c[3]} | {c[6]} | {c[7]} | {round(g * n)} |")
    out.append(f"**Razem:** {st} szt. w {len(rows)} pozycjach, ok. {round(sg)} g (czas sekwencyjnie wg 4_ocena.md × szt.). {kupne}")
    p = Path("/mnt/project-files/silnik-zestaw/lista_czesci.md")
    p.write_text(p.read_text(encoding="utf-8").rstrip("\n") + "\n" + "\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__" and sys.argv[1] == "lista":
    lista(sys.argv[2], sys.argv[3], sys.argv[4], json.loads(sys.argv[5]), sys.argv[6] if len(sys.argv) > 6 else "")
