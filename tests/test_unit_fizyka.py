"""Testy jednostkowe dla narzedzia/materialy.json oraz narzedzia/fizyka.py."""
import json
import math
from pathlib import Path

import pytest

from narzedzia import fizyka

EXPECTED_MATERIALS = {
    "PLA",
    "PLA+",
    "PETG",
    "PETG-CF",
    "ASA",
    "PA12",
    "PA12-CF",
    "TPU-95A",
    "STAL_KOLKI",
}

REQUIRED_MATERIAL_KEYS = {
    "nazwa",
    "typ",
    "gestosc_g_cm3",
    "cena_zl_kg",
    "E_xy_MPa",
    "E_z_MPa",
    "nu",
    "sigma_xy_MPa",
    "sigma_z_MPa",
    "tau_z_MPa",
    "wydluzenie_zer_pct",
    "kruchy",
    "pelzanie_1_5",
    "tarcie",
    "hdt_C",
    "korekta_luzu_mm",
}


@pytest.mark.unit
def test_materialy_schema_and_anisotropy():
    mats = fizyka.zaladuj_materialy()
    assert set(mats.keys()) == EXPECTED_MATERIALS

    for name, entry in mats.items():
        assert REQUIRED_MATERIAL_KEYS.issubset(entry.keys()), f"Brak kluczy w {name}"
        assert "tworzywo_tworzywo" in entry["tarcie"]
        assert "tworzywo_stal" in entry["tarcie"]
        if entry["typ"] != "metal":
            assert entry["sigma_z_MPa"] < entry["sigma_xy_MPa"], (
                f"{name}: oczekiwano sigma_z_MPa < sigma_xy_MPa"
            )

    pla = mats["PLA"]
    assert pla["sigma_xy_MPa"] == pytest.approx(55.0)
    assert pla["sigma_z_MPa"] == pytest.approx(22.0)
    assert pla["kruchy"] is True
    assert pla["wydluzenie_zer_pct"] == pytest.approx(3.0)
    assert pla["pelzanie_1_5"] == 4
    assert pla["hdt_C"] == pytest.approx(52.0)

    petg = mats["PETG"]
    assert petg["sigma_xy_MPa"] == pytest.approx(48.0)
    assert petg["sigma_z_MPa"] == pytest.approx(30.0)
    assert petg["kruchy"] is False
    assert petg["wydluzenie_zer_pct"] == pytest.approx(15.0)
    assert petg["pelzanie_1_5"] == 2
    assert petg["hdt_C"] == pytest.approx(70.0)

    stal = mats["STAL_KOLKI"]
    assert stal["typ"] == "metal"
    assert stal["gestosc_g_cm3"] == pytest.approx(7.85)
    assert stal["E_xy_MPa"] == pytest.approx(210000.0)
    assert stal["E_z_MPa"] == pytest.approx(210000.0)
    assert stal["sigma_xy_MPa"] == pytest.approx(500.0)
    assert stal["sigma_z_MPa"] == pytest.approx(500.0)
    assert stal["tau_z_MPa"] == pytest.approx(290.0)
    assert stal["kruchy"] is False
    assert stal["pelzanie_1_5"] == 1


@pytest.mark.unit
def test_przekroje_and_validation():
    k = fizyka.przekroj_kolo(10.0, d_wew_mm=4.0)
    assert k["A_mm2"] == pytest.approx(math.pi / 4.0 * (100.0 - 16.0))
    assert k["I_mm4"] == pytest.approx(math.pi / 64.0 * (10.0**4 - 4.0**4))
    assert k["W_mm3"] == pytest.approx(k["I_mm4"] / 5.0)
    assert k["I_o_mm4"] == pytest.approx(2.0 * k["I_mm4"])
    assert k["W_o_mm3"] == pytest.approx(2.0 * k["W_mm3"])
    assert k["W_mm3"] == pytest.approx(95.66, abs=0.05)

    r = fizyka.przekroj_prostokat(8.0, 12.0)
    assert r["A_mm2"] == pytest.approx(96.0)
    assert r["I_mm4"] == pytest.approx(8.0 * 12.0**3 / 12.0)
    assert r["W_mm3"] == pytest.approx(8.0 * 12.0**2 / 6.0)

    with pytest.raises(ValueError):
        fizyka.przekroj_kolo(0.0)
    with pytest.raises(ValueError):
        fizyka.przekroj_kolo(-5.0)
    with pytest.raises(ValueError):
        fizyka.przekroj_kolo(10.0, d_wew_mm=-0.1)
    with pytest.raises(ValueError):
        fizyka.przekroj_kolo(10.0, d_wew_mm=10.0)
    with pytest.raises(ValueError):
        fizyka.przekroj_prostokat(0.0, 10.0)
    with pytest.raises(ValueError):
        fizyka.przekroj_prostokat(10.0, -1.0)


