"""Obliczenia inzynierskie z uwzglednieniem anizotropii druku FDM (XY vs Z),
zginania kompozytowego, skrecania, gniazd kolkowych, zebow Lewisa, zatrzaskow,
bilansu momentu/pelzania oraz rekomendacji materialu.

Uzycie CLI:
  python narzedzia/fizyka.py analizuj <obciazenia.json> [--out <raport.json>]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DOMYSLNE_MATERIALY = Path(__file__).resolve().parent / "materialy.json"
POLIMERY_REKOMENDOWANE = ["PLA", "PLA+", "PETG", "PETG-CF", "ASA", "PA12", "PA12-CF"]


def zaladuj_materialy(sciezka: str | Path | None = None) -> dict[str, dict[str, Any]]:
    p = Path(sciezka) if sciezka is not None else DOMYSLNE_MATERIALY
    if not p.exists():
        raise FileNotFoundError(f"Brak pliku bazy materialow: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def _rozwiąż_material(material: str | dict[str, Any], baza: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    if isinstance(material, dict):
        return material
    b = baza if baza is not None else zaladuj_materialy()
    if material not in b:
        raise ValueError(f"Nieznany material: '{material}'. Dostepne: {', '.join(b.keys())}")
    return b[material]


def _sprawdz_orientacje(orientacja: str) -> str:
    ori = (orientacja or "XY").strip().upper()
    if ori not in ("XY", "Z"):
        raise ValueError(f"Nieprawidlowa orientacja '{orientacja}' (oczekiwano 'XY' lub 'Z').")
    return ori


def przekroj_kolo(d_mm: float, d_wew_mm: float = 0.0) -> dict[str, float]:
    """Parametry geometryczne przekroju kolowego pelnego lub rurowego."""
    if d_mm <= 0:
        raise ValueError(f"d_mm musi byc > 0 (podano {d_mm}).")
    if d_wew_mm < 0:
        raise ValueError(f"d_wew_mm nie moze byc ujemne (podano {d_wew_mm}).")
    if d_wew_mm >= d_mm:
        raise ValueError(f"d_wew_mm ({d_wew_mm}) musi byc mniejsze od d_mm ({d_mm}).")

    A = math.pi / 4.0 * (d_mm**2 - d_wew_mm**2)
    I = math.pi / 64.0 * (d_mm**4 - d_wew_mm**4)
    W = I / (d_mm / 2.0)
    I_o = 2.0 * I
    W_o = I_o / (d_mm / 2.0)
    return {
        "A_mm2": A,
        "I_mm4": I,
        "W_mm3": W,
        "I_o_mm4": I_o,
        "W_o_mm3": W_o,
    }


def przekroj_prostokat(b_mm: float, h_mm: float) -> dict[str, float]:
    """Parametry geometryczne przekroju prostokatnego (zginanie w plaszczyznie h)."""
    if b_mm <= 0 or h_mm <= 0:
        raise ValueError(f"Wymiary b_mm ({b_mm}) i h_mm ({h_mm}) musza byc > 0.")
    A = b_mm * h_mm
    I = b_mm * (h_mm**3) / 12.0
    W = b_mm * (h_mm**2) / 6.0
    # Przyblizenie skrecania dla prostokata (a >= b)
    a, b = max(b_mm, h_mm), min(b_mm, h_mm)
    beta = 1.0 / 3.0 - 0.21 * (b / a) * (1.0 - (b**4) / (12.0 * a**4))
    I_o = beta * a * (b**3)
    W_o = (0.208 + 0.125 * (1.0 - b / a)) * a * (b**2)
    return {
        "A_mm2": A,
        "I_mm4": I,
        "W_mm3": W,
        "I_o_mm4": I_o,
        "W_o_mm3": W_o,
    }


def zginanie(
    moment_Nmm: float,
    W_mm3: float,
    I_mm4: float,
    L_mm: float,
    material: str | dict[str, Any],
    orientacja: str = "XY",
    sila_N: float | None = None,
) -> dict[str, Any]:
    """Obliczenia zginania belki jednorodnej z uwzglednieniem anizotropii XY/Z."""
    if W_mm3 <= 0 or I_mm4 <= 0 or L_mm <= 0:
        raise ValueError("W_mm3, I_mm4 i L_mm musza byc > 0.")
    mat = _rozwiąż_material(material)
    ori = _sprawdz_orientacje(orientacja)

    sigma_dop = float(mat["sigma_z_MPa"] if ori == "Z" else mat["sigma_xy_MPa"])
    E_MPa = float(mat["E_z_MPa"] if ori == "Z" else mat["E_xy_MPa"])
    sigma_MPa = abs(float(moment_Nmm)) / float(W_mm3)
    SF = sigma_dop / sigma_MPa if sigma_MPa > 0 else float("inf")

    if sila_N is not None:
        ugiecie_mm = (abs(float(sila_N)) * (float(L_mm) ** 3)) / (3.0 * E_MPa * float(I_mm4))
    else:
        ugiecie_mm = (abs(float(moment_Nmm)) * (float(L_mm) ** 2)) / (2.0 * E_MPa * float(I_mm4))

    ostrzezenia: list[str] = []
    if ori == "Z" and mat.get("typ") != "metal":
        ostrzezenia.append(
            f"pulapka_osi_Z: zginanie wzdluz osi druku Z wykorzystuje obnizona wytrzymalosc miedzywarstwowa ({sigma_dop:.1f} MPa)."
        )

    return {
        "material": mat.get("nazwa", str(material)),
        "orientacja": ori,
        "sigma_MPa": sigma_MPa,
        "sigma_dop_MPa": sigma_dop,
        "E_MPa": E_MPa,
        "SF": SF,
        "ugiecie_mm": ugiecie_mm,
        "ostrzezenia": ostrzezenia,
    }


def zginanie_kompozyt(
    moment_Nmm: float,
    d_zew_mm: float,
    d_wew_mm: float,
    L_mm: float,
    mat_zew: str | dict[str, Any],
    mat_wew: str | dict[str, Any],
    orientacja: str = "XY",
    sila_N: float | None = None,
) -> dict[str, Any]:
    """Zginanie belki kompozytowej (tuleja polimerowa + wewnetrzny kolek stalowy) metoda przekroju sprowadzonego."""
    if d_zew_mm <= 0 or d_wew_mm < 0 or d_wew_mm >= d_zew_mm or L_mm <= 0:
        raise ValueError("Wymagane: d_zew_mm > d_wew_mm >= 0 oraz L_mm > 0.")

    baza = zaladuj_materialy()
    m_zew = _rozwiąż_material(mat_zew, baza)
    m_wew = _rozwiąż_material(mat_wew, baza)
    ori = _sprawdz_orientacje(orientacja)

    E_zew = float(m_zew["E_z_MPa"] if ori == "Z" else m_zew["E_xy_MPa"])
    sigma_dop_zew = float(m_zew["sigma_z_MPa"] if ori == "Z" else m_zew["sigma_xy_MPa"])

    if m_wew.get("typ") == "metal":
        E_wew = float(m_wew["E_xy_MPa"])
        sigma_dop_wew = float(m_wew["sigma_xy_MPa"])
    else:
        E_wew = float(m_wew["E_z_MPa"] if ori == "Z" else m_wew["E_xy_MPa"])
        sigma_dop_wew = float(m_wew["sigma_z_MPa"] if ori == "Z" else m_wew["sigma_xy_MPa"])

    I_zew = math.pi / 64.0 * (d_zew_mm**4 - d_wew_mm**4)
    I_wew = math.pi / 64.0 * (d_wew_mm**4)
    EI_eq = E_zew * I_zew + E_wew * I_wew

    M = abs(float(moment_Nmm))
    sigma_zew_MPa = (M * (d_zew_mm / 2.0) / EI_eq) * E_zew
    sigma_wew_MPa = (M * (d_wew_mm / 2.0) / EI_eq) * E_wew if d_wew_mm > 0 else 0.0

    SF_zew = sigma_dop_zew / sigma_zew_MPa if sigma_zew_MPa > 0 else float("inf")
    SF_wew = sigma_dop_wew / sigma_wew_MPa if sigma_wew_MPa > 0 else float("inf")
    SF = min(SF_zew, SF_wew)

    if sila_N is not None:
        ugiecie_mm = (abs(float(sila_N)) * (float(L_mm) ** 3)) / (3.0 * EI_eq)
    else:
        ugiecie_mm = (M * (float(L_mm) ** 2)) / (2.0 * EI_eq)

    ostrzezenia: list[str] = []
    if ori == "Z" and m_zew.get("typ") != "metal":
        ostrzezenia.append("pulapka_osi_Z: osnowa polimerowa drukowana w osi Z ma obnizona wytrzymalosc warstw.")

    return {
        "orientacja": ori,
        "EI_eq_Nmm2": EI_eq,
        "sigma_zew_MPa": sigma_zew_MPa,
        "sigma_wew_MPa": sigma_wew_MPa,
        "SF_zew": SF_zew,
        "SF_wew": SF_wew,
        "SF": SF,
        "ugiecie_mm": ugiecie_mm,
        "ostrzezenia": ostrzezenia,
    }


def skrecanie(
    moment_Nmm: float,
    W_o_mm3: float,
    I_o_mm4: float,
    L_mm: float,
    material: str | dict[str, Any],
    orientacja: str = "XY",
) -> dict[str, Any]:
    """Obliczenia skrecania z uwzglednieniem anizotropii scinania miedzywarstwowego."""
    if W_o_mm3 <= 0 or I_o_mm4 <= 0 or L_mm <= 0:
        raise ValueError("W_o_mm3, I_o_mm4 i L_mm musza byc > 0.")
    mat = _rozwiąż_material(material)
    ori = _sprawdz_orientacje(orientacja)

    E_MPa = float(mat["E_z_MPa"] if ori == "Z" else mat["E_xy_MPa"])
    tau_dop = float(mat["tau_z_MPa"] if ori == "Z" else 0.577 * float(mat["sigma_xy_MPa"]))
    G_MPa = E_MPa / (2.0 * (1.0 + float(mat["nu"])))
    M = abs(float(moment_Nmm))
    tau_MPa = M / float(W_o_mm3)
    kat_deg = math.degrees(M * float(L_mm) / (G_MPa * float(I_o_mm4)))
    SF = tau_dop / tau_MPa if tau_MPa > 0 else float("inf")

    ostrzezenia: list[str] = []
    if ori == "Z" and mat.get("typ") != "metal":
        ostrzezenia.append("skrecanie_Z: scinanie miedzywarstwowe ograniczone przez tau_z_MPa.")

    return {
        "orientacja": ori,
        "tau_MPa": tau_MPa,
        "tau_dop_MPa": tau_dop,
        "G_MPa": G_MPa,
        "kat_deg": kat_deg,
        "SF": SF,
        "ostrzezenia": ostrzezenia,
    }


def gniazdo_kolka(
    sila_N: float,
    d_mm: float,
    t_mm: float,
    e_mm: float,
    material: str | dict[str, Any],
    wcisk_mm: float = 0.0,
    orientacja: str = "XY",
) -> dict[str, Any]:
    """Sprawdzenie docisku, scinania scianki (tear-out) i pekania kruchego gniazda kolka."""
    if d_mm <= 0 or t_mm <= 0 or e_mm <= 0.5 * d_mm:
        raise ValueError("Wymagane: d_mm > 0, t_mm > 0 oraz e_mm > 0.5 * d_mm.")
    mat = _rozwiąż_material(material)
    ori = _sprawdz_orientacje(orientacja)

    F = abs(float(sila_N))
    p_MPa = F / (d_mm * t_mm)
    sigma_dop_bearing = float(mat["sigma_z_MPa"] if ori == "Z" else mat["sigma_xy_MPa"])

    A_tear = 2.0 * (e_mm - 0.5 * d_mm) * t_mm
    tau_tear_MPa = F / A_tear
    tau_dop = float(mat["tau_z_MPa"] if ori == "Z" else 0.577 * float(mat["sigma_xy_MPa"]))

    SF_docisk = sigma_dop_bearing / p_MPa if p_MPa > 0 else float("inf")
    SF_scinanie = tau_dop / tau_tear_MPa if tau_tear_MPa > 0 else float("inf")
    SF = min(SF_docisk, SF_scinanie)

    ryzyko_pekniecia_kruchego = bool(wcisk_mm > 0 and mat.get("kruchy", False))
    ostrzezenia: list[str] = []
    if ryzyko_pekniecia_kruchego:
        ostrzezenia.append(
            "Kruchy material z wciskiem: ryzyko pekniecia gniazda — zalecany PETG/ASA lub zmniejszenie wcisku."
        )

    return {
        "orientacja": ori,
        "p_MPa": p_MPa,
        "tau_tear_MPa": tau_tear_MPa,
        "SF_docisk": SF_docisk,
        "SF_scinanie": SF_scinanie,
        "SF": SF,
        "ryzyko_pekniecia_kruchego": ryzyko_pekniecia_kruchego,
        "ostrzezenia": ostrzezenia,
    }


def zeby_lewisa(
    moment_Nmm: float,
    r_podzialowy_mm: float,
    modul_m_mm: float,
    szerokosc_b_mm: float,
    Y_lewis: float,
    material: str | dict[str, Any],
    orientacja: str = "XY",
) -> dict[str, Any]:
    """Wytrzymalosc zeba kola zebatego wg wzoru Lewisa."""
    if r_podzialowy_mm <= 0 or modul_m_mm <= 0 or szerokosc_b_mm <= 0 or Y_lewis <= 0:
        raise ValueError("r_podzialowy_mm, modul_m_mm, szerokosc_b_mm i Y_lewis musza byc > 0.")
    mat = _rozwiąż_material(material)
    ori = _sprawdz_orientacje(orientacja)

    sigma_dop = float(mat["sigma_z_MPa"] if ori == "Z" else mat["sigma_xy_MPa"])
    F_t_N = abs(float(moment_Nmm)) / float(r_podzialowy_mm)
    sigma_MPa = F_t_N / (float(szerokosc_b_mm) * float(modul_m_mm) * float(Y_lewis))
    SF = sigma_dop / sigma_MPa if sigma_MPa > 0 else float("inf")

    return {
        "orientacja": ori,
        "F_t_N": F_t_N,
        "sigma_MPa": sigma_MPa,
        "sigma_dop_MPa": sigma_dop,
        "SF": SF,
    }


def zatrzask(
    ugiecie_y_mm: float,
    grubosc_h_mm: float,
    dlugosc_L_mm: float,
    material: str | dict[str, Any],
    wsp_taper: float = 1.0,
) -> dict[str, Any]:
    """Odksztalcenie maksymalne ramienia zatrzasku sprezynowego."""
    if grubosc_h_mm <= 0 or dlugosc_L_mm <= 0:
        raise ValueError("grubosc_h_mm i dlugosc_L_mm musza byc > 0.")
    if ugiecie_y_mm < 0 or wsp_taper <= 0:
        raise ValueError("ugiecie_y_mm >= 0 i wsp_taper > 0.")
    mat = _rozwiąż_material(material)

    eps_pct = 100.0 * 1.5 * float(grubosc_h_mm) * float(ugiecie_y_mm) / (float(dlugosc_L_mm) ** 2) * float(wsp_taper)
    eps_dop_pct = 0.5 * float(mat["wydluzenie_zer_pct"])
    SF = eps_dop_pct / eps_pct if eps_pct > 0 else float("inf")

    ostrzezenia: list[str] = []
    if dlugosc_L_mm / grubosc_h_mm < 10.0:
        ostrzezenia.append("Stosunek L/h < 10: ramie zatrzasku zbyt sztywne, ryzyko koncentracji naprezen.")
    if mat.get("kruchy", False):
        ostrzezenia.append("Material kruchy: niskie dopuszczalne odksztalcenie zatrzasku (zalecany PETG/PA12).")

    return {
        "eps_pct": eps_pct,
        "eps_dop_pct": eps_dop_pct,
        "SF": SF,
        "ostrzezenia": ostrzezenia,
    }


def bilans_momentu(
    skladniki: list[dict[str, Any]],
    temperatura_C: float = 25.0,
    stale_obciazenie: bool = False,
    material: str | dict[str, Any] = "PLA",
) -> dict[str, Any]:
    """Bilans momentow oporowych/napedowych oraz ocena pelzania i odpornosci termicznej."""
    mat = _rozwiąż_material(material)
    moment_suma = 0.0
    szczegoly = []

    for poz in skladniki:
        typ = poz.get("typ", "opory")
        raw_sprawnosc = poz.get("sprawnosc", 1.0)
        sprawnosc = 1.0 if raw_sprawnosc is None else float(raw_sprawnosc)
        if sprawnosc <= 0:
            raise ValueError("sprawnosc musi byc > 0.")
        if poz.get("moment_Nmm") is not None:
            m_val = float(poz["moment_Nmm"]) / sprawnosc
        else:
            sila = float(poz.get("sila_N", 0.0))
            promien = float(poz.get("promien_mm", 0.0))
            mu = float(poz.get("mu", 1.0)) if typ == "tarcie" else float(poz.get("mu", 1.0) if "mu" in poz else 1.0)
            m_val = (sila * mu * promien) / sprawnosc
        moment_suma += m_val
        szczegoly.append({"typ": typ, "moment_Nmm": m_val})

    hdt = float(mat["hdt_C"])
    pelz = int(mat["pelzanie_1_5"])
    ok_termicznie = float(temperatura_C) < (hdt - 10.0)

    if not ok_termicznie or (stale_obciazenie and pelz >= 4):
        ryzyko_pelzania = "wysokie"
    elif stale_obciazenie and pelz >= 2:
        ryzyko_pelzania = "srednie"
    elif pelz >= 4 and temperatura_C >= 35.0:
        ryzyko_pelzania = "srednie"
    else:
        ryzyko_pelzania = "niskie"

    return {
        "material": mat.get("nazwa", str(material)),
        "moment_calkowity_Nmm": moment_suma,
        "szczegoly": szczegoly,
        "temperatura_C": float(temperatura_C),
        "hdt_C": hdt,
        "ok_termicznie": ok_termicznie,
        "ryzyko_pelzania": ryzyko_pelzania,
    }


def rekomenduj_material(zadanie: dict[str, Any]) -> dict[str, Any]:
    """Dobiera optymalny material FDM i orientacje druku oraz wyznacza triggery wkladki stalowej / FEA."""
    baza = zaladuj_materialy()
    L_mm = float(zadanie.get("L_mm", 45.0))
    sila_N = zadanie.get("sila_N")
    moment_Nmm = zadanie.get("moment_Nmm")
    if moment_Nmm is None:
        if sila_N is None:
            raise ValueError("Zadanie musi zawierac 'moment_Nmm' lub 'sila_N'.")
        moment_Nmm = abs(float(sila_N)) * L_mm
    else:
        moment_Nmm = float(moment_Nmm)

    W_mm3 = zadanie.get("W_mm3")
    I_mm4 = zadanie.get("I_mm4")
    d_mm = zadanie.get("d_mm") or zadanie.get("d_zew_mm")
    d_wew_mm = float(zadanie.get("d_wew_mm", 0.0) or 0.0)
    if W_mm3 is None or I_mm4 is None:
        if d_mm is not None:
            przek = przekroj_kolo(float(d_mm), d_wew_mm)
            W_mm3 = przek["W_mm3"]
            I_mm4 = przek["I_mm4"]
        else:
            raise ValueError("Zadanie musi podac W_mm3 i I_mm4 (albo d_mm).")
    W_mm3 = float(W_mm3)
    I_mm4 = float(I_mm4)

    wcisk = float(zadanie.get("wcisk", 0.0) or 0.0)
    temp_C = float(zadanie.get("temp_C", 25.0) or 25.0)
    stale_obciazenie = bool(zadanie.get("stale_obciazenie", False))
    orientacje = [o.upper() for o in zadanie.get("orientacje", ["Z", "XY"])]
    if not orientacje:
        raise ValueError("Lista orientacje nie moze byc pusta.")
    krytyczny_geometrycznie = bool(zadanie.get("krytyczny_geometrycznie", False))

    kandydaci: list[dict[str, Any]] = []
    for nazwa in POLIMERY_REKOMENDOWANE:
        mat = baza[nazwa]
        zg_xy = zginanie(moment_Nmm, W_mm3, I_mm4, L_mm, mat, orientacja="XY", sila_N=sila_N)
        zg_z = zginanie(moment_Nmm, W_mm3, I_mm4, L_mm, mat, orientacja="Z", sila_N=sila_N)
        sf_xy = zg_xy["SF"]
        sf_z = zg_z["SF"]

        ok_term = temp_C < (float(mat["hdt_C"]) - 10.0)
        uwagi: list[str] = []
        if not ok_term:
            uwagi.append(f"Temperatura {temp_C} C przekracza bezpieczny limit HDT ({mat['hdt_C']} C).")
        if wcisk > 0 and mat.get("kruchy", False):
            uwagi.append("Material kruchy przy wcisku (ryzyko pekniecia).")
        if stale_obciazenie and mat.get("pelzanie_1_5", 3) >= 4:
            uwagi.append("Wysokie pelzanie pod stalym obciazeniem.")
        if sf_z < 2.0:
            uwagi.append(f"SF_Z={sf_z:.2f} < 2.0 (slabe warstwy w osi Z).")
        if sf_xy < 2.0:
            uwagi.append(f"SF_XY={sf_xy:.2f} < 2.0.")

        # Ocena punktowa kandydatow
        best_ori = "XY" if ("XY" in orientacje and sf_xy >= sf_z) else orientacje[0]
        best_sf = sf_xy if best_ori == "XY" else sf_z
        zdyskwalifikowany = (not ok_term) or (best_sf < 2.0) or (wcisk > 0 and mat.get("kruchy", False))
        # Preferuj niekruche, odporne na pelzanie i ekonomiczne przy spelnieniu SF >= 2.0
        koszt_kara = float(mat["cena_zl_kg"]) / 1000.0
        pelz_kara = 0.5 * float(mat["pelzanie_1_5"]) if stale_obciazenie else 0.1 * float(mat["pelzanie_1_5"])
        kruchy_kara = 1.5 if mat.get("kruchy", False) else 0.0
        score = (0.0 if not zdyskwalifikowany else -1000.0) + min(best_sf, 4.0) - pelz_kara - kruchy_kara - koszt_kara

        kandydaci.append({
            "material": nazwa,
            "SF_XY": sf_xy,
            "SF_Z": sf_z,
            "najlepsza_orientacja": best_ori,
            "najlepszy_SF": best_sf,
            "ok_termicznie": ok_term,
            "uwagi": uwagi,
            "_score": score,
        })

    posortowani = sorted(kandydaci, key=lambda c: c["_score"], reverse=True)
    wybrany = posortowani[0]
    for c in kandydaci:
        c.pop("_score", None)

    best_sf_xy = max(c["SF_XY"] for c in kandydaci)
    best_sf_z = max(c["SF_Z"] for c in kandydaci)
    smukly_wspornik = bool(d_mm is not None and float(d_mm) > 0 and (L_mm / float(d_mm)) >= 3.5 and wybrany["najlepszy_SF"] < 3.0)

    wymaga_wkladki_stalowej = bool(
        best_sf_z < 2.0
        or best_sf_xy < 2.5
        or (wcisk > 0 and (sila_N is not None and abs(float(sila_N)) >= 20.0))
        or smukly_wspornik
    )
    wymaga_fea = bool(
        wybrany["SF_XY"] < 3.0
        or wybrany["SF_Z"] < 3.0
        or wymaga_wkladki_stalowej
        or krytyczny_geometrycznie
    )

    return {
        "material_rekomendowany": wybrany["material"],
        "orientacja_rekomendowana": wybrany["najlepsza_orientacja"],
        "min_obrysy": 4 if wybrany["najlepszy_SF"] < 3.0 else 3,
        "min_wypelnienie_pct": 40 if wybrany["najlepszy_SF"] < 3.0 else 25,
        "wymaga_wkladki_stalowej": wymaga_wkladki_stalowej,
        "wymaga_fea": wymaga_fea,
        "kandydaci": kandydaci,
    }


def analizuj_projekt(obciazenia_json: dict[str, Any] | str | Path) -> dict[str, Any]:
    """Analizuje zbiorczy plik obciazenia.json projektu."""
    if isinstance(obciazenia_json, dict):
        dane = obciazenia_json
    else:
        p = Path(obciazenia_json)
        dane = json.loads(p.read_text(encoding="utf-8"))

    wynik: dict[str, Any] = {
        "projekt": dane.get("projekt", ""),
        "warianty": [],
        "rekomendacja": None,
        "bilans": None,
    }

    for war in dane.get("warianty", []):
        nazwa = war.get("nazwa", "wariant")
        typ = war.get("typ", "zginanie")
        if typ == "zginanie_kompozyt":
            res = zginanie_kompozyt(
                moment_Nmm=war["moment_Nmm"],
                d_zew_mm=war["d_zew_mm"],
                d_wew_mm=war["d_wew_mm"],
                L_mm=war["L_mm"],
                mat_zew=war["mat_zew"],
                mat_wew=war["mat_wew"],
                orientacja=war.get("orientacja", "XY"),
                sila_N=war.get("sila_N"),
            )
        elif typ == "skrecanie":
            przek = przekroj_kolo(war["d_mm"], war.get("d_wew_mm", 0.0)) if "d_mm" in war else war
            res = skrecanie(
                moment_Nmm=war["moment_Nmm"],
                W_o_mm3=przek["W_o_mm3"],
                I_o_mm4=przek["I_o_mm4"],
                L_mm=war["L_mm"],
                material=war["material"],
                orientacja=war.get("orientacja", "XY"),
            )
        elif typ == "gniazdo_kolka":
            res = gniazdo_kolka(
                sila_N=war["sila_N"],
                d_mm=war["d_mm"],
                t_mm=war["t_mm"],
                e_mm=war["e_mm"],
                material=war["material"],
                wcisk_mm=war.get("wcisk_mm", 0.0),
                orientacja=war.get("orientacja", "XY"),
            )
        elif typ == "zeby_lewisa":
            res = zeby_lewisa(
                moment_Nmm=war["moment_Nmm"],
                r_podzialowy_mm=war["r_podzialowy_mm"],
                modul_m_mm=war["modul_m_mm"],
                szerokosc_b_mm=war["szerokosc_b_mm"],
                Y_lewis=war["Y_lewis"],
                material=war["material"],
                orientacja=war.get("orientacja", "XY"),
            )
        else:
            if "W_mm3" in war and "I_mm4" in war:
                W_mm3, I_mm4 = war["W_mm3"], war["I_mm4"]
            else:
                przek = przekroj_kolo(war["d_mm"], war.get("d_wew_mm", 0.0))
                W_mm3, I_mm4 = przek["W_mm3"], przek["I_mm4"]
            res = zginanie(
                moment_Nmm=war["moment_Nmm"],
                W_mm3=W_mm3,
                I_mm4=I_mm4,
                L_mm=war["L_mm"],
                material=war["material"],
                orientacja=war.get("orientacja", "XY"),
                sila_N=war.get("sila_N"),
            )
        wynik["warianty"].append({"nazwa": nazwa, "typ": typ, **res})

    if "zadanie" in dane:
        wynik["rekomendacja"] = rekomenduj_material(dane["zadanie"])

    if "bilans_momentu" in dane:
        bm = dane["bilans_momentu"]
        wynik["bilans"] = bilans_momentu(
            skladniki=bm.get("skladniki", []),
            temperatura_C=bm.get("temperatura_C", 25.0),
            stale_obciazenie=bm.get("stale_obciazenie", False),
            material=bm.get("material", "PLA"),
        )

    return wynik


def main() -> None:
    ap = argparse.ArgumentParser(description="Analizator fizyki FDM (druk3d v2)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    an = sub.add_parser("analizuj", help="Przelicz plik obciazenia.json")
    an.add_argument("obciazenia", help="Sciezka do pliku obciazenia.json")
    an.add_argument("--out", help="Opcjonalna sciezka wyjsciowa raportu JSON")

    args = ap.parse_args()
    if args.cmd == "analizuj":
        raport = analizuj_projekt(args.obciazenia)
        tekst = json.dumps(raport, ensure_ascii=False, indent=2)
        if args.out:
            out_p = Path(args.out)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(tekst + "\n", encoding="utf-8")
        print(tekst)


if __name__ == "__main__":
    main()
