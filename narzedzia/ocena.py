"""Ocena techniczna oraz koszt i czas dla czesci STL projektu.

  python narzedzia/ocena.py <projekt> [--stol 320x330x330] [--cena 55] [--wypelnienie 15]

Czyta projekty/<projekt>/wyjscie/stl/*.stl (oraz opcjonalnie wyjscie/manifest.json)
i zapisuje projekty/<projekt>/4_ocena.md.
Pliki zaczynajace sie od "test_" (probki pasowan) oraz czesci "kupna": true sa liczone osobno.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import struct
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
FORMA = ROOT / ".narzedzia" / "forma" / "package" / "bin" / "forma.mjs"
MATERIALY_JSON = Path(__file__).resolve().parent / "materialy.json"
NAWIS_COS = math.cos(math.radians(45))   # sciana opadajaca bardziej niz 45 st od pionu


def czytaj_stl(p: Path) -> list[tuple[float, ...]]:
    b = Path(p).read_bytes()
    n = struct.unpack("<I", b[80:84])[0] if len(b) >= 84 else 0
    if len(b) == 84 + 50 * n:
        return [struct.unpack("<9f", b[84 + 50 * i + 12:84 + 50 * i + 48]) for i in range(n)]
    v = [tuple(map(float, m)) for m in re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", b)]
    return [v[i] + v[i + 1] + v[i + 2] for i in range(0, len(v), 3)]


def analiza(p: Path) -> dict[str, Any]:
    tri = czytaj_stl(p)
    kl = lambda x, y, z: (round(x, 5), round(y, 5), round(z, 5))
    krawedzie: Counter[tuple[tuple[float, float, float], tuple[float, float, float]]] = Counter()
    vol = 0.0
    xs: list[float] = []
    ys: list[float] = []
    zs: list[float] = []
    for t in tri:
        a, b, c = kl(*t[0:3]), kl(*t[3:6]), kl(*t[6:9])
        for e in ((a, b), (b, c), (c, a)):
            krawedzie[tuple(sorted(e))] += 1
        vol += (t[0] * (t[4] * t[8] - t[5] * t[7]) - t[1] * (t[3] * t[8] - t[5] * t[6])
                + t[2] * (t[3] * t[7] - t[4] * t[6])) / 6
        xs += t[0::3]
        ys += t[1::3]
        zs += t[2::3]
    zmin = min(zs)
    pasma = {"0-1": 0.0, "1-30": 0.0, "30-44.9": 0.0}
    for t in tri:
        u = [t[3 + i] - t[i] for i in range(3)]
        w = [t[6 + i] - t[i] for i in range(3)]
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        dl = math.sqrt(sum(c * c for c in n))
        if dl == 0:
            continue
        nz = n[2] / dl
        zc = (t[2] + t[5] + t[8]) / 3.0
        if zc > zmin + 0.05 and nz < 0.0:
            ang = math.degrees(math.acos(max(-1.0, min(1.0, -nz))))
            area = dl / 2.0
            if 0.0 <= ang < 1.0:
                pasma["0-1"] += area
            elif 1.0 <= ang < 30.0:
                pasma["1-30"] += area
            elif 30.0 <= ang < 44.9:
                pasma["30-44.9"] += area

    nawis = pasma["0-1"] + pasma["1-30"] + pasma["30-44.9"]
    zle = sum(1 for c in krawedzie.values() if c != 2)
    return dict(
        trojkaty=len(tri),
        szczelny=zle == 0,
        zle_krawedzie=zle,
        vol=vol / 1000.0,
        wym=(max(xs) - min(xs), max(ys) - min(ys), max(zs) - zmin),
        zmin=zmin,
        nawis=nawis,
        nawisy_pasma=pasma,
    )


def czas_min(txt: str) -> float | None:
    m = re.search(r"estimated printing time \(normal mode\) = ([^\n]+)", txt)
    if not m:
        return None
    jedn = dict(d=1440, h=60, m=1, s=1 / 60)
    return sum(float(v) * jedn[u] for v, u in re.findall(r"(\d+)([dhms])", m.group(1)))


def znajdz_prusaslicer() -> str | None:
    for nazwa in ("prusa-slicer", "prusa-slicer-console"):
        found = shutil.which(nazwa)
        if found:
            return found
    for kand in (
        Path(r"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe"),
        Path(r"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer.exe"),
    ):
        if kand.exists():
            return str(kand)
    return None


def tnij(p: Path, stol: tuple[float, ...], wyp: int, cena: float, tmp: Path, gestosc: float = 1.24) -> dict[str, Any] | None:
    ps = znajdz_prusaslicer()
    if not ps:
        return None
    g = tmp / (p.stem + ".gcode")
    x, y, z = stol
    cmd = [
        ps,
        "--export-gcode",
        "--fill-density", f"{wyp}%",
        "--filament-density", str(gestosc),
        "--filament-cost", str(cena),
        "--layer-height", "0.2",
        "--perimeters", "3",
        "--bed-shape", f"0x0,{x}x0,{x}x{y},0x{y}",
        "--max-print-height", str(z),
        "--center", f"{x / 2},{y / 2}",
        "-o", str(g),
        str(p),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0 or not g.exists():
        return dict(blad=(r.stderr or r.stdout)[-300:])
    txt = g.read_text(errors="ignore")
    m_gram = re.search(r"total filament used \[g\] = ([\d.]+)", txt)
    if not m_gram:
        return dict(blad="Brak informacji o gramaturze w wyjsciu G-code.")
    gram = float(m_gram.group(1))
    return dict(min=czas_min(txt), g=gram, zl=gram * cena / 1000.0)


def fmt_czas(m: float | None) -> str:
    return "?" if m is None else f"{int(m // 60)} h {int(round(m % 60))} min"


def _zaladuj_baze_materialow() -> dict[str, dict[str, Any]]:
    if MATERIALY_JSON.exists():
        return json.loads(MATERIALY_JSON.read_text(encoding="utf-8"))
    return {}


def _wczytaj_manifest(proj: Path) -> dict[str, Any] | None:
    mp = proj / "wyjscie" / "manifest.json"
    if mp.exists():
        try:
            return json.loads(mp.read_text(encoding="utf-8"))
        except Exception:
            return None
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("projekt")
    ap.add_argument("--stol", default="320x330x330", help="X x Y x Z w mm")
    ap.add_argument("--cena", type=float, default=None, help="zl za kg filamentu")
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

    baza_mat = _zaladuj_baze_materialow()
    manifest = _wczytaj_manifest(proj)
    manifest_czesci: dict[str, dict[str, Any]] = {}
    if manifest:
        for cz in manifest.get("czesci", []):
            manifest_czesci[cz.get("nazwa", "")] = cz
            if cz.get("stl"):
                manifest_czesci[Path(cz["stl"]).stem] = cz

    domyslna_cena = a.cena if a.cena is not None else 55.0
    ps_dostepny = znajdz_prusaslicer() is not None

    wiersze: list[str] = []
    uwagi: list[str] = []
    kupne_pominiete: list[str] = []
    uzyte_materialy: set[str] = set()
    suma = dict(g=0.0, zl=0.0, min=0.0, vol=0.0)

    if not ps_dostepny:
        uwagi.append("PrusaSlicer niedostepny — pominieto wyliczenie czasu, gramatury i kosztu.")

    for p in stl:
        meta = manifest_czesci.get(p.stem, {})
        kupna = bool(meta.get("kupna", False))
        mat_nazwa = str(meta.get("material") or "PLA")
        mat_info = baza_mat.get(mat_nazwa, {})
        gestosc = float(mat_info.get("gestosc_g_cm3", 1.24))
        cena_mat = a.cena if a.cena is not None else float(mat_info.get("cena_zl_kg", domyslna_cena))

        an = analiza(p)
        pasma = an["nawisy_pasma"]
        pasma_txt = f"{pasma['0-1']:.0f}/{pasma['1-30']:.0f}/{pasma['30-44.9']:.0f}"

        if kupna:
            kupne_pominiete.append(f"{p.stem} ({mat_nazwa})")
            wiersze.append(
                f"| {p.stem} | {'tak' if an['szczelny'] else 'NIE'} | kupna | "
                f"{an['wym'][0]:.1f}×{an['wym'][1]:.1f}×{an['wym'][2]:.1f} | {an['vol']:.1f} | – | "
                f"– | – | – | {mat_nazwa} | – |"
            )
            continue

        uzyte_materialy.add(mat_nazwa)
        sl = tnij(p, stol, a.wypelnienie, cena_mat, tmp, gestosc=gestosc)
        miesci = all(an["wym"][i] <= stol[i] for i in range(3))
        if not an["szczelny"]:
            uwagi.append(f"{p.stem}: bryla nieszczelna ({an['zle_krawedzie']} zlych krawedzi).")
        if not miesci:
            uwagi.append(f"{p.stem}: nie miesci sie na stole {a.stol}.")
        if abs(an["zmin"]) > 0.01:
            uwagi.append(f"{p.stem}: czesc nie lezy na stole (min Z = {an['zmin']:.2f}).")
        if an["nawis"] > 5:
            uwagi.append(
                f"{p.stem}: {an['nawis']:.0f} mm2 nawisow < 45 st (pasma 0-1/1-30/30-44.9: {pasma_txt}). Sprawdz w slicerze, czy to tylko male otwory/mostki."
            )
        if sl and "blad" in sl:
            uwagi.append(f"{p.stem}: blad slicera: {sl['blad']}")
        test = p.stem.startswith("test_") or bool(meta.get("probka", False))
        if sl and "g" in sl and not test:
            suma["g"] += sl["g"]
            suma["zl"] += sl["zl"]
            suma["min"] += sl["min"] or 0.0
        if not test:
            suma["vol"] += an["vol"]
        wiersze.append(
            f"| {p.stem} | {'tak' if an['szczelny'] else 'NIE'} | {'tak' if miesci else 'NIE'} | "
            f"{an['wym'][0]:.1f}×{an['wym'][1]:.1f}×{an['wym'][2]:.1f} | {an['vol']:.1f} | {an['nawis']:.0f} | "
            + (f"{fmt_czas(sl['min'])} | {sl['g']:.1f} | {sl['zl']:.2f} |" if sl and "g" in sl else "– | – | – |")
            + f" {mat_nazwa} | {pasma_txt} |"
        )

    # Uwzglednij kupne czesci z manifest.json bez STL w wyjscie/stl
    if manifest:
        stems = {p.stem for p in stl}
        for cz in manifest.get("czesci", []):
            if cz.get("kupna") and cz.get("nazwa") not in stems:
                kupne_pominiete.append(f"{cz['nazwa']} ({cz.get('material', 'kupna')})")

    if kupne_pominiete:
        uwagi.append("Czesci kupne pominiete w druku i sumach filamentu: " + ", ".join(kupne_pominiete) + ".")

    kolizje = ""
    spr = proj / "model" / "sprawdz.py"
    gotowy = proj / "wyjscie" / "sprawdz_ruchu.txt"
    if a.ruch_z_pliku and gotowy.exists():
        kolizje = gotowy.read_text(encoding="utf-8").strip()
        if "KOLIZJA" in kolizje:
            uwagi.append("Sprawdzenie ruchu (z pliku) zglosilo kolizje (ponizej).")
    elif spr.exists() and FORMA.exists():
        r = subprocess.run([sys.executable, str(spr), str(FORMA)], capture_output=True, text=True, cwd=spr.parent)
        kolizje = (r.stdout + r.stderr).strip()
        if "KOLIZJA" in kolizje or r.returncode != 0:
            uwagi.append("Sprawdzenie ruchu zglosilo kolizje lub blad (ponizej).")

    if manifest and len(uzyte_materialy) > 1:
        mat_opis = f"materialy per czesc z manifest.json ({', '.join(sorted(uzyte_materialy))})"
    elif len(uzyte_materialy) == 1:
        jedyny = next(iter(uzyte_materialy))
        m_i = baza_mat.get(jedyny, {})
        g_i = float(m_i.get("gestosc_g_cm3", 1.24))
        c_i = a.cena if a.cena is not None else float(m_i.get("cena_zl_kg", domyslna_cena))
        mat_opis = f"{jedyny} {g_i:.2f} g/cm³, filament {c_i:.0f} zł/kg"
    else:
        mat_opis = f"PLA 1,24 g/cm³, filament {domyslna_cena:.0f} zł/kg"

    out = [
        f"# Ocena: {a.projekt}",
        "",
        f"Stol {a.stol} mm, {mat_opis}, wypelnienie {a.wypelnienie}%, 3 obrysy, warstwa 0,2 mm.",
        "Czas i gramy pochodza z PrusaSlicera z ogolnym profilem drukarki. Na drukarkach Hexasphere "
        "czas bedzie inny, a gramy podobne.",
        "",
        "| Czesc | Szczelna | Miesci sie | Wymiary mm | Objetosc cm³ | Nawisy <45° mm² | Czas | Gramy | Koszt zł | Material | Pasma 0-1/1-30/30-44.9° |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
        *wiersze,
        "",
        f"**Razem czesci (bez probek i kupnych):** {suma['vol']:.1f} cm³ bryly, {suma['g']:.0f} g, "
        f"{fmt_czas(suma['min'])} druku (jedna po drugiej), filament {suma['zl']:.2f} zł.",
        "",
        "Koszt to sam filament. Nie obejmuje stali, opakowania, pradu ani nieudanych wydrukow.",
        "",
        "## Uwagi",
        "",
    ]
    out += [f"- {u}" for u in uwagi] or ["- Brak."]
    if kolizje:
        out += ["", "## Ruch i kolizje (model/sprawdz.py)", "", "```", kolizje, "```"]
    (proj / "4_ocena.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