@pytest.mark.unit
def test_zginanie_anisotropy_and_crank_case():
    sec = fizyka.przekroj_kolo(10.0, d_wew_mm=4.0)
    pla_z = fizyka.zginanie(1800.0, sec["W_mm3"], sec["I_mm4"], 45.0, "PLA", orientacja="Z", sila_N=40.0)
    pla_xy = fizyka.zginanie(1800.0, sec["W_mm3"], sec["I_mm4"], 45.0, "PLA", orientacja="XY", sila_N=40.0)
    petg_xy = fizyka.zginanie(1800.0, sec["W_mm3"], sec["I_mm4"], 45.0, "PETG", orientacja="XY", sila_N=40.0)

    assert pla_z["SF"] < pla_xy["SF"]
    assert pla_z["SF"] < 1.5
    assert petg_xy["SF"] >= 2.0
    assert any("pulapka_osi_Z" in w for w in pla_z["ostrzezenia"])
    assert not any("pulapka_osi_Z" in w for w in pla_xy["ostrzezenia"])

    # Zginanie czystym momentem (bez sila_N) i moment zerowy
    pure = fizyka.zginanie(1800.0, sec["W_mm3"], sec["I_mm4"], 45.0, "PETG", orientacja="XY")
    mats = fizyka.zaladuj_materialy()
    expected_deflect = (1800.0 * 45.0**2) / (2.0 * mats["PETG"]["E_xy_MPa"] * sec["I_mm4"])
    assert pure["ugiecie_mm"] == pytest.approx(expected_deflect)

    zero_m = fizyka.zginanie(0.0, sec["W_mm3"], sec["I_mm4"], 45.0, "PETG", orientacja="XY")
    assert math.isinf(zero_m["SF"])

    # Stal bez ostrzezenia pulapka_osi_Z
    stal_z = fizyka.zginanie(1800.0, sec["W_mm3"], sec["I_mm4"], 45.0, mats["STAL_KOLKI"], orientacja="Z")
    assert not any("pulapka_osi_Z" in w for w in stal_z["ostrzezenia"])

    with pytest.raises(ValueError):
        fizyka.zginanie(100.0, 0.0, 10.0, 10.0, "PLA")
    with pytest.raises(ValueError):
        fizyka.zginanie(100.0, 10.0, 0.0, 10.0, "PLA")
    with pytest.raises(ValueError):
        fizyka.zginanie(100.0, 10.0, 10.0, -5.0, "PLA")


@pytest.mark.unit
def test_zginanie_kompozyt_petg_with_steel_pin():
    res_xy = fizyka.zginanie_kompozyt(
        moment_Nmm=1800.0,
        d_zew_mm=10.0,
        d_wew_mm=4.0,
        L_mm=45.0,
        mat_zew="PETG",
        mat_wew="STAL_KOLKI",
        orientacja="XY",
        sila_N=40.0,
    )
    res_z = fizyka.zginanie_kompozyt(
        moment_Nmm=1800.0,
        d_zew_mm=10.0,
        d_wew_mm=4.0,
        L_mm=45.0,
        mat_zew="PETG",
        mat_wew="STAL_KOLKI",
        orientacja="Z",
        sila_N=40.0,
    )

    assert res_xy["SF"] == pytest.approx(min(res_xy["SF_zew"], res_xy["SF_wew"]))
    assert res_xy["SF_zew"] > 9.0
    assert res_xy["SF_wew"] > 2.4
    assert res_xy["SF"] >= 2.0
    assert res_z["SF"] >= 2.0
    assert res_z["SF_zew"] < res_xy["SF_zew"]
    assert res_xy["ugiecie_mm"] > 0.0

    # Sprawdzenie wersji bez sila_N (czysty moment)
    res_m = fizyka.zginanie_kompozyt(
        moment_Nmm=1800.0,
        d_zew_mm=10.0,
        d_wew_mm=4.0,
        L_mm=45.0,
        mat_zew="PETG",
        mat_wew="STAL_KOLKI",
        orientacja="XY",
    )
    assert res_m["ugiecie_mm"] > 0.0

    with pytest.raises(ValueError):
        fizyka.zginanie_kompozyt(100.0, 0.0, 0.0, 10.0, "PETG", "STAL_KOLKI")
    with pytest.raises(ValueError):
        fizyka.zginanie_kompozyt(100.0, 10.0, 10.0, 10.0, "PETG", "STAL_KOLKI")
    with pytest.raises(ValueError):
        fizyka.zginanie_kompozyt(100.0, 10.0, -1.0, 10.0, "PETG", "STAL_KOLKI")
    with pytest.raises(ValueError):
        fizyka.zginanie_kompozyt(100.0, 10.0, 4.0, 0.0, "PETG", "STAL_KOLKI")


