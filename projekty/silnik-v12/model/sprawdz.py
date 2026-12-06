"""Sprawdzenie v1.2: nowe czesci (sprzeglo, dzwon, podest) vs sasiednie czesci, stany ENG=1/0, cykl 720 st co KROK."""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generuj as g
F = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[3] / ".narzedzia/forma/package/bin/forma.mjs")
KROK = int(sys.argv[2]) if len(sys.argv) > 2 else 90
NOWE = ["tarcza_silnika", "kolki_tarczy", "suwak_sprzegla", "tuleja_wejsciowa", "dzwon", "plyta_dzwonu", "podest_silnika", "widelki_sprzegla", "sworzen_widelek", "slupek_widelek_1", "slupek_widelek_2", "kolki_slupkow"]
SASIEDZI = ["kolo_zamachowe", "kolo_rozrzadu", "walek_rozrzadu", "wal_lewa_zamach_m0", "blok_V_m0", "lacznik_m0", "miska", "podstawa",
            "korbka", "pokrywa_rozrzadu", "pokrywa_zaworow_L", "pokrywa_zaworow_P"] + \
           [f"{n}_{s}{k}_m0" for n in ("krzywka", "dzwignia", "zawor") for s in "LP" for k in "12"] + \
           [f"glowica_{s}_m0" for s in "LP"] + ["wal_lewa_lacz_d30_m1"]
PARY = sorted({tuple(sorted((a, b))) for a in NOWE for b in SASIEDZI + NOWE if a != b})
STYKI = {tuple(sorted(p)) for p in [("tarcza_silnika", "kolo_zamachowe"), ("tarcza_silnika", "kolki_tarczy"), ("kolki_tarczy", "kolo_zamachowe"),
          ("dzwon", "plyta_dzwonu"), ("podest_silnika", "miska"), ("podest_silnika", "podstawa"), ("sworzen_widelek", "dzwon"), ("sworzen_widelek", "widelki_sprzegla"),
          ("suwak_sprzegla", "tuleja_wejsciowa"), ("widelki_sprzegla", "suwak_sprzegla")] + [(a, b) for a in ("slupek_widelek_1", "slupek_widelek_2") for b in ("dzwon", "kolki_slupkow", "sworzen_widelek")] + [("kolki_slupkow", "dzwon")]}

def run(sc):
    return subprocess.run(["node", F, "eval", "--strict"], input=sc, text=True, capture_output=True).stdout

def kat(arg):
    th, eng = arg
    sc0, w = g.assembly(th, eng), {}
    for i in range(0, len(PARY), 150):
        part = PARY[i:i + 150]
        out = run(sc0 + "\n" + "\n".join(f"clearance({a}, {b})" for a, b in part))
        for a, b in part:
            m = re.search(rf"clearance\({a}, {b}\): (?:CLEAR min_dist=([-\d.]+)|(INTERSECTING))", out)
            if not m:
                raise SystemExit(f"brak wyniku {th} {a}/{b}\n{out[-300:]}")
            w[(a, b)] = 0.0 if m.group(2) else float(m.group(1))
    return (th, eng), w

with ThreadPoolExecutor(4) as ex:
    wyn = list(ex.map(kat, [(t, e) for e in (1, 0) for t in range(0, 720, KROK)]))
zle, naj = 0, {}
for (th, eng), w in wyn:
    for p, d in w.items():
        if d <= 0 and p not in STYKI:
            print(f"KOLIZJA eng={eng} {th} st {p[0]} / {p[1]}"); zle += 1
        if p not in STYKI and d < naj.get(p, (1e9,))[0]:
            naj[p] = (d, th, eng)
print(f"Czesci nowe: {len(NOWE)}, pary: {len(PARY)}, kroki co {KROK} st., stany sprzegla: zalaczone i wylaczone (suwak -12 mm)")
print("Najmniejsze luzy poza stykami:")
for p, (d, th, e) in sorted(naj.items(), key=lambda kv: kv[1][0])[:15]:
    print(f"  {p[0]:20s} / {p[1]:20s} {d:6.3f} mm (przy {th} st, eng={e})")
print("WYNIK:", "KOLIZJE" if zle else "brak kolizji")
