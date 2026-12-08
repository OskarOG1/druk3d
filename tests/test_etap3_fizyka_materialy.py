"""Testy regresyjne Etapu 3: fizyka anizotropowa, retencja mechaniczna, mapa materialow i 3D FEA."""
import json
from pathlib import Path

import pytest

from narzedzia import fea, fizyka, kontrakt, ocena

STOL_MM = (350.0, 320.0, 325.0)


# -------------------- @pytest.mark.unit --------------------


@pytest.mark.unit
def test_etap3_korbka_v113_physics_before_vs_after():
    L = 113.5
    F = 40.0
    M = F * L  # 4540 N*mm

    # PRZED: pionowy PLA (os Z), trzpien O9/O4.2 i kompozyt z kolkiem O4
    sec_old = fizyka.przekroj_kolo(9.0, 4.2)
    old_pla_z = fizyka.zginanie(M, sec_old["W_mm3"], sec_old["I_mm4"], L, "PLA", orientacja="Z", sila_N=F)
    old_comp = fizyka.zginanie_kompozyt(M, 9.0, 4.0, L, "PLA", "STAL_KOLKI", orientacja="Z", sila_N=F)

    assert old_pla_z["SF"] < 1.5
    assert old_comp["SF"] < 1.5

    # PO: poziomy PETG (os XY) z zebrem usztywniajacym (efektywny przekroj 28x15 mm) + szyjka z kolkiem O4x120
    sec_new = fizyka.przekroj_prostokat(28.0, 15.0)
    new_petg_xy = fizyka.zginanie(M, sec_new["W_mm3"], sec_new["I_mm4"], L, "PETG", orientacja="XY", sila_N=F)
    new_petg_z = fizyka.zginanie(M, sec_new["W_mm3"], sec_new["I_mm4"], L, "PETG", orientacja="Z", sila_N=F)
    new_neck_comp = fizyka.zginanie_kompozyt(F * 27.5, 11.0, 4.0, 27.5, "PETG", "STAL_KOLKI", orientacja="XY", sila_N=F)

    assert new_petg_xy["SF"] >= 2.0
    assert new_petg_z["SF"] >= 2.0
    assert new_neck_comp["SF"] >= 2.0
    assert new_petg_xy["SF"] > old_pla_z["SF"] * 10.0
    assert new_petg_xy["ugiecie_mm"] < old_pla_z["ugiecie_mm"] / 5.0


@pytest.mark.unit
def test_etap3_widelki_sprzegla_thickened_6mm_petg():
    L = 90.0
    F = 20.0
    M = F * L

    sec_old = fizyka.przekroj_prostokat(18.6, 3.4)
    sec_new = fizyka.przekroj_prostokat(18.6, 6.0)

    old_pla = fizyka.zginanie(M, sec_old["W_mm3"], sec_old["I_mm4"], L, "PLA", orientacja="XY", sila_N=F)
    new_petg = fizyka.zginanie(M, sec_new["W_mm3"], sec_new["I_mm4"], L, "PETG", orientacja="XY", sila_N=F)

    assert old_pla["SF"] < 2.0
    assert new_petg["SF"] >= 2.0
    assert old_pla["ugiecie_mm"] / new_petg["ugiecie_mm"] >= 3.0


@pytest.mark.unit
def test_etap3_rura_walu_thickened_wall_3mm_petg():
    L = 150.0
    M = 1800.0

    sec_old = fizyka.przekroj_kolo(14.0, 10.0)
    sec_new = fizyka.przekroj_kolo(14.0, 8.0)

    # Porownanie geometrii (14/8 vs 14/10) w tym samym materiale i pelne przejscie PLA -> PETG
    old_pla = fizyka.skrecanie(M, sec_old["W_o_mm3"], sec_old["I_o_mm4"], L, "PLA", orientacja="Z")
    old_petg_thin = fizyka.skrecanie(M, sec_old["W_o_mm3"], sec_old["I_o_mm4"], L, "PETG", orientacja="Z")
    new_petg = fizyka.skrecanie(M, sec_new["W_o_mm3"], sec_new["I_o_mm4"], L, "PETG", orientacja="Z")

    assert new_petg["SF"] >= 2.0
    assert new_petg["SF"] > old_pla["SF"]
    assert new_petg["SF"] > old_petg_thin["SF"]
    assert new_petg["kat_deg"] < old_petg_thin["kat_deg"]