@pytest.mark.unit
def test_skrecanie_anisotropy_and_guards():
    sec = fizyka.przekroj_kolo(12.0)
    t_xy = fizyka.skrecanie(1500.0, sec["W_o_mm3"], sec["I_o_mm4"], 40.0, "PETG", orientacja="XY")
    t_z = fizyka.skrecanie(1500.0, sec["W_o_mm3"], sec["I_o_mm4"], 40.0, "PETG", orientacja="Z")

    assert t_xy["tau_MPa"] > 0.0
    assert t_xy["kat_deg"] > 0.0
    assert t_z["SF"] < t_xy["SF"]

    with pytest.raises(ValueError):
        fizyka.skrecanie(100.0, 0.0, 10.0, 10.0, "PETG")
    with pytest.raises(ValueError):
        fizyka.skrecanie(100.0, 10.0, 0.0, 10.0, "PETG")
    with pytest.raises(ValueError):
        fizyka.skrecanie(100.0, 10.0, 10.0, 0.0, "PETG")


@pytest.mark.unit
def test_gniazdo_kolka_bearing_tearout_and_brittle_pressfit():
    pla_press = fizyka.gniazdo_kolka(
        sila_N=120.0,
        d_mm=4.0,
        t_mm=8.0,
        e_mm=6.0,
        material="PLA",
        wcisk_mm=0.1,
        orientacja="XY",
    )
    assert pla_press["ryzyko_pekniecia_kruchego"] is True
    assert pla_press["SF"] == pytest.approx(min(pla_press["SF_docisk"], pla_press["SF_scinanie"]))
    assert len(pla_press["ostrzezenia"]) >= 1

    petg_press = fizyka.gniazdo_kolka(
        sila_N=120.0,
        d_mm=4.0,
        t_mm=8.0,
        e_mm=6.0,
        material="PETG",
        wcisk_mm=0.1,
        orientacja="XY",
    )
    assert petg_press["ryzyko_pekniecia_kruchego"] is False

    pla_clearance = fizyka.gniazdo_kolka(
        sila_N=120.0,
        d_mm=4.0,
        t_mm=8.0,
        e_mm=6.0,
        material="PLA",
        wcisk_mm=0.0,
        orientacja="Z",
    )
    assert pla_clearance["ryzyko_pekniecia_kruchego"] is False
    assert pla_clearance["SF"] < pla_press["SF"]

    # e_mm <= 0.5 * d_mm musi rzucac ValueError
    with pytest.raises(ValueError):
        fizyka.gniazdo_kolka(100.0, 4.0, 8.0, 2.0, "PETG")
    with pytest.raises(ValueError):
        fizyka.gniazdo_kolka(100.0, 4.0, 8.0, 1.5, "PETG")
    with pytest.raises(ValueError):
        fizyka.gniazdo_kolka(100.0, 0.0, 8.0, 6.0, "PETG")
    with pytest.raises(ValueError):
        fizyka.gniazdo_kolka(100.0, 4.0, 0.0, 6.0, "PETG")


@pytest.mark.unit
def test_zeby_lewisa_and_zatrzask():
    gear_xy = fizyka.zeby_lewisa(
        moment_Nmm=2000.0,
        r_podzialowy_mm=20.0,
        modul_m_mm=2.0,
        szerokosc_b_mm=10.0,
        Y_lewis=0.32,
        material="PETG",
        orientacja="XY",
    )
    gear_z = fizyka.zeby_lewisa(
        moment_Nmm=2000.0,
        r_podzialowy_mm=20.0,
        modul_m_mm=2.0,
        szerokosc_b_mm=10.0,
        Y_lewis=0.32,
        material="PETG",
        orientacja="Z",
    )
    assert gear_xy["F_t_N"] == pytest.approx(100.0)
    assert gear_xy["sigma_MPa"] == pytest.approx(100.0 / (10.0 * 2.0 * 0.32))
    assert gear_z["SF"] < gear_xy["SF"]

    with pytest.raises(ValueError):
        fizyka.zeby_lewisa(1000.0, 0.0, 2.0, 10.0, 0.3, "PETG")
    with pytest.raises(ValueError):
        fizyka.zeby_lewisa(1000.0, 20.0, 0.0, 10.0, 0.3, "PETG")
    with pytest.raises(ValueError):
        fizyka.zeby_lewisa(1000.0, 20.0, 2.0, 0.0, 0.3, "PETG")
    with pytest.raises(ValueError):
        fizyka.zeby_lewisa(1000.0, 20.0, 2.0, 10.0, 0.0, "PETG")

    snap_ok = fizyka.zatrzask(1.2, 1.5, 20.0, "PETG")
    assert snap_ok["eps_dop_pct"] == pytest.approx(0.5 * 15.0)
    assert snap_ok["SF"] > 1.0

    snap_short_pla = fizyka.zatrzask(1.2, 2.5, 15.0, "PLA")
    assert len(snap_short_pla["ostrzezenia"]) >= 1

    with pytest.raises(ValueError):
        fizyka.zatrzask(1.0, 0.0, 15.0, "PETG")
    with pytest.raises(ValueError):
        fizyka.zatrzask(1.0, 1.5, 0.0, "PETG")


