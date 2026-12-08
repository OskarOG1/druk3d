"""Narzedzie kalibracji luzow i zbiorczego budowania zespolu V8 + skrzynia + wydech.

Podkomendy CLI:
  python narzedzia/kalibruj.py pokaz [--interfejsy PATH]
  python narzedzia/kalibruj.py ustaw [--interfejsy PATH] [--clr-p F] [--clr-pin F]
      [--press F] [--clr-j F] [--clr-hex F] [--clr-hex-skrzynia F] [--backlash F]
      [--drukarka STR] [--data YYYY-MM-DD] [--status STR] [--dry-run]
  python narzedzia/kalibruj.py buduj [--out-manifest PATH] [--out-raport PATH]
      [--out-png PATH] [--z-slicerem]
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from narzedzia import kontrakt, ocena  # noqa: E402

DOMYSLNE_INTERFEJSY = ROOT / "interfejsy.json"
DOMYSLNY_BOM = ROOT / "LISTA_CZESCI.md"
DOMYSLNY_MANIFEST = ROOT / "wyjscie" / "manifest.json"
DOMYSLNY_RAPORT = ROOT / "wyjscie" / "raporty" / "etap4_ocena_zespol.md"
DOMYSLNY_PNG = ROOT / "wyjscie" / "podglad" / "etap4_podsumowanie_materialow.png"
MATERIALY_JSON = ROOT / "narzedzia" / "materialy.json"

KOLEJNOSC_PARAMETROW = ("CLR_P", "CLR_PIN", "PRESS", "CLR_J", "CLR_HEX", "BACKLASH")
KOLEJNOSC_POLIMEROW = ("PLA", "PETG", "PA12", "TPU-95A")
DOZWOLONE_STATUSY = {"do_kalibracji", "skalibrowany"}

# Wspolczynnik efektywnego wypelnienia FDM (3 obrysy + 15% wypelnienia) wyznaczony z 87 brył 4_ocena.md
WSPOLCZYNNIK_FDM_OBJETOSC = 0.55

PODZESPOLY_MAPA: dict[str, str] = {
    "silnik_korpus": "Silnik core",
    "silnik_obudowy": "Silnik core",
    "silnik_sprzeglo_dzwon": "Silnik core",
    "silnik_osprzet": "Silnik core",
    "silnik_chlodzenie_pompa": "Silnik core",
    "silnik_korbka": "Silnik core",
    "silnik_zaplon": "Osprzęt",
    "silnik_paliwo_olej": "Osprzęt",
    "silnik_rozrusznik": "Osprzęt",
    "silnik_wal_napedowy": "Osprzęt",
    "silnik_lapy": "Osprzęt",
    "skrzynia_biegow": "Skrzynia biegów",
    "uklad_wydechowy": "Układ wydechowy",
}


def _domyslna_sciezka_interfejsow(sciezka: str | Path | None = None) -> Path:
    if sciezka is not None:
        return Path(sciezka)
    env_val = os.environ.get("DRUK3D_INTERFEJSY", "").strip()
    return Path(env_val) if env_val else DOMYSLNE_INTERFEJSY


def _wczytaj_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Brak pliku: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _fmt_num(val: Any) -> str:
    if val is None:
        return "-"
    try:
        return f"{float(val):.3f}".rstrip("0").rstrip(".")
    except (TypeError, ValueError):
        return str(val)


def _fmt_zakres(zakres: Any) -> str:
    if not isinstance(zakres, list):
        return "-"
    return "[" + ", ".join(_fmt_num(x) for x in zakres) + "]"


def pokaz_luzy(interfejsy_path: str | Path | None = None) -> str:
    """Buduje czytelna tabele 6 parametrow luzow, ich statusu i metadanych."""
    p = _domyslna_sciezka_interfejsow(interfejsy_path)
    dane = _wczytaj_json(p)
    glob = dane.get("globalne", {})
    pl = glob.get("parametry_luzow", {})
    kal_meta = glob.get("kalibracja", {})

    wiersze: list[tuple[str, str, str, str, str, str, str]] = []
    skalibrowane = 0
    for nazwa in KOLEJNOSC_PARAMETROW:
        wpis = pl.get(nazwa, {})
        st = str(wpis.get("status", "brak"))
        if st == "skalibrowany":
            skalibrowane += 1
        drukarka = str(wpis.get("drukarka") or kal_meta.get("drukarka") or "-")
        data_kal = str(wpis.get("data_kalibracji") or kal_meta.get("data_kalibracji") or "-")
        probka = str(wpis.get("probka", "-"))
        wiersze.append((
            nazwa,
            _fmt_num(wpis.get("wartosc_robocza_mm")),
            _fmt_zakres(wpis.get("zakres_probek_mm")),
            st,
            drukarka,
            data_kal,
            probka,
        ))
        if nazwa == "CLR_HEX" and "wariant_skrzynia_af13_mm" in wpis:
            wiersze.append((
                "CLR_HEX (AF13)",
                _fmt_num(wpis.get("wariant_skrzynia_af13_mm")),
                _fmt_zakres(wpis.get("zakres_skrzynia_mm")),
                st,
                drukarka,
                data_kal,
                "test_tuleja_szesciokat, test_piasta_szesciokat",
            ))

    naglowki = ("Parametr", "Wartosc [mm]", "Zakres probek [mm]", "Status", "Drukarka", "Data", "Probka")
    szer = [
        max(len(naglowki[i]), max((len(r[i]) for r in wiersze), default=0))
        for i in range(len(naglowki))
    ]

    def _linia(cols: tuple[str, ...]) -> str:
        return " | ".join(cols[i].ljust(szer[i]) for i in range(len(cols)))

    sep = "-+-".join("-" * s for s in szer)
    linie = [
        f"Plik kontraktu: {p}",
        f"Projekt: {dane.get('projekt', '?')} | Status kalibracji: {skalibrowane}/{len(KOLEJNOSC_PARAMETROW)} skalibrowanych",
        "",
        _linia(naglowki),
        sep,
        *(_linia(r) for r in wiersze),
    ]

    przek = glob.get("przekladnie", {})
    if przek:
        r_v8 = przek.get("rozrzad_v8", {})
        sk_g = przek.get("skrzynia_glowna", {})
        sk_w = przek.get("skrzynia_wsteczny", {})
        linie += [
            "",
            "Przekladnie zsynchronizowane z BACKLASH:",
            f"  rozrzad_v8:       CD={_fmt_num(r_v8.get('rozstaw_osi_mm'))} mm, Z_CAM={_fmt_num(r_v8.get('z_cam_mm'))} mm",
            f"  skrzynia_glowna:  CD={_fmt_num(sk_g.get('rozstaw_osi_mm'))} mm, ZC_stol={_fmt_num(sk_g.get('zc_nad_stolem_mm'))} mm, ZC_swiat={_fmt_num(sk_g.get('zc_swiat_mm'))} mm",
            f"  skrzynia_wsteczny: D1={_fmt_num(sk_w.get('d1_mm'))} mm, D2={_fmt_num(sk_w.get('d2_mm'))} mm",
        ]

    return "\n".join(linie)


def ustaw_luzy(
    interfejsy_path: str | Path | None = None,
    *,
    clr_p: float | None = None,
    clr_pin: float | None = None,
    press: float | None = None,
    clr_j: float | None = None,
    clr_hex: float | None = None,
    clr_hex_skrzynia: float | None = None,
    backlash: float | None = None,
    drukarka: str | None = None,
    data: str | None = None,
    status: str | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Aktualizuje parametry luzow oraz wszystkie pola pochodne w interfejsy.json.

    Przed zapisem uruchamia `kontrakt.waliduj_interfejsy()`; w razie bledu nie zapisuje.
    """
    if status is not None and status not in DOZWOLONE_STATUSY:
        raise ValueError(f"Niepoprawny status '{status}'. Dozwolone: {sorted(DOZWOLONE_STATUSY)}.")

    if data is not None:
        try:
            dt.date.fromisoformat(data)
        except ValueError as e:
            raise ValueError(f"Niepoprawny format daty '{data}' (wymagany YYYY-MM-DD).") from e

    p = _domyslna_sciezka_interfejsow(interfejsy_path)
    stare = _wczytaj_json(p)
    nowe = copy.deepcopy(stare)

    glob = nowe.setdefault("globalne", {})
    pl = glob.setdefault("parametry_luzow", {})

    zmiany: list[str] = []

    def _ustaw_pole(obj: dict[str, Any], klucz: str, wart: Any, opis: str) -> None:
        poprz = obj.get(klucz)
        if poprz != wart:
            zmiany.append(f"{opis}: {poprz!r} -> {wart!r}")
            obj[klucz] = wart

    zadane: list[tuple[str, str, float | None]] = [
        ("CLR_P", "wartosc_robocza_mm", clr_p),
        ("CLR_PIN", "wartosc_robocza_mm", clr_pin),
        ("PRESS", "wartosc_robocza_mm", press),
        ("CLR_J", "wartosc_robocza_mm", clr_j),
        ("CLR_HEX", "wartosc_robocza_mm", clr_hex),
        ("CLR_HEX", "wariant_skrzynia_af13_mm", clr_hex_skrzynia),
        ("BACKLASH", "wartosc_robocza_mm", backlash),
    ]

    zmienione_parametry: set[str] = set()
    for p_nazwa, pole, wart in zadane:
        if wart is None:
            continue
        if p_nazwa not in pl or not isinstance(pl[p_nazwa], dict):
            raise KeyError(f"Brak parametru '{p_nazwa}' w globalne.parametry_luzow.")
        val_r = round(float(wart), 4)
        _ustaw_pole(pl[p_nazwa], pole, val_r, f"parametry_luzow.{p_nazwa}.{pole}")
        zmienione_parametry.add(p_nazwa)

    # Ktore parametry dostaja aktualizacje metadanych (status / drukarka / data_kalibracji)
    if zmienione_parametry:
        dotkniete = [k for k in KOLEJNOSC_PARAMETROW if k in zmienione_parametry]
        docelowy_status = status if status is not None else "skalibrowany"
    elif status is not None or drukarka is not None or data is not None:
        dotkniete = [k for k in KOLEJNOSC_PARAMETROW if k in pl]
        docelowy_status = status
    else:
        dotkniete = []
        docelowy_status = None

    data_efektywna = data
    if data_efektywna is None and (docelowy_status == "skalibrowany" or drukarka is not None):
        data_efektywna = dt.date.today().isoformat()

    for p_nazwa in dotkniete:
        wpis = pl[p_nazwa]
        if docelowy_status is not None:
            _ustaw_pole(wpis, "status", docelowy_status, f"parametry_luzow.{p_nazwa}.status")
        if drukarka is not None:
            _ustaw_pole(wpis, "drukarka", drukarka, f"parametry_luzow.{p_nazwa}.drukarka")
        if data_efektywna is not None:
            _ustaw_pole(wpis, "data_kalibracji", data_efektywna, f"parametry_luzow.{p_nazwa}.data_kalibracji")

    if drukarka is not None or data_efektywna is not None or docelowy_status is not None:
        kal_meta = glob.setdefault("kalibracja", {})
        if drukarka is not None:
            _ustaw_pole(kal_meta, "drukarka", drukarka, "globalne.kalibracja.drukarka")
        if data_efektywna is not None:
            _ustaw_pole(kal_meta, "data_kalibracji", data_efektywna, "globalne.kalibracja.data_kalibracji")
        wszystkie_skal = all(
            pl.get(k, {}).get("status") == "skalibrowany"
            for k in KOLEJNOSC_PARAMETROW
            if k in pl
        )
        ogolny = "skalibrowany" if wszystkie_skal else "czesciowo_skalibrowany"
        if all(pl.get(k, {}).get("status") == "do_kalibracji" for k in KOLEJNOSC_PARAMETROW if k in pl):
            ogolny = "do_kalibracji"
        _ustaw_pole(kal_meta, "status", ogolny, "globalne.kalibracja.status")

    # 1. Synchronizacja globalne.tolerancje_bazowe_mm
    tol = glob.get("tolerancje_bazowe_mm")
    if isinstance(tol, dict):
        if "PRESS" in pl:
            _ustaw_pole(tol, "wcisk_kolka", round(float(pl["PRESS"]["wartosc_robocza_mm"]), 4), "tolerancje_bazowe_mm.wcisk_kolka")
        if "CLR_J" in pl:
            _ustaw_pole(tol, "luz_obrotowy", round(float(pl["CLR_J"]["wartosc_robocza_mm"]), 4), "tolerancje_bazowe_mm.luz_obrotowy")
        if "CLR_HEX" in pl:
            _ustaw_pole(tol, "luz_szesciokat", round(float(pl["CLR_HEX"]["wartosc_robocza_mm"]), 4), "tolerancje_bazowe_mm.luz_szesciokat")

    # 2. Synchronizacja globalne.przekladnie z BACKLASH
    przek = glob.get("przekladnie")
    if isinstance(przek, dict) and "BACKLASH" in pl:
        bl = round(float(pl["BACKLASH"]["wartosc_robocza_mm"]), 4)
        if isinstance(przek.get("rozrzad_v8"), dict):
            cd_v8 = round(49.5 + bl, 4)
            z_cam = round(46.0 + 49.5 + bl, 4)
            _ustaw_pole(przek["rozrzad_v8"], "rozstaw_osi_mm", cd_v8, "przekladnie.rozrzad_v8.rozstaw_osi_mm")
            _ustaw_pole(przek["rozrzad_v8"], "z_cam_mm", z_cam, "przekladnie.rozrzad_v8.z_cam_mm")
        if isinstance(przek.get("skrzynia_glowna"), dict):
            cd_sk = round(36.0 + bl, 4)
            zc_stol = round(70.0 - cd_sk, 4)
            zc_swiat = round(46.0 - cd_sk, 4)
            _ustaw_pole(przek["skrzynia_glowna"], "rozstaw_osi_mm", cd_sk, "przekladnie.skrzynia_glowna.rozstaw_osi_mm")
            _ustaw_pole(przek["skrzynia_glowna"], "zc_nad_stolem_mm", zc_stol, "przekladnie.skrzynia_glowna.zc_nad_stolem_mm")
            _ustaw_pole(przek["skrzynia_glowna"], "zc_swiat_mm", zc_swiat, "przekladnie.skrzynia_glowna.zc_swiat_mm")
        if isinstance(przek.get("skrzynia_wsteczny"), dict):
            d1 = round(29.25 + bl, 4)
            d2 = round(24.0 + bl, 4)
            _ustaw_pole(przek["skrzynia_wsteczny"], "d1_mm", d1, "przekladnie.skrzynia_wsteczny.d1_mm")
            _ustaw_pole(przek["skrzynia_wsteczny"], "d2_mm", d2, "przekladnie.skrzynia_wsteczny.d2_mm")

    # 3. Synchronizacja wszystkich portow posiadajacych parametr_luzu
    for port in nowe.get("porty", []):
        p_name = port.get("parametr_luzu")
        if not p_name or p_name not in pl:
            continue
        klucz_wart = port.get("parametr_wariant", "wartosc_robocza_mm")
        if klucz_wart not in pl[p_name]:
            raise KeyError(f"Port '{port.get('id')}': brak klucza '{klucz_wart}' w parametry_luzow['{p_name}'].")
        nowy_luz = round(float(pl[p_name][klucz_wart]), 4)
        nowy_status = str(pl[p_name].get("status", "do_kalibracji"))
        pid = port.get("id", "?")
        _ustaw_pole(port, "luz_nominalny", nowy_luz, f"porty[{pid}].luz_nominalny")
        _ustaw_pole(port, "status_luzu", nowy_status, f"porty[{pid}].status_luzu")

    wal = kontrakt.waliduj_interfejsy(nowe)
    zapisano = False
    if wal["ok"] and not dry_run:
        p.write_text(json.dumps(nowe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        zapisano = True

    return {
        "ok": wal["ok"],
        "dry_run": dry_run,
        "zapisano": zapisano,
        "sciezka": str(p),
        "zmiany": zmiany,
        "walidacja": wal,
        "dane": nowe,
    }


def rozwiaz_stl(czesc: str, wersja: str, root: Path = ROOT) -> Path:
    """Mapuje pozycje z LISTA_CZESCI.md na jej kanoniczny plik STL na dysku."""
    wer = wersja.strip()
    if wer.startswith("v"):
        folder = "silnik-" + wer.replace(".", "")
        kand = root / "projekty" / folder / "wyjscie" / "stl" / f"{czesc}.stl"
        if kand.is_file():
            return kand
        raise FileNotFoundError(f"Brak kanonicznego STL dla '{czesc}' ({wer}): {kand}")

    if wer.startswith("skrzynia"):
        if czesc == "laczka_podstaw":
            for kand in (
                root / "projekty" / "silnik-skrzynia" / "wyjscie" / "stl" / "laczka_podstaw.stl",
                root / "projekty" / "silnik-skrzynia" / "wydania" / "v0.2-test" / "stl" / "laczka_podstaw.stl",
            ):
                if kand.is_file():
                    return kand
            raise FileNotFoundError("Brak kanonicznego STL dla 'laczka_podstaw' w silnik-skrzynia.")
        stem = czesc[3:] if czesc.startswith("sk_") else czesc
        kand = root / "projekty" / "silnik-skrzynia" / "wyjscie" / "stl" / f"{stem}.stl"
        if kand.is_file():
            return kand
        raise FileNotFoundError(f"Brak kanonicznego STL dla '{czesc}' ({wer}): {kand}")

    if wer.startswith("wydech"):
        kand = root / "projekty" / "silnik-wydech" / "wyjscie" / "stl" / f"{czesc}.stl"
        if kand.is_file():
            return kand
        raise FileNotFoundError(f"Brak kanonicznego STL dla '{czesc}' ({wer}): {kand}")

    raise ValueError(f"Nieobslugiwany format wersji w BOM dla '{czesc}': '{wersja}'.")


def _wczytaj_cache_4_ocena(root: Path = ROOT) -> dict[tuple[str, str], tuple[float, float, float]]:
    """Czyta zapisane wyniki PrusaSlicera z projekty/*/4_ocena.md.

    Zwraca mape (folder_projektu, nazwa_stl) -> (vol_cm3, gramy_szt, gestosc_bazowa_g_cm3).
    """
    cache: dict[tuple[str, str], tuple[float, float, float]] = {}
    for p in sorted([*root.glob("projekty/*/4_ocena.md"), *root.glob("archiwum/projekty/*/4_ocena.md")]):
        proj = p.parent.name
        txt = p.read_text(encoding="utf-8", errors="ignore")
        m_gest = re.search(r"(\d+[.,]\d+)\s*g/cm", txt)
        gest_baz = float(m_gest.group(1).replace(",", ".")) if m_gest else 1.24
        for line in txt.splitlines():
            if not line.startswith("|"):
                continue
            cols = [c.strip() for c in line.strip("|").split("|")]
            if len(cols) < 8:
                continue
            nazwa = cols[0]
            try:
                vol = float(cols[4].replace(",", "."))
                gram = float(cols[7].replace(",", "."))
                if vol > 0 and gram > 0:
                    cache[(proj, nazwa)] = (vol, gram, gest_baz)
            except ValueError:
                continue
    return cache


def _rysuj_wykres_materialow(
    out_png: Path,
    podsum_mat: dict[str, dict[str, Any]],
    podsum_podz: dict[str, dict[str, Any]],
    lacznie: dict[str, Any],
) -> None:
    """Generuje czytelny wykres 2x2 podsumowania materialow i podzespolow."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    out_png.parent.mkdir(parents=True, exist_ok=True)

    mats = list(KOLEJNOSC_POLIMEROW)
    kolory_mat = {
        "PLA": "#4C78A8",
        "PETG": "#F58518",
        "PA12": "#54A24B",
        "TPU-95A": "#E45756",
    }
    bar_colors = [kolory_mat[m] for m in mats]

    masy = [podsum_mat[m]["masa_g"] for m in mats]
    koszty = [podsum_mat[m]["koszt_zl"] for m in mats]
    pozycje = [podsum_mat[m]["pozycje"] for m in mats]
    sztuki = [podsum_mat[m]["sztuki"] for m in mats]

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 8.8), dpi=150)
    fig.patch.set_facecolor("#FAFAFA")
    for ax in axes.flat:
        ax.set_facecolor("#FFFFFF")
        ax.grid(axis="y", linestyle="--", alpha=0.35, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # Panel 1: Masa filamentu [g]
    ax1 = axes[0, 0]
    b1 = ax1.bar(mats, masy, color=bar_colors, width=0.58, zorder=3)
    ax1.set_title("Szacowana masa filamentu [g]", fontsize=11.5, fontweight="bold", pad=10)
    ax1.set_ylabel("Masa [g]", fontsize=10)
    max_m = max(masy) if masy else 1.0
    ax1.set_ylim(0, max_m * 1.22)
    for bar, val in zip(b1, masy):
        pct = 100.0 * val / max(lacznie["masa_g"], 1e-6)
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            val + max_m * 0.025,
            f"{val:.0f} g\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )

    # Panel 2: Koszt filamentu [zł]
    ax2 = axes[0, 1]
    b2 = ax2.bar(mats, koszty, color=bar_colors, width=0.58, zorder=3)
    ax2.set_title("Szacowany koszt filamentu [zł]", fontsize=11.5, fontweight="bold", pad=10)
    ax2.set_ylabel("Koszt [zł]", fontsize=10)
    max_k = max(koszty) if koszty else 1.0
    ax2.set_ylim(0, max_k * 1.22)
    for bar, val in zip(b2, koszty):
        pct = 100.0 * val / max(lacznie["koszt_zl"], 1e-6)
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            val + max_k * 0.025,
            f"{val:.2f} zł\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )

    # Panel 3: Pozycje BOM vs sztuki
    ax3 = axes[1, 0]
    x = np.arange(len(mats))
    w = 0.36
    b3_poz = ax3.bar(x - w / 2, pozycje, width=w, label="Pozycje BOM", color="#6C7A89", zorder=3)
    b3_szt = ax3.bar(x + w / 2, sztuki, width=w, label="Liczba sztuk", color=bar_colors, zorder=3)
    ax3.set_title("Liczba pozycji BOM i sztuk per materiał", fontsize=11.5, fontweight="bold", pad=10)
    ax3.set_xticks(x)
    ax3.set_xticklabels(mats)
    ax3.set_ylabel("Ilość", fontsize=10)
    max_n = max(sztuki + pozycje) if sztuki else 1
    ax3.set_ylim(0, max_n * 1.20)
    ax3.legend(frameon=False, loc="upper right", fontsize=9)
    for bar, val in zip(b3_poz, pozycje):
        ax3.text(bar.get_x() + bar.get_width() / 2, val + max_n * 0.02, f"{val}", ha="center", va="bottom", fontsize=9)
    for bar, val in zip(b3_szt, sztuki):
        ax3.text(bar.get_x() + bar.get_width() / 2, val + max_n * 0.02, f"{val}", ha="center", va="bottom", fontsize=9, fontweight="bold")

    # Panel 4: Masa i koszt per podzespół (poziomy wykres słupkowy)
    ax4 = axes[1, 1]
    ax4.grid(axis="y", visible=False)
    ax4.grid(axis="x", linestyle="--", alpha=0.35, zorder=0)
    podz_nazwy = list(podsum_podz.keys())
    podz_masy = [podsum_podz[k]["masa_g"] for k in podz_nazwy]
    podz_koszty = [podsum_podz[k]["koszt_zl"] for k in podz_nazwy]
    podz_kolory = ["#3B6E8C", "#D97B29", "#4E9A51", "#B84A4A"][: len(podz_nazwy)]
    y_pos = np.arange(len(podz_nazwy))
    b4 = ax4.barh(y_pos, podz_masy, color=podz_kolory, height=0.55, zorder=3)
    ax4.set_yticks(y_pos)
    ax4.set_yticklabels(podz_nazwy, fontsize=9.5)
    ax4.invert_yaxis()
    ax4.set_xlabel("Masa filamentu [g]", fontsize=10)
    ax4.set_title("Rozkład masy i kosztu na podzespoły", fontsize=11.5, fontweight="bold", pad=10)
    max_pm = max(podz_masy) if podz_masy else 1.0
    ax4.set_xlim(0, max_pm * 1.38)
    for bar, m_val, k_val in zip(b4, podz_masy, podz_koszty):
        ax4.text(
            m_val + max_pm * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"{m_val:.0f} g ({k_val:.1f} zł)",
            va="center",
            ha="left",
            fontsize=9,
            fontweight="bold",
        )

    fig.suptitle(
        f"Zespół V8 + skrzynia + wydech — podsumowanie materiałów (Etap 4)\n"
        f"98 pozycji drukowanych ({lacznie['sztuki']} szt.) | {lacznie['vol_cm3']:.0f} cm³ bryły | "
        f"{lacznie['masa_g']:.0f} g filamentu | {lacznie['koszt_zl']:.2f} zł (+ {lacznie['kupne_pozycje']} poz. / {lacznie['kupne_sztuki']} szt. STAL_KOLKI)",
        fontsize=12.5,
        fontweight="bold",
        y=0.98,
    )
    plt.tight_layout(rect=(0.0, 0.0, 1.0, 0.92))
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


def buduj_zespol(
    *,
    interfejsy_path: str | Path | None = None,
    bom_path: str | Path | None = None,
    out_manifest: str | Path | None = None,
    out_raport: str | Path | None = None,
    out_png: str | Path | None = None,
    z_slicerem: bool = False,
    wypelnienie: int = 15,
    root: Path = ROOT,
) -> dict[str, Any]:
    """Buduje zbiorczy manifest.json, raport Markdown i wykres PNG dla calego zespolu."""
    ifc_p = _domyslna_sciezka_interfejsow(interfejsy_path)
    bom_p = Path(bom_path) if bom_path is not None else DOMYSLNY_BOM
    man_p = Path(out_manifest) if out_manifest is not None else DOMYSLNY_MANIFEST
    rap_p = Path(out_raport) if out_raport is not None else DOMYSLNY_RAPORT
    png_p = Path(out_png) if out_png is not None else DOMYSLNY_PNG

    ifc = _wczytaj_json(ifc_p)
    baza_mat = _wczytaj_json(MATERIALY_JSON)
    bom_res = kontrakt.waliduj_bom(bom_p)
    if not bom_res["ok"]:
        raise ValueError(f"Bledy BOM ({bom_p}): {bom_res['bledy']}")

    stol = tuple(float(v) for v in ifc.get("globalne", {}).get("stol_mm", [350.0, 320.0, 325.0]))
    cache_ocena = _wczytaj_cache_4_ocena(root)
    ps_dostepny = z_slicerem and (ocena.znajdz_prusaslicer() is not None)
    tmp_dir = root / ".narzedzia" / "tmp"
    if ps_dostepny:
        tmp_dir.mkdir(parents=True, exist_ok=True)

    czesci_manifest: list[dict[str, Any]] = []
    podsum_mat: dict[str, dict[str, Any]] = {
        m: {
            "pozycje": 0,
            "sztuki": 0,
            "vol_cm3": 0.0,
            "masa_g": 0.0,
            "koszt_zl": 0.0,
            "szczelne": 0,
            "uwagi_nawisy": 0,
            "nawis_0_1_powyzej_5": 0,
            "gestosc_g_cm3": float(baza_mat[m]["gestosc_g_cm3"]),
            "cena_zl_kg": float(baza_mat[m]["cena_zl_kg"]),
        }
        for m in KOLEJNOSC_POLIMEROW
    }
    podsum_podz: dict[str, dict[str, Any]] = {
        k: {"pozycje": 0, "sztuki": 0, "vol_cm3": 0.0, "masa_g": 0.0, "koszt_zl": 0.0}
        for k in ("Silnik core", "Osprzęt", "Skrzynia biegów", "Układ wydechowy")
    }

    kupne_poz = 0
    kupne_szt = 0
    zrodla_licznik: dict[str, int] = {"prusaslicer": 0, "cache_4_ocena": 0, "estymacja_objetosci": 0}
    uwagi_nawisy_lista: list[dict[str, Any]] = []

    for poz in bom_res["pozycje"]:
        nazwa = poz["czesc"]
        szt = int(poz["szt"])
        wersja = poz["wersja"]
        modul = poz["modul"]
        mat = poz["material"]
        if mat not in baza_mat:
            raise ValueError(f"Nieznany material '{mat}' dla czesci '{nazwa}'.")

        if mat == "STAL_KOLKI":
            kupne_poz += 1
            kupne_szt += szt
            czesci_manifest.append({
                "nazwa": nazwa,
                "modul": modul,
                "wersja": wersja,
                "material": mat,
                "ilosc": szt,
                "probka": False,
                "kupna": True,
                "stl": None,
            })
            continue

        stl_abs = rozwiaz_stl(nazwa, wersja, root=root)
        try:
            stl_rel = stl_abs.relative_to(root).as_posix()
        except ValueError:
            stl_rel = stl_abs.as_posix()

        an = ocena.analiza(stl_abs)
        mat_info = baza_mat[mat]
        gestosc = float(mat_info["gestosc_g_cm3"])
        cena_kg = float(mat_info["cena_zl_kg"])

        proj_folder = stl_abs.parents[2].name if len(stl_abs.parents) >= 3 else ""
        stl_stem = stl_abs.stem

        masa_szt_g: float
        zrodlo_masy: str
        if ps_dostepny:
            sl = ocena.tnij(stl_abs, stol, wypelnienie, cena_kg, tmp_dir, gestosc=gestosc)
            if sl and "g" in sl:
                masa_szt_g = float(sl["g"])
                zrodlo_masy = "prusaslicer"
            else:
                masa_szt_g = an["vol"] * gestosc * WSPOLCZYNNIK_FDM_OBJETOSC
                zrodlo_masy = "estymacja_objetosci"
        else:
            wpis_cache = cache_ocena.get((proj_folder, stl_stem))
            if wpis_cache and abs(wpis_cache[0] - an["vol"]) / max(an["vol"], 0.1) <= 0.08:
                masa_szt_g = wpis_cache[1] * (gestosc / wpis_cache[2])
                zrodlo_masy = "cache_4_ocena"
            else:
                masa_szt_g = an["vol"] * gestosc * WSPOLCZYNNIK_FDM_OBJETOSC
                zrodlo_masy = "estymacja_objetosci"

        zrodla_licznik[zrodlo_masy] = zrodla_licznik.get(zrodlo_masy, 0) + 1
        koszt_szt_zl = masa_szt_g * cena_kg / 1000.0
        vol_razem = an["vol"] * szt
        masa_razem = masa_szt_g * szt
        koszt_razem = koszt_szt_zl * szt
        miesci = all(an["wym"][i] <= stol[i] for i in range(3))

        pasma = an["nawisy_pasma"]
        ma_uwage_nawis = an["nawis"] > 5.0
        if ma_uwage_nawis:
            uwagi_nawisy_lista.append({
                "nazwa": nazwa,
                "material": mat,
                "wersja": wersja,
                "nawis_mm2": round(an["nawis"], 1),
                "pasma": {k: round(v, 1) for k, v in pasma.items()},
            })

        czesci_manifest.append({
            "nazwa": nazwa,
            "modul": modul,
            "wersja": wersja,
            "material": mat,
            "ilosc": szt,
            "probka": False,
            "kupna": False,
            "stl": stl_rel,
            "szczelny": bool(an["szczelny"]),
            "miesci_sie_na_stole": miesci,
            "wymiary_mm": [round(float(v), 2) for v in an["wym"]],
            "zmin_mm": round(float(an["zmin"]), 4),
            "objetosc_szt_cm3": round(float(an["vol"]), 3),
            "objetosc_razem_cm3": round(float(vol_razem), 3),
            "nawis_mm2": round(float(an["nawis"]), 2),
            "nawisy_pasma_mm2": {k: round(float(v), 2) for k, v in pasma.items()},
            "masa_szt_g": round(masa_szt_g, 2),
            "masa_razem_g": round(masa_razem, 2),
            "koszt_razem_zl": round(koszt_razem, 2),
            "zrodlo_masy": zrodlo_masy,
        })

        pm = podsum_mat[mat]
        pm["pozycje"] += 1
        pm["sztuki"] += szt
        pm["vol_cm3"] += vol_razem
        pm["masa_g"] += masa_razem
        pm["koszt_zl"] += koszt_razem
        if an["szczelny"]:
            pm["szczelne"] += 1
        if ma_uwage_nawis:
            pm["uwagi_nawisy"] += 1
        if pasma["0-1"] > 5.0:
            pm["nawis_0_1_powyzej_5"] += 1

        podz_klucz = PODZESPOLY_MAPA.get(modul, "Silnik core")
        pp = podsum_podz[podz_klucz]
        pp["pozycje"] += 1
        pp["sztuki"] += szt
        pp["vol_cm3"] += vol_razem
        pp["masa_g"] += masa_razem
        pp["koszt_zl"] += koszt_razem

    for d in podsum_mat.values():
        d["vol_cm3"] = round(d["vol_cm3"], 1)
        d["masa_g"] = round(d["masa_g"], 1)
        d["koszt_zl"] = round(d["koszt_zl"], 2)
    for d in podsum_podz.values():
        d["vol_cm3"] = round(d["vol_cm3"], 1)
        d["masa_g"] = round(d["masa_g"], 1)
        d["koszt_zl"] = round(d["koszt_zl"], 2)

    lacznie = {
        "drukowane_pozycje": sum(d["pozycje"] for d in podsum_mat.values()),
        "sztuki": sum(d["sztuki"] for d in podsum_mat.values()),
        "vol_cm3": round(sum(d["vol_cm3"] for d in podsum_mat.values()), 1),
        "masa_g": round(sum(d["masa_g"] for d in podsum_mat.values()), 1),
        "koszt_zl": round(sum(d["koszt_zl"] for d in podsum_mat.values()), 2),
        "szczelne": sum(d["szczelne"] for d in podsum_mat.values()),
        "uwagi_nawisy": sum(d["uwagi_nawisy"] for d in podsum_mat.values()),
        "nawis_0_1_powyzej_5": sum(d["nawis_0_1_powyzej_5"] for d in podsum_mat.values()),
        "kupne_pozycje": kupne_poz,
        "kupne_sztuki": kupne_szt,
    }

    luzy_biezace = kontrakt.zaladuj_luzy(ifc_p)
    pl_ifc = ifc.get("globalne", {}).get("parametry_luzow", {})
    statusy_luzow = {k: pl_ifc.get(k, {}).get("status", "nieznany") for k in KOLEJNOSC_PARAMETROW}

    manifest = {
        "wersja": "2.0",
        "projekt": ifc.get("projekt", "v8-skrzynia-wydech"),
        "etap": "etap-4",
        "backend": "forma-pipe",
        "jednostki": "mm",
        "stol_mm": list(stol),
        "tryb_estymacji": "prusaslicer" if ps_dostepny else "cache_i_objetosc",
        "zrodla_masy": zrodla_licznik,
        "parametry_luzow_mm": luzy_biezace,
        "status_kalibracji": statusy_luzow,
        "podsumowanie": {
            "lacznie": lacznie,
            "per_material": podsum_mat,
            "per_podzespol": podsum_podz,
        },
        "czesci": czesci_manifest,
    }

    man_p.parent.mkdir(parents=True, exist_ok=True)
    man_p.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Raport Markdown
    uwagi_nawisy_lista.sort(key=lambda r: (r["pasma"]["0-1"], r["nawis_mm2"]), reverse=True)
    tryb_opis = (
        f"PrusaSlicer (`--z-slicerem`, wypełnienie {wypelnienie}%, 3 obrysy, warstwa 0.2 mm)"
        if ps_dostepny
        else f"szybka estymacja: cache `4_ocena.md` ({zrodla_licznik['cache_4_ocena']} części, przeskalowane gęstością docelowego materiału) + objętość×gęstość×{WSPOLCZYNNIK_FDM_OBJETOSC} ({zrodla_licznik['estymacja_objetosci']} części zmodyfikowanych w Etapie 2–3)"
    )

    rap_linie = [
        "# Etap 4 — Zbiorcza ocena zespołu V8 + skrzynia biegów + układ wydechowy",
        "",
        f"- **Projekt:** `{manifest['projekt']}` (stół `{stol[0]:.0f} × {stol[1]:.0f} × {stol[2]:.0f} mm`)",
        f"- **Części drukowane:** **{lacznie['drukowane_pozycje']} pozycji ({lacznie['sztuki']} szt.)**, wszystkie szczelne: **{lacznie['szczelne']}/{lacznie['drukowane_pozycje']}**",
        f"- **Części kupne (`STAL_KOLKI`):** **{kupne_poz} pozycji ({kupne_szt} szt.)** (kołki, pręty, sprężynki, wkręty M3)",
        f"- **Metoda wyliczenia masy i kosztu:** {tryb_opis}",
        f"- **Status kalibracji luzów:** " + ", ".join(f"`{k}={statusy_luzow[k]}`" for k in KOLEJNOSC_PARAMETROW),
        "",
        "## Podsumowanie per materiał",
        "",
        "| Materiał | Gęstość [g/cm³] | Cena [zł/kg] | Pozycje | Sztuki | Objętość bryły [cm³] | Szac. masa [g] | Szac. koszt [zł] | Szczelne | Z uwagami nawisów (>5 mm²) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for m in KOLEJNOSC_POLIMEROW:
        d = podsum_mat[m]
        rap_linie.append(
            f"| `{m}` | {d['gestosc_g_cm3']:.2f} | {d['cena_zl_kg']:.0f} | "
            f"{d['pozycje']} | {d['sztuki']} | {d['vol_cm3']:.1f} | {d['masa_g']:.1f} | {d['koszt_zl']:.2f} | "
            f"{d['szczelne']}/{d['pozycje']} | {d['uwagi_nawisy']} |"
        )

    rap_linie += [
        f"| **RAZEM (drukowane)** | – | – | **{lacznie['drukowane_pozycje']}** | **{lacznie['sztuki']}** | "
        f"**{lacznie['vol_cm3']:.1f}** | **{lacznie['masa_g']:.1f}** | **{lacznie['koszt_zl']:.2f}** | "
        f"**{lacznie['szczelne']}/{lacznie['drukowane_pozycje']}** | **{lacznie['uwagi_nawisy']}** |",
        f"| `STAL_KOLKI` (kupne) | 7.85 | – | {kupne_poz} | {kupne_szt} | – | – | – | kupne | – |",
        "",
        "> Koszt obejmuje wyłącznie filament dla 214 drukowanych części. Nie obejmuje stalowych kołków/prętów, wkrętów M3, energii ani wydruków próbnych.",
        "",
        "## Podsumowanie per podzespół",
        "",
        "| Podzespół | Pozycje | Sztuki | Objętość bryły [cm³] | Szac. masa [g] | Szac. koszt [zł] |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for nazwa_p, d in podsum_podz.items():
        rap_linie.append(
            f"| {nazwa_p} | {d['pozycje']} | {d['sztuki']} | {d['vol_cm3']:.1f} | {d['masa_g']:.1f} | {d['koszt_zl']:.2f} |"
        )

    rap_linie += [
        "",
        "## Diagnostyka nawisów (<45°, 3 pasma: 0–1° / 1–30° / 30–44.9°)",
        "",
        f"Łącznie **{lacznie['uwagi_nawisy']}** z {lacznie['drukowane_pozycje']} pozycji drukowanych ma sumaryczną powierzchnię nawisów `<45°` powyżej `5 mm²` "
        f"(w tym **{lacznie['nawis_0_1_powyzej_5']}** pozycji z płaskim sufitem `0–1° > 5 mm²`). Poniżej największe pozycje:",
        "",
        "| Część | Wersja | Materiał | Nawisy <45° [mm²] | Pasmo 0–1° | Pasmo 1–30° | Pasmo 30–44.9° |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for row in uwagi_nawisy_lista[:15]:
        rap_linie.append(
            f"| `{row['nazwa']}` | {row['wersja']} | `{row['material']}` | {row['nawis_mm2']:.1f} | "
            f"{row['pasma']['0-1']:.1f} | {row['pasma']['1-30']:.1f} | {row['pasma']['30-44.9']:.1f} |"
        )

    rap_linie += [
        "",
        "## Instrukcja 1-komendowej kalibracji po wydruku próbek",
        "",
        "Po wydrukowaniu zestawu próbek z sekcji `## Próbki jednorazowe` w `LISTA_CZESCI.md` i wyborze najlepiej pasujących luzów na docelowej drukarce:",
        "",
        "1. Sprawdź aktualne wartości robocze i zakresy próbek:",
        "   ```bash",
        "   python narzedzia/kalibruj.py pokaz",
        "   ```",
        "2. Podgląd zmian na sucho (`--dry-run`, bez zapisu do `interfejsy.json`):",
        "   ```bash",
        "   python narzedzia/kalibruj.py ustaw --clr-p 0.30 --clr-pin 0.30 --press 0.00 --clr-j 0.30 --clr-hex 0.20 --clr-hex-skrzynia 0.40 --backlash 0.30 --drukarka \"TwojaDrukarka\" --status skalibrowany --dry-run",
        "   ```",
        "3. Zapis skalibrowanych luzów do `interfejsy.json` (jedna komenda — automatycznie synchronizuje `tolerancje_bazowe_mm`, `przekladnie` oraz wszystkie `porty[]` i waliduje kontrakt):",
        "   ```bash",
        "   python narzedzia/kalibruj.py ustaw --clr-p <CLR_P> --clr-pin <CLR_PIN> --press <PRESS> --clr-j <CLR_J> --clr-hex <CLR_HEX> --clr-hex-skrzynia <AF13> --backlash <BACKLASH> --drukarka \"<DRUKARKA>\" --status skalibrowany",
        "   ```",
        "4. Regeneracja zbiorczego manifestu i oceny (z opcjonalnym dokładnym cięciem `--z-slicerem`) oraz weryfikacja kontraktu i testów:",
        "   ```bash",
        "   python narzedzia/kalibruj.py buduj && python narzedzia/kontrakt.py sprawdz . && pytest tests -v",
        "   ```",
        "",
        f"Wizualizacja podsumowania materiałów: `{png_p.relative_to(root).as_posix() if png_p.is_relative_to(root) else png_p.as_posix()}`.",
    ]

    rap_p.parent.mkdir(parents=True, exist_ok=True)
    rap_p.write_text("\n".join(rap_linie) + "\n", encoding="utf-8")

    _rysuj_wykres_materialow(png_p, podsum_mat, podsum_podz, lacznie)

    return {
        "ok": True,
        "manifest_path": str(man_p),
        "raport_path": str(rap_p),
        "png_path": str(png_p),
        "manifest": manifest,
    }


def main(argv: list[str] | None = None) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    ap = argparse.ArgumentParser(
        description="Kalibracja parametrow luzow (interfejsy.json) i zbiorcze budowanie zespolu V8 + skrzynia + wydech."
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_pokaz = sub.add_parser("pokaz", help="Pokaz tabele parametrow luzow, zakresy probek i status kalibracji")
    p_pokaz.add_argument("--interfejsy", type=Path, default=None, help="Sciezka do pliku interfejsy.json")

    p_ustaw = sub.add_parser("ustaw", help="Zaktualizuj parametry luzow i zsynchronizuj powiazane pola w interfejsy.json")
    p_ustaw.add_argument("--interfejsy", type=Path, default=None, help="Sciezka do pliku interfejsy.json")
    p_ustaw.add_argument("--clr-p", type=float, default=None, help="Luz tloka w cylindrze CLR_P [mm]")
    p_ustaw.add_argument("--clr-pin", type=float, default=None, help="Luz obrotowy sworznia CLR_PIN [mm]")
    p_ustaw.add_argument("--press", type=float, default=None, help="Naddatek wcisku kolka PRESS [mm]")
    p_ustaw.add_argument("--clr-j", type=float, default=None, help="Luz czopa w lozysku CLR_J [mm]")
    p_ustaw.add_argument("--clr-hex", type=float, default=None, help="Luz szesciokata silnika CLR_HEX [mm]")
    p_ustaw.add_argument("--clr-hex-skrzynia", type=float, default=None, help="Luz szesciokata skrzyni AF13 [mm]")
    p_ustaw.add_argument("--backlash", type=float, default=None, help="Luz miedzyzebny BACKLASH [mm]")
    p_ustaw.add_argument("--drukarka", type=str, default=None, help="Nazwa drukarki uzytej do kalibracji")
    p_ustaw.add_argument("--data", type=str, default=None, help="Data kalibracji w formacie YYYY-MM-DD")
    p_ustaw.add_argument("--status", type=str, default=None, help="Status parametrow (do_kalibracji / skalibrowany)")
    p_ustaw.add_argument("--dry-run", action="store_true", help="Pokaz planowane zmiany bez zapisu na dysk")

    p_buduj = sub.add_parser("buduj", help="Zbuduj zbiorczy wyjscie/manifest.json, raport oceny i wykres materialow")
    p_buduj.add_argument("--interfejsy", type=Path, default=None, help="Sciezka do interfejsy.json")
    p_buduj.add_argument("--bom", type=Path, default=None, help="Sciezka do LISTA_CZESCI.md")
    p_buduj.add_argument("--out-manifest", type=Path, default=None, help="Sciezka wyjsciowa dla manifest.json")
    p_buduj.add_argument("--out-raport", type=Path, default=None, help="Sciezka wyjsciowa dla raportu Markdown")
    p_buduj.add_argument("--out-png", type=Path, default=None, help="Sciezka wyjsciowa dla wykresu PNG")
    p_buduj.add_argument("--z-slicerem", action="store_true", help="Uzyj PrusaSlicera zamiast szybkiej estymacji")
    p_buduj.add_argument("--wypelnienie", type=int, default=15, help="Procent wypelnienia przy --z-slicerem (domyslnie 15)")

    args = ap.parse_args(argv)

    if args.cmd == "pokaz":
        print(pokaz_luzy(args.interfejsy))
        return

    if args.cmd == "ustaw":
        try:
            wyn = ustaw_luzy(
                args.interfejsy,
                clr_p=args.clr_p,
                clr_pin=args.clr_pin,
                press=args.press,
                clr_j=args.clr_j,
                clr_hex=args.clr_hex,
                clr_hex_skrzynia=args.clr_hex_skrzynia,
                backlash=args.backlash,
                drukarka=args.drukarka,
                data=args.data,
                status=args.status,
                dry_run=args.dry_run,
            )
        except (ValueError, KeyError, FileNotFoundError) as e:
            print(f"BLAD: {e}", file=sys.stderr)
            sys.exit(1)

        prefix = "[DRY-RUN] " if args.dry_run else ""
        if wyn["zmiany"]:
            print(f"{prefix}Planowane zmiany ({len(wyn['zmiany'])}) w {wyn['sciezka']}:")
            for zm in wyn["zmiany"]:
                print(f"  - {zm}")
        else:
            print(f"{prefix}Brak zmian w {wyn['sciezka']}.")

        if not wyn["ok"]:
            print("BLAD WALIDACJI KONTRAKTU — plik NIE zostal zapisany:", file=sys.stderr)
            for b in wyn["walidacja"]["bledy"]:
                print(f"  * {b}", file=sys.stderr)
            sys.exit(1)

        if wyn["zapisano"]:
            print(f"Zapisano i zwalidowano kontrakt ({wyn['walidacja']['porty_sprawdzone']} portow OK).")
        else:
            print(f"{prefix}Walidacja kontraktu OK ({wyn['walidacja']['porty_sprawdzone']} portow). Plik nie zostal zmodyfikowany.")
        return

    if args.cmd == "buduj":
        wyn = buduj_zespol(
            interfejsy_path=args.interfejsy,
            bom_path=args.bom,
            out_manifest=args.out_manifest,
            out_raport=args.out_raport,
            out_png=args.out_png,
            z_slicerem=args.z_slicerem,
            wypelnienie=args.wypelnienie,
        )
        lacz = wyn["manifest"]["podsumowanie"]["lacznie"]
        print(
            f"Zbudowano zespol: {lacz['drukowane_pozycje']} pozycji drukowanych ({lacz['sztuki']} szt.), "
            f"{lacz['kupne_pozycje']} kupnych ({lacz['kupne_sztuki']} szt.)."
        )
        print(f"  Suma druku: {lacz['vol_cm3']:.1f} cm3 bryly, {lacz['masa_g']:.1f} g, {lacz['koszt_zl']:.2f} zl")
        print(f"  Manifest:   {wyn['manifest_path']}")
        print(f"  Raport:     {wyn['raport_path']}")
        print(f"  Wykres PNG: {wyn['png_path']}")


if __name__ == "__main__":
    main()