@pytest.mark.unit
def test_etap3_creep_and_pressfit_improvement_petg_pa12_vs_pla():
    mats = fizyka.zaladuj_materialy()
    assert mats["PETG"]["pelzanie_1_5"] < mats["PLA"]["pelzanie_1_5"]
    assert mats["PA12"]["pelzanie_1_5"] < mats["PLA"]["pelzanie_1_5"]
    assert mats["PA12"]["tarcie"]["tworzywo_stal"] < mats["PLA"]["tarcie"]["tworzywo_stal"]

    skladniki = [{"typ": "opory", "sila_N": 15.0, "promien_mm": 24.0}]
    b_pla = fizyka.bilans_momentu(skladniki, temperatura_C=30.0, stale_obciazenie=True, material="PLA")
    b_petg = fizyka.bilans_momentu(skladniki, temperatura_C=30.0, stale_obciazenie=True, material="PETG")
    b_pa12 = fizyka.bilans_momentu(skladniki, temperatura_C=30.0, stale_obciazenie=True, material="PA12")

    assert b_pla["ryzyko_pelzania"] == "wysokie"
    assert b_petg["ryzyko_pelzania"] != "wysokie"
    assert b_pa12["ryzyko_pelzania"] != "wysokie"

    g_pla = fizyka.gniazdo_kolka(40.0, 4.0, 8.0, 6.0, "PLA", wcisk_mm=0.05)
    g_petg = fizyka.gniazdo_kolka(40.0, 4.0, 8.0, 6.0, "PETG", wcisk_mm=0.05)
    assert g_pla["ryzyko_pekniecia_kruchego"] is True
    assert g_petg["ryzyko_pekniecia_kruchego"] is False


@pytest.mark.unit
def test_etap3_material_map_bom_and_physics_report(repo_root: Path):
    mats = fizyka.zaladuj_materialy()
    bom_res = kontrakt.waliduj_bom(repo_root / "LISTA_CZESCI.md")
    assert bom_res["ok"] is True
    assert bom_res["bledy"] == []
    assert bom_res["ostrzezenia"] == []

    pozycje = bom_res["pozycje"]
    mapa = {p["czesc"]: p["material"] for p in pozycje}

    # Kazdy material w BOM musi istniec w narzedzia/materialy.json
    for nazwa, mat in mapa.items():
        assert mat in mats, f"Czesc '{nazwa}' ma nieznany material '{mat}'"

    # Zakaz kruchego PLA na czesciach krytycznych (korbka, widelki, zebatki, dzwignie, pasek, rura walu)
    krytyczne_bez_pla = [
        "korbka",
        "widelki_sprzegla",
        "suwak_sprzegla",
        "rura_walu",
        "kolnierz_walu",
        "podpora_walu",
        "dzwignia",
        "krzywka",
        "kolo_rozrzadu",
        "kolo_zamachowe",
        "kolo_pompy",
        "pasek",
        "przewod_1",
        "przewod_2",
        "przewod_3",
        "przewod_4",
        "waz_odpowietrzenia",
        "sk_kolo_1_posr",
        "sk_kolo_1_wal",
        "sk_kolo_wejsciowe",
        "sk_tuleja_A",
        "sk_tuleja_B",
        "sk_widelki_A",
        "sk_widelki_B",
        "sk_widelki_I",
    ]
    for cz in krytyczne_bez_pla:
        assert mapa[cz] != "PLA", f"Czesc krytyczna '{cz}' nie moze byc w kruchym PLA"

    assert mapa["korbka"] == "PETG"
    assert mapa["widelki_sprzegla"] == "PETG"
    assert mapa["rura_walu"] == "PETG"
    assert mapa["dzwignia"] == "PETG"
    assert mapa["krzywka"] == "PA12"
    assert mapa["kolo_rozrzadu"] == "PA12"
    assert mapa["kolo_zamachowe"] == "PA12"
    assert mapa["pasek"] == "TPU-95A"

    # Wszystkie 5 grup materialowych musza byc obecne w BOM
    assert {"PLA", "PETG", "PA12", "TPU-95A", "STAL_KOLKI"} == set(mapa.values())

    # Raport zbiorczy fizyki wyjscie/raporty/etap3_fizyka_materialy.json
    obc_path = repo_root / "obciazenia_zespol.json"
    rap_path = repo_root / "wyjscie" / "raporty" / "etap3_fizyka_materialy.json"
    assert obc_path.is_file(), f"Brak {obc_path}"
    assert rap_path.is_file(), f"Brak {rap_path}"

    raport = json.loads(rap_path.read_text(encoding="utf-8"))
    war = {w["nazwa"]: w for w in raport["warianty"]}
    assert war["korbka_v113_PRZED_PLA_Z"]["SF"] < 1.5
    assert war["korbka_v113_PO_PETG_XY_zebro_nasada"]["SF"] >= 2.0
    assert war["korbka_v113_PO_PETG_Z_zebro_nasada"]["SF"] >= 2.0
    assert war["widelki_sprzegla_PO_PETG_6_0mm"]["SF"] >= 2.0
    assert war["widelki_sprzegla_PRZED_PLA_3_4mm"]["ugiecie_mm"] / war["widelki_sprzegla_PO_PETG_6_0mm"]["ugiecie_mm"] >= 3.0
    assert war["rura_walu_PO_PETG_14_8mm"]["SF"] >= 2.0
    assert war["gniazdo_kolka_PRZED_PLA_wcisk"]["ryzyko_pekniecia_kruchego"] is True
    assert war["gniazdo_kolka_PO_PETG_wcisk"]["ryzyko_pekniecia_kruchego"] is False
    assert raport["rekomendacja"]["material_rekomendowany"] == "PETG"


