"""Walidator kontraktow interfejsow (interfejsy.json), BOM (LISTA_CZESCI.md) oraz spojnosci manifest.json.

Uzycie CLI:
  python narzedzia/kontrakt.py sprawdz <projekt_lub_json> [--bom <LISTA_CZESCI.md>]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import unicodedata
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DOZWOLONE_TYPY_PORTOW = {"wal_szesciokat", "kolki_ustalajace", "flansza", "styk_osiowy"}
DOZWOLONE_PASOWANIA = {"wcisk", "luz", "obrot", "szesciokat"}
DOZWOLONE_ROLE = {"dawca", "biorca"}

DOMYSLNE_LUZY: dict[str, float] = {
    "CLR_P": 0.3,
    "CLR_PIN": 0.3,
    "PRESS": 0.0,
    "CLR_J": 0.3,
    "CLR_HEX": 0.2,
    "CLR_HEX_SKRZYNIA": 0.4,
    "BACKLASH": 0.3,
}


def zaladuj_luzy(sciezka: str | Path | None = None) -> dict[str, float]:
    """Laczy generatory z jednym zrodlem parametrow luzow (interfejsy.json).

    Kolejnosc wyboru pliku:
      1. jawny argument `sciezka`,
      2. zmienna srodowiskowa `DRUK3D_INTERFEJSY`,
      3. `ROOT / "interfejsy.json"`.

    Gdy pliku lub wpisu brakuje, zwraca bezpieczne wartosci domyslne.
    """
    wynik = dict(DOMYSLNE_LUZY)
    if sciezka is not None:
        p = Path(sciezka)
    else:
        env_path = os.environ.get("DRUK3D_INTERFEJSY", "").strip()
        p = Path(env_path) if env_path else (ROOT / "interfejsy.json")

    if not p.is_file():
        return wynik

    try:
        dane = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return wynik

    if not isinstance(dane, dict):
        return wynik

    pl = dane.get("globalne", {}).get("parametry_luzow", {})
    if not isinstance(pl, dict):
        return wynik

    for nazwa in ("CLR_P", "CLR_PIN", "PRESS", "CLR_J", "CLR_HEX", "BACKLASH"):
        wpis = pl.get(nazwa)
        if isinstance(wpis, dict) and "wartosc_robocza_mm" in wpis:
            try:
                wynik[nazwa] = float(wpis["wartosc_robocza_mm"])
            except (TypeError, ValueError):
                pass

    clr_hex = pl.get("CLR_HEX")
    if isinstance(clr_hex, dict) and "wariant_skrzynia_af13_mm" in clr_hex:
        try:
            wynik["CLR_HEX_SKRZYNIA"] = float(clr_hex["wariant_skrzynia_af13_mm"])
        except (TypeError, ValueError):
            pass

    return wynik


def _norm_naglowek(txt: str) -> str:
    s = unicodedata.normalize("NFKD", txt.strip().lower())
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.replace("ł", "l")
    return s.strip(". ")


def _wczytaj_json(dane_lub_sciezka: dict[str, Any] | str | Path) -> dict[str, Any]:
    if isinstance(dane_lub_sciezka, dict):
        return dane_lub_sciezka
    p = Path(dane_lub_sciezka)
    if not p.exists():
        raise FileNotFoundError(f"Brak pliku interfejsow: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def _wektor3(val: Any, nazwa: str, bledy: list[str]) -> list[float] | None:
    if not isinstance(val, (list, tuple)) or len(val) != 3:
        bledy.append(f"{nazwa} musi byc 3-elementowa lista liczb.")
        return None
    try:
        return [float(x) for x in val]
    except (TypeError, ValueError):
        bledy.append(f"{nazwa} zawiera nieliczbowe wspolrzedne.")
        return None


def _norm(v: list[float]) -> float:
    return math.sqrt(sum(c * c for c in v))


def _dot(a: list[float], b: list[float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _sub(a: list[float], b: list[float]) -> list[float]:
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]


def _sprawdz_pasowanie(port_id: str, pasowanie: str | None, luz: float | None, bledy: list[str], ostrz: list[str]) -> None:
    if pasowanie is None:
        return
    if pasowanie not in DOZWOLONE_PASOWANIA:
        ostrz.append(f"Port '{port_id}': niestandardowe pasowanie '{pasowanie}'.")
        return
    if luz is None:
        return
    if pasowanie == "wcisk" and luz > 0.05:
        bledy.append(f"Port '{port_id}': pasowanie 'wcisk' wymaga luz_nominalny <= 0.05 mm (jest {luz:.3f} mm).")
    elif pasowanie in ("luz", "obrot") and luz <= 0.0:
        bledy.append(f"Port '{port_id}': pasowanie '{pasowanie}' wymaga luz_nominalny > 0.0 mm (jest {luz:.3f} mm).")
    elif pasowanie == "szesciokat" and luz < 0.0:
        bledy.append(f"Port '{port_id}': pasowanie 'szesciokat' wymaga luz_nominalny >= 0.0 mm (jest {luz:.3f} mm).")


def waliduj_interfejsy(dane_lub_sciezka: dict[str, Any] | str | Path) -> dict[str, Any]:
    """Waliduje schemat i pary portow w interfejsy.json."""
    bledy: list[str] = []
    ostrzezenia: list[str] = []

    try:
        dane = _wczytaj_json(dane_lub_sciezka)
    except FileNotFoundError as e:
        return {"ok": False, "bledy": [str(e)], "ostrzezenia": [], "porty_sprawdzone": 0}
    except json.JSONDecodeError as e:
        return {"ok": False, "bledy": [f"Blad skladni JSON: {e}"], "ostrzezenia": [], "porty_sprawdzone": 0}

    if not isinstance(dane, dict):
        return {"ok": False, "bledy": ["Korzen interfejsy.json musi byc obiektem JSON."], "ostrzezenia": [], "porty_sprawdzone": 0}

    porty_lista = dane.get("porty")
    if not isinstance(porty_lista, list):
        bledy.append("Brak listy 'porty' w interfejsy.json.")
        return {"ok": False, "bledy": bledy, "ostrzezenia": ostrzezenia, "porty_sprawdzone": 0}

    porty_mapa: dict[str, dict[str, Any]] = {}
    geom_cache: dict[str, tuple[list[float], list[float], float]] = {}

    for idx, p in enumerate(porty_lista):
        if not isinstance(p, dict):
            bledy.append(f"Port #{idx} nie jest obiektem.")
            continue
        pid = p.get("id")
        if not pid or not isinstance(pid, str):
            bledy.append(f"Port #{idx}: brak poprawnego pola 'id'.")
            continue
        if pid in porty_mapa:
            bledy.append(f"Zduplikowane id portu: '{pid}'.")
            continue

        typ = p.get("typ")
        if not typ or not isinstance(typ, str):
            bledy.append(f"Port '{pid}': brak wymaganego pola 'typ'.")
        elif typ not in DOZWOLONE_TYPY_PORTOW:
            ostrzezenia.append(f"Port '{pid}': nietypowy typ portu '{typ}'.")

        pos = _wektor3(p.get("pozycja"), f"Port '{pid}'.pozycja", bledy)
        os_v = _wektor3(p.get("os"), f"Port '{pid}'.os", bledy)
        if os_v is not None:
            nrm = _norm(os_v)
            if nrm <= 1e-9:
                bledy.append(f"Port '{pid}': wektor 'os' ma zerowa dlugosc.")
                os_v = None
            else:
                os_v = [c / nrm for c in os_v]

        sred = p.get("srednica")
        try:
            sred_f = float(sred)
            if sred_f <= 0:
                bledy.append(f"Port '{pid}': 'srednica' musi byc > 0 (jest {sred_f}).")
        except (TypeError, ValueError):
            bledy.append(f"Port '{pid}': brak lub niepoprawna 'srednica'.")
            sred_f = 0.0

        rola = p.get("rola")
        if rola is not None and rola not in DOZWOLONE_ROLE:
            bledy.append(f"Port '{pid}': niepoprawna rola '{rola}' (dozwolone: dawca/biorca).")

        luz_nom = p.get("luz_nominalny")
        luz_f: float | None = None
        if luz_nom is not None:
            try:
                luz_f = float(luz_nom)
            except (TypeError, ValueError):
                bledy.append(f"Port '{pid}': niepoprawny 'luz_nominalny'.")
        _sprawdz_pasowanie(pid, p.get("pasowanie"), luz_f, bledy, ostrzezenia)

        porty_mapa[pid] = p
        if pos is not None and os_v is not None and sred_f > 0:
            geom_cache[pid] = (pos, os_v, sred_f)

    # Walidacja par portow
    sprawdzone_pary: set[tuple[str, str]] = set()
    for pid, a in porty_mapa.items():
        para_id = a.get("para_z")
        if not para_id:
            continue
        if para_id == pid:
            bledy.append(f"Port '{pid}': para_z wskazuje na samego siebie.")
            continue
        if para_id not in porty_mapa:
            bledy.append(f"Port '{pid}': wiszace odniesienie para_z='{para_id}' (brak portu docelowego).")
            continue

        b = porty_mapa[para_id]
        b_para = b.get("para_z")
        if b_para and b_para != pid:
            ostrzezenia.append(f"Port '{pid}' paruje z '{para_id}', ale '{para_id}' wskazuje na '{b_para}'.")

        klucz = tuple(sorted((pid, para_id)))
        if klucz in sprawdzone_pary:
            continue
        sprawdzone_pary.add(klucz)

        if a.get("typ") != b.get("typ"):
            bledy.append(f"Para '{pid}' <-> '{para_id}': niezgodny typ ({a.get('typ')} vs {b.get('typ')}).")

        ra, rb = a.get("rola"), b.get("rola")
        if ra and rb and ra == rb:
            bledy.append(f"Para '{pid}' <-> '{para_id}': obie strony maja te sama role '{ra}' (wymagane dawca/biorca).")

        if pid not in geom_cache or para_id not in geom_cache:
            continue

        pos_a, u_a, d_a = geom_cache[pid]
        pos_b, u_b, d_b = geom_cache[para_id]

        # Wspolosiowosc
        cos_ang = abs(_dot(u_a, u_b))
        if cos_ang < 1.0 - 1e-4:
            bledy.append(f"Para '{pid}' <-> '{para_id}': brak wspolosiowosci (|dot|={cos_ang:.6f} < 0.9999).")

        # Odleglosc promieniowa i osiowa
        delta = _sub(pos_b, pos_a)
        proj = _dot(delta, u_a)
        d_ax = abs(proj)
        d_rad_sq = max(0.0, _dot(delta, delta) - proj * proj)
        d_rad = math.sqrt(d_rad_sq)

        if d_rad > 0.05:
            bledy.append(f"Para '{pid}' <-> '{para_id}': odchyłka promieniowa {d_rad:.3f} mm > 0.05 mm.")

        luz_ax_a = float(a.get("luz_osiowy", 0.0) or 0.0)
        luz_ax_b = float(b.get("luz_osiowy", 0.0) or 0.0)
        limit_ax = max(luz_ax_a, luz_ax_b) + 0.05
        if d_ax > limit_ax:
            bledy.append(
                f"Para '{pid}' <-> '{para_id}': niezgodnosc osiowa {d_ax:.3f} mm > limit {limit_ax:.3f} mm."
            )

        # Srednica i pasowanie
        if abs(d_a - d_b) > 0.01:
            bledy.append(f"Para '{pid}' <-> '{para_id}': niezgodna srednica nominalna ({d_a:.3f} vs {d_b:.3f} mm).")

        pa, pb = a.get("pasowanie"), b.get("pasowanie")
        if pa and pb and pa != pb:
            bledy.append(f"Para '{pid}' <-> '{para_id}': niezgodne pasowanie ('{pa}' vs '{pb}').")

        la, lb = a.get("luz_nominalny"), b.get("luz_nominalny")
        if la is not None and lb is not None:
            if abs(float(la) - float(lb)) > 0.05:
                bledy.append(
                    f"Para '{pid}' <-> '{para_id}': niezgodny luz_nominalny ({float(la):.3f} vs {float(lb):.3f} mm)."
                )

    return {
        "ok": len(bledy) == 0,
        "bledy": bledy,
        "ostrzezenia": ostrzezenia,
        "porty_sprawdzone": len(porty_mapa),
    }


def waliduj_bom(tekst_lub_sciezka: str | Path) -> dict[str, Any]:
    """Waliduje tabele BOM Markdown (LISTA_CZESCI.md)."""
    bledy: list[str] = []
    ostrzezenia: list[str] = []

    if isinstance(tekst_lub_sciezka, Path) or (
        isinstance(tekst_lub_sciezka, str) and "\n" not in tekst_lub_sciezka and Path(tekst_lub_sciezka).exists()
    ):
        p = Path(tekst_lub_sciezka)
        if not p.exists():
            return {"ok": False, "bledy": [f"Brak pliku BOM: {p}"], "ostrzezenia": [], "pozycje": []}
        tekst = p.read_text(encoding="utf-8")
    else:
        tekst = str(tekst_lub_sciezka)

    linie = tekst.splitlines()
    pozycje: list[dict[str, Any]] = []

    i = 0
    while i < len(linie):
        line = linie[i].strip()
        if line.startswith("|") and "|" in line[1:]:
            nag_raw = [c.strip() for c in line.strip("|").split("|")]
            nag = [_norm_naglowek(c) for c in nag_raw]
            # Sprawdz czy kolejna linia to separator tabeli |---|---|
            if i + 1 < len(linie) and set(linie[i + 1].strip().replace("|", "").replace("-", "").replace(":", "").strip()) == set():
                idx_czesc = next((k for k, h in enumerate(nag) if h in ("czesc", "nazwa", "pozycja", "element")), None)
                idx_szt = next((k for k, h in enumerate(nag) if h in ("szt", "ilosc", "qty", "liczba")), None)
                idx_wer = next((k for k, h in enumerate(nag) if h in ("wersja", "wydanie", "ver")), None)
                idx_mat = next((k for k, h in enumerate(nag) if h in ("material", "mat")), None)
                idx_mod = next((k for k, h in enumerate(nag) if h in ("modul", "podzespol")), None)
                i += 2
                while i < len(linie) and linie[i].strip().startswith("|"):
                    row_line = linie[i].strip()
                    cols = [c.strip() for c in row_line.strip("|").split("|")]
                    i += 1
                    if idx_czesc is None or idx_czesc >= len(cols):
                        continue
                    nazwa = cols[idx_czesc]
                    if not nazwa or nazwa.startswith("---"):
                        continue
                    szt_raw = cols[idx_szt] if (idx_szt is not None and idx_szt < len(cols)) else ""
                    try:
                        szt = int(szt_raw)
                        if szt <= 0:
                            bledy.append(f"BOM '{nazwa}': ilosc musi byc > 0 (jest {szt}).")
                    except (ValueError, TypeError):
                        bledy.append(f"BOM '{nazwa}': brak lub niepoprawna calkowita ilosc ('{szt_raw}').")
                        szt = 0
                    wersja = cols[idx_wer] if (idx_wer is not None and idx_wer < len(cols)) else ""
                    material = cols[idx_mat] if (idx_mat is not None and idx_mat < len(cols)) else ""
                    modul = cols[idx_mod] if (idx_mod is not None and idx_mod < len(cols)) else ""
                    pozycje.append({
                        "czesc": nazwa,
                        "szt": szt,
                        "wersja": wersja,
                        "material": material,
                        "modul": modul,
                    })
                continue
        i += 1

    if not pozycje:
        bledy.append("Tabela BOM nie zawiera zadnych wierszy danych.")
        return {"ok": False, "bledy": bledy, "ostrzezenia": ostrzezenia, "pozycje": []}

    widziane: dict[str, dict[str, Any]] = {}
    for poz in pozycje:
        klucz = poz["czesc"].strip().lower()
        if klucz in widziane:
            poprz = widziane[klucz]
            if poz["wersja"] and poprz["wersja"] and poz["wersja"] != poprz["wersja"]:
                bledy.append(
                    f"BOM duplikat '{poz['czesc']}' ze sprzeczna wersja: '{poprz['wersja']}' vs '{poz['wersja']}'."
                )
            elif poz["wersja"] and not poprz["wersja"]:
                poprz["wersja"] = poz["wersja"]
            if poz["material"] and poprz["material"] and poz["material"] != poprz["material"]:
                bledy.append(
                    f"BOM duplikat '{poz['czesc']}' ze sprzecznym materialem: '{poprz['material']}' vs '{poz['material']}'."
                )
            elif poz["material"] and not poprz["material"]:
                poprz["material"] = poz["material"]
            if not poz["wersja"] and not poz["material"]:
                ostrzezenia.append(f"BOM zduplikowana pozycja '{poz['czesc']}'.")
        else:
            widziane[klucz] = dict(poz)

    return {
        "ok": len(bledy) == 0,
        "bledy": bledy,
        "ostrzezenia": ostrzezenia,
        "pozycje": pozycje,
    }


def _rozwiaz_sciezke_projektu(projekt_lub_sciezka: str | Path) -> Path:
    p = Path(projekt_lub_sciezka)
    if p.exists():
        return p
    kand = ROOT / "projekty" / str(projekt_lub_sciezka)
    return kand


def sprawdz_projekt(projekt_dir: str | Path) -> dict[str, Any]:
    """Kompleksowe sprawdzenie projektu: interfejsy.json, LISTA_CZESCI.md oraz wyjscie/manifest.json."""
    proj = _rozwiaz_sciezke_projektu(projekt_dir)
    if proj.is_file():
        interfejsy_path = proj
        proj_root = proj.parent
    else:
        proj_root = proj
        interfejsy_path = proj_root / "interfejsy.json"

    if not interfejsy_path.exists():
        res_int = {"ok": False, "bledy": [f"Brak wymaganego pliku {interfejsy_path}"], "ostrzezenia": [], "porty_sprawdzone": 0}
        return {
            "ok": False,
            "bledy": list(res_int["bledy"]),
            "ostrzezenia": [],
            "interfejsy": res_int,
            "bom": None,
        }

    res_int = waliduj_interfejsy(interfejsy_path)
    bledy = list(res_int["bledy"])
    ostrzezenia = list(res_int["ostrzezenia"])

    bom_res: dict[str, Any] | None = None
    bom_path = proj_root / "LISTA_CZESCI.md"
    if bom_path.exists():
        bom_res = waliduj_bom(bom_path)
        bledy.extend(bom_res["bledy"])
        ostrzezenia.extend(bom_res["ostrzezenia"])

    manifest_path = proj_root / "wyjscie" / "manifest.json"
    if manifest_path.exists():
        try:
            interfejsy_dane = json.loads(interfejsy_path.read_text(encoding="utf-8"))
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            int_stol = interfejsy_dane.get("globalne", {}).get("stol_mm")
            man_stol = manifest.get("stol_mm")
            if int_stol and man_stol and len(int_stol) == 3 and len(man_stol) == 3:
                if any(abs(float(a) - float(b)) > 0.1 for a, b in zip(int_stol, man_stol)):
                    bledy.append(
                        f"Niezgodnosc stol_mm miedzy interfejsy.json ({int_stol}) a manifest.json ({man_stol})."
                    )
            for cz in manifest.get("czesci", []):
                nazwa = cz.get("nazwa", "<bez_nazwy>")
                if not cz.get("material"):
                    bledy.append(f"manifest.json: czesc '{nazwa}' nie ma zadeklarowanego pola 'material'.")
        except Exception as e:
            bledy.append(f"Blad odczytu manifest.json: {e}")

    return {
        "ok": len(bledy) == 0,
        "bledy": bledy,
        "ostrzezenia": ostrzezenia,
        "interfejsy": res_int,
        "bom": bom_res,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Walidator kontraktow interfejsow i BOM")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("sprawdz", help="Sprawdz projekt, interfejsy.json lub BOM")
    sp.add_argument("cel", help="Nazwa projektu w projekty/, katalog projektu lub plik interfejsy.json")
    sp.add_argument("--bom", help="Opcjonalna sciezka do pliku LISTA_CZESCI.md")

    args = ap.parse_args()
    if args.cmd == "sprawdz":
        wynik = sprawdz_projekt(args.cel)
        if args.bom:
            bom_res = waliduj_bom(Path(args.bom))
            wynik["bom"] = bom_res
            wynik["bledy"].extend(bom_res["bledy"])
            wynik["ostrzezenia"].extend(bom_res["ostrzezenia"])
            wynik["ok"] = len(wynik["bledy"]) == 0
        print(json.dumps(wynik, ensure_ascii=False, indent=2))
        sys.exit(0 if wynik["ok"] else 1)


if __name__ == "__main__":
    main()