@pytest.mark.unit
def test_bilans_momentu_and_creep():
    skladniki = [
        {"typ": "tarcie", "sila_N": 50.0, "promien_mm": 10.0, "mu": 0.25},
        {"typ": "sprezyna", "sila_N": 20.0, "promien_mm": 15.0, "sprawnosc": 0.9},
        {"typ": "opory", "moment_Nmm": 120.0},
    ]
    pla_hot = fizyka.bilans_momentu(skladniki, temperatura_C=45.0, stale_obciazenie=True, material="PLA")
    asa_hot = fizyka.bilans_momentu(skladniki, temperatura_C=45.0, stale_obciazenie=True, material="ASA")

    assert pla_hot["moment_calkowity_Nmm"] > 0.0
    assert pla_hot["ok_termicznie"] is False
    assert pla_hot["ryzyko_pelzania"] == "wysokie"
    assert asa_hot["ok_termicznie"] is True

    with pytest.raises(ValueError):
        fizyka.bilans_momentu([{"typ": "opory", "moment_Nmm": 100, "sprawnosc": 0}])


@pytest.mark.unit
def test_rekomenduj_material_and_analizuj_projekt(tmp_path: Path):
    sec = fizyka.przekroj_kolo(10.0, d_wew_mm=4.0)
    # Ekstremalne obciazenie -> wymusza wkladke stalowa i FEA
    high_task = {
        "moment_Nmm": 3500.0,
        "sila_N": 80.0,
        "W_mm3": sec["W_mm3"],
        "I_mm4": sec["I_mm4"],
        "L_mm": 45.0,
        "wcisk": 0.0,
        "temp_C": 25.0,
        "stale_obciazenie": False,
        "orientacje": ["Z", "XY"],
    }
    rec_high = fizyka.rekomenduj_material(high_task)
    assert rec_high["wymaga_wkladki_stalowej"] is True
    assert rec_high["wymaga_fea"] is True
    assert len(rec_high["kandydaci"]) >= 5
    assert rec_high["material_rekomendowany"] in EXPECTED_MATERIALS

    # Lekkie obciazenie, ale krytyczny_geometrycznie -> bez wkladki, lecz z FEA
    light_crit = {
        "moment_Nmm": 200.0,
        "sila_N": 5.0,
        "W_mm3": sec["W_mm3"],
        "I_mm4": sec["I_mm4"],
        "L_mm": 40.0,
        "wcisk": 0.0,
        "temp_C": 25.0,
        "stale_obciazenie": False,
        "orientacje": ["XY", "Z"],
        "krytyczny_geometrycznie": True,
    }
    rec_light = fizyka.rekomenduj_material(light_crit)
    assert rec_light["wymaga_wkladki_stalowej"] is False
    assert rec_light["wymaga_fea"] is True

    with pytest.raises(ValueError):
        fizyka.rekomenduj_material({"moment_Nmm": 100, "d_mm": 10, "L_mm": 10, "orientacje": []})

    # analizuj_projekt na syntetycznym obciazenia.json (klucz "warianty")
    obc = {
        "projekt": "test-korbka",
        "warianty": [
            {
                "nazwa": "PLA pionowo (Z)",
                "typ": "zginanie",
                "moment_Nmm": 1800.0,
                "sila_N": 40.0,
                "W_mm3": sec["W_mm3"],
                "I_mm4": sec["I_mm4"],
                "L_mm": 45.0,
                "material": "PLA",
                "orientacja": "Z",
            },
            {
                "nazwa": "PETG poziomo (XY)",
                "typ": "zginanie",
                "moment_Nmm": 1800.0,
                "sila_N": 40.0,
                "W_mm3": sec["W_mm3"],
                "I_mm4": sec["I_mm4"],
                "L_mm": 45.0,
                "material": "PETG",
                "orientacja": "XY",
            },
        ],
    }
    obc_file = tmp_path / "obciazenia.json"
    obc_file.write_text(json.dumps(obc), encoding="utf-8")
    rap = fizyka.analizuj_projekt(obc_file)
    assert isinstance(rap, dict)
    assert len(rap["warianty"]) == 2
    assert rap["warianty"][0]["material"] == "PLA"
    assert rap["warianty"][0]["SF"] < 1.5
    assert rap["warianty"][1]["material"] == "PETG"
    assert rap["warianty"][1]["SF"] >= 2.0