# -------------------- @pytest.mark.geom --------------------


CZESCI_ETAP3_STL = [
    ("silnik-v113", "korbka", (39.0, 131.5, 15.0)),
    ("silnik-v12", "widelki_sprzegla", (108.0, 18.6, 6.0)),
    ("silnik-v110", "rura_walu", (14.0, 14.0, 150.0)),
    ("silnik-v110", "podpora_walu", (81.0, 40.0, 10.0)),
    ("silnik-v110", "kolnierz_walu", (44.0, 44.0, 14.5)),
    ("silnik-v110", "kolek_walu", (6.0, 6.0, 7.6)),
    ("silnik-v15", "kolo_pompy", (37.0, 37.0, 9.0)),
    ("silnik-v111", "lapa_L", (45.0, 30.0, 24.0)),
    ("silnik-v111", "lapa_P", (45.0, 30.0, 24.0)),
]


@pytest.mark.geom
@pytest.mark.parametrize(
    "projekt,czesc,wym_oczek",
    CZESCI_ETAP3_STL,
    ids=[f"{p}/{c}" for p, c, _ in CZESCI_ETAP3_STL],
)
def test_etap3_modified_stls_watertight_z0_bed_and_overhangs(
    repo_root: Path,
    projekt: str,
    czesc: str,
    wym_oczek: tuple[float, float, float],
):
    stl_path = repo_root / "projekty" / projekt / "wyjscie" / "stl" / f"{czesc}.stl"
    assert stl_path.is_file(), f"Brak STL: {stl_path}"

    an = ocena.analiza(stl_path)
    assert an["szczelny"] is True, f"{projekt}/{czesc}: nieszczelny ({an['zle_krawedzie']} zlych krawedzi)"
    assert an["zle_krawedzie"] == 0
    assert an["vol"] > 0.0
    assert abs(an["zmin"]) <= 0.05, f"{projekt}/{czesc}: zmin={an['zmin']}"
    assert an["nawisy_pasma"]["0-1"] <= 25.0, f"{projekt}/{czesc}: nawis 0-1 st. = {an['nawisy_pasma']['0-1']:.1f} mm2 > 25"

    for axis, val, lim in zip(("X", "Y", "Z"), an["wym"], STOL_MM):
        assert val <= lim + 1e-6, f"{projekt}/{czesc}: {axis}={val:.2f} > stol {lim}"
    for axis, val, exp in zip(("X", "Y", "Z"), an["wym"], wym_oczek):
        assert val == pytest.approx(exp, abs=0.2), f"{projekt}/{czesc}: {axis}={val:.2f} != {exp:.2f}"


# -------------------- @pytest.mark.fea --------------------


@pytest.mark.fea
@pytest.mark.parametrize(
    "czesc,raport_rel,png_rel",
    [
        (
            "korbka",
            "projekty/silnik-v113/wyjscie/raporty/wynik_fea_korbka.json",
            "projekty/silnik-v113/wyjscie/podglad/fea_korbka_v113.png",
        ),
        (
            "widelki_sprzegla",
            "projekty/silnik-v12/wyjscie/raporty/wynik_fea_widelki.json",
            "projekty/silnik-v12/wyjscie/podglad/fea_widelki_sprzegla.png",
        ),
    ],
)
def test_etap3_fea_reports_and_live_run(
    repo_root: Path,
    tmp_path: Path,
    czesc: str,
    raport_rel: str,
    png_rel: str,
):
    rap_path = repo_root / raport_rel
    png_path = repo_root / png_rel
    assert rap_path.is_file(), f"Brak raportu FEA: {rap_path}"
    assert png_path.is_file() and png_path.stat().st_size > 10_000, f"Brak mapy PNG: {png_path}"
    assert png_path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"

    saved = json.loads(rap_path.read_text(encoding="utf-8"))
    assert saved["material"] == "PETG"
    assert saved["os_druku"] == "Z"
    assert saved["zaliczony"] is True
    assert saved["SF_XY"] >= 2.0
    assert saved["SF_Z"] >= 2.0
    assert saved["siatka"]["elementy"] > 1000

    # Ponowne uruchomienie fea.py z obciazenia_zespol.json dla potwierdzenia powtarzalnosci
    cfg = json.loads((repo_root / "obciazenia_zespol.json").read_text(encoding="utf-8"))["fea"][czesc]
    live = fea.uruchom_fea(
        geometria_path=repo_root / cfg["geometria"],
        material=cfg["material"],
        os_druku=cfg["os_druku"],
        warunki_brzegowe=cfg["warunki_brzegowe"],
        rozmiar_siatki_mm=float(cfg["rozmiar_siatki_mm"]),
        backend="skfem",
        out_json=tmp_path / f"live_{czesc}.json",
    )
    assert live["zaliczony"] is True
    assert live["SF_XY"] >= 2.0
    assert live["SF_Z"] >= 2.0
    assert live["max_von_mises_MPa"] == pytest.approx(saved["max_von_mises_MPa"], rel=0.05)
