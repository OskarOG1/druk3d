"""Sprawdzenie ruchu v0.4 (V4 90): cykl 720 st. walu, wszystkie pary czesci.

Uzycie: python3 sprawdz.py [sciezka forma.mjs] [krok_st]
Szybki filtr: pary, ktore przy 6 katach (co 120 st.) sa dalej niz 40 mm, sa pomijane w pelnym cyklu.
Styki zamierzone (wcisk / oparcie / przylegle) sa w STYKI; tam liczone jest przekrycie (intersect).
"""
import itertools
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generuj as g

args = [a for a in sys.argv[1:] if not a.startswith("--")]
F = args[0] if args else str(Path(__file__).resolve().parents[3] / ".narzedzia/forma/package/bin/forma.mjs")
KROK = int(args[1]) if len(args) > 1 else 30
CZESCI = [c for c in re.findall(r"^(\w+) = ", g.assembly(0), re.M) if not c.startswith("_")]


def modul(n):
    m = re.search(r"_m(\d+)$", n)
    return int(m.group(1)) if m else None


STYKI = {("kolo_rozrzadu", "walek_rozrzadu"), ("kolo_zamachowe", "kolo_rozrzadu"),
         ("kolo_zamachowe", "wal_lewa_zamach_m0"), ("korbka", f"wal_prawa_korbka_m{g.N - 1}")}
for i in range(g.N):
    m = f"_m{i}"
    STYKI |= {("podstawa", "blok_V" + m), ("podstawa", "kolki" + m), ("blok_V" + m, "kolki" + m)}
    for pw in ("wal_prawa_korbka", "wal_prawa_lacz", "wal_lewa_zamach", "wal_lewa_lacz"):
        STYKI.add((pw + m, "sworzen_korbowy" + m))
    for w in ("wal_prawa_lacz", "wal_prawa_korbka"):
        STYKI.add(("lacznik" + m, w + m))
    STYKI.add(("lacznik" + m, f"wal_lewa_lacz_m{i + 1}"))
    for s in ("L", "P"):
        STYKI |= {("tlok_" + s + m, "sworzen_tlokowy_" + s + m), ("blok_V" + m, "kolki_glowicy_" + s + m),
                  ("glowica_" + s + m, "kolki_glowicy_" + s + m), ("blok_V" + m, "glowica_" + s + m)}
        for k in ("1", "2"):
            t = s + k + m
            STYKI |= {("zawor_" + t, "trzonek_" + t), ("kolnierz_" + t, "trzonek_" + t),
                      ("dzwignia_" + t, "kolnierz_" + t), ("dzwignia_" + t, "pretow_" + t),
                      ("dzwignia_" + t, "trzonek_" + t), ("krzywka_" + s + k + m, "pretow_" + t),
                      ("krzywka_" + s + k + m, "walek_rozrzadu"), ("glowica_" + s + m, "sprezyna_" + t),
                      ("glowica_" + s + m, "zawor_" + t), ("kolnierz_" + t, "sprezyna_" + t)}
STYKI = {tuple(sorted(p)) for p in STYKI}
PARY = [tuple(sorted(p)) for p in itertools.combinations(CZESCI, 2)
        if modul(p[0]) is None or modul(p[1]) is None or abs(modul(p[0]) - modul(p[1])) <= 1]
PRZEKRYCIE_MAX = 1.0


def forma(sc):
    return subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout


def kat(arg):
    th, pary = arg
    wynik = {}
    sc0 = g.assembly(th)
    for i in range(0, len(pary), 200):
        part = pary[i:i + 200]
        out = forma(sc0 + "\n" + "\n".join(f"clearance({a}, {b})" for a, b in part))
        for a, b in part:
            m = re.search(rf"clearance\({a}, {b}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", out)
            if not m:
                raise SystemExit(f"brak wyniku {th} st {a}/{b}\n{out[-400:]}")
            wynik[(a, b)] = 0.0 if m.group(2) else float(m.group(1))
    return th, wynik


def przekrycie(arg):
    (a, b), th = arg
    m = re.search(r"- xx: .*?vol=([\d.]+)", forma(g.assembly(th) + f"\nxx = {a} | intersect({b})"))
    return (a, b), th, float(m.group(1)) if m else 0.0


def pasy(lst, n):
    return [lst[i::n] for i in range(n)]


with ThreadPoolExecutor(4) as ex:
    # filtr: odleglosc przy 6 katach
    blizkie = set()
    for th, w in ex.map(kat, [(t, PARY) for t in range(0, 720, 120)]):
        blizkie |= {p for p, d in w.items() if d < 40}
    pary = sorted(blizkie)
    print(f"Czesci: {len(CZESCI)}, pary: {len(PARY)}, po filtrze (<40 mm): {len(pary)}", flush=True)
    katy = list(ex.map(kat, [(t, pary) for t in range(0, 720, KROK)]))
    ov = list(ex.map(przekrycie, [(p, th) for p in sorted(STYKI & blizkie) for th in range(0, 720, 60)]))

zle = 0
najg, ovmax = {}, {}
for th, w in katy:
    for p, d in w.items():
        if d <= 0 and p not in STYKI:
            print(f"KOLIZJA {th} st {p[0]} / {p[1]}")
            zle += 1
        if p not in STYKI and d < najg.get(p, (1e9,))[0]:
            najg[p] = (d, th)
for p, th, v in ov:
    if v > ovmax.get(p, (-1,))[0]:
        ovmax[p] = (v, th)
print(f"Cykl 0-720 st co {KROK} st.")
print("Styki zamierzone (wcisk / oparcie), maks. przekrycie co 60 st:")
for p, (v, th) in sorted(ovmax.items()):
    flaga = "  KOLIZJA" if v > PRZEKRYCIE_MAX else ""
    zle += bool(flaga)
    if v > 0 or flaga:
        print(f"  {p[0]:20s} / {p[1]:20s} {v:7.3f} mm3 (przy {th} st){flaga}")
print("Najmniejsze luzy poza stykami (15 najmniejszych par):")
for p, (d, th) in sorted(najg.items(), key=lambda kv: kv[1][0])[:15]:
    print(f"  {p[0]:20s} / {p[1]:20s} {d:6.3f} mm  (przy {th} st)")
print("WYNIK:", "KOLIZJE" if zle else "brak kolizji")
sys.exit(1 if zle else 0)
