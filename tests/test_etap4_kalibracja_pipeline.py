"""Testy regresyjne i integracyjne Etapu 4: jedno zrodlo luzow, kalibruj.py i zbiorczy manifest."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from narzedzia import kalibruj, kontrakt


# -------------------- @pytest.mark.unit --------------------


@pytest.mark.unit
def test_zaladuj_luzy_matches_interfejsy_and_fallback(repo_root: Path, tmp_path: Path, monkeypatch):
    ifc = json.loads((repo_root / "interfejsy.json").read_text(encoding="utf-8"))
    pl = ifc["globalne"]["parametry_luzow"]

    luzy = kontrakt.zaladuj_luzy()
    oczekiwane_klucze = {
        "CLR_P",
        "CLR_PIN",
        "PRESS",
        "CLR_J",
        "CLR_HEX",
        "CLR_HEX_SKRZYNIA",
        "BACKLASH",
    }
    assert set(luzy.keys()) == oczekiwane_klucze
    for k, v in luzy.items():
        assert isinstance(v, float), f"Parametr {k} nie jest float: {type(v)}"

    assert luzy["CLR_P"] == pytest.approx(pl["CLR_P"]["wartosc_robocza_mm"])
    assert luzy["CLR_PIN"] == pytest.approx(pl["CLR_PIN"]["wartosc_robocza_mm"])
    assert luzy["PRESS"] == pytest.approx(pl["PRESS"]["wartosc_robocza_mm"])
    assert luzy["CLR_J"] == pytest.approx(pl["CLR_J"]["wartosc_robocza_mm"])
    assert luzy["CLR_HEX"] == pytest.approx(pl["CLR_HEX"]["wartosc_robocza_mm"])
    assert luzy["CLR_HEX_SKRZYNIA"] == pytest.approx(pl["CLR_HEX"]["wariant_skrzynia_af13_mm"])
    assert luzy["BACKLASH"] == pytest.approx(pl["BACKLASH"]["wartosc_robocza_mm"])

    # Fallback przy braku pliku
    brak = tmp_path / "nie_istnieje.json"
    fb = kontrakt.zaladuj_luzy(brak)
    assert fb == kontrakt.DOMYSLNE_LUZY

    # Nadpisanie przez DRUK3D_INTERFEJSY
    kopia = tmp_path / "ifc_env.json"
    ifc_mod = json.loads((repo_root / "interfejsy.json").read_text(encoding="utf-8"))
    ifc_mod["globalne"]["parametry_luzow"]["CLR_P"]["wartosc_robocza_mm"] = 0.37
    ifc_mod["globalne"]["parametry_luzow"]["CLR_HEX"]["wariant_skrzynia_af13_mm"] = 0.52
    kopia.write_text(json.dumps(ifc_mod), encoding="utf-8")
    monkeypatch.setenv("DRUK3D_INTERFEJSY", str(kopia))
    luzy_env = kontrakt.zaladuj_luzy()
    assert luzy_env["CLR_P"] == pytest.approx(0.37)
    assert luzy_env["CLR_HEX_SKRZYNIA"] == pytest.approx(0.52)


@pytest.mark.unit
def test_luzy_propagation_via_env_to_base_generators(repo_root: Path, tmp_path: Path):
    tmp_ifc = tmp_path / "interfejsy_test.json"
    shutil.copy2(repo_root / "interfejsy.json", tmp_ifc)

    wyn = kalibruj.ustaw_luzy(
        tmp_ifc,
        clr_p=0.35,
        clr_pin=0.25,
        press=-0.05,
        clr_j=0.28,
        clr_hex=0.18,
        clr_hex_skrzynia=0.45,
        backlash=0.25,
        drukarka="SubprocessTest",
        data="2026-12-08",
        status="skalibrowany",
    )
    assert wyn["ok"] is True and wyn["zapisano"] is True

    # Uruchomienie w izolowanym subprocess z innego CWD (tmp_path), aby zweryfikowac tez sys.path
    kod = f"""
import importlib.util, json
from pathlib import Path

root = Path({str(repo_root)!r})
def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, root / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

g1 = load("g1_iso", "archiwum/projekty/silnik/model/generuj.py")
g2 = load("g2_iso", "archiwum/projekty/silnik-v02/model/generuj.py")
sk = load("sk_iso", "projekty/silnik-skrzynia/model/generuj.py")

print(json.dumps({{
    "g1": {{
        "CLR_P": g1.CLR_P, "CLR_PIN": g1.CLR_PIN, "PRESS": g1.PRESS,
        "CLR_J": g1.CLR_J, "CLR_HEX": g1.CLR_HEX,
        "hole_press": g1.hole_press, "hole_run": g1.hole_run,
    }},
    "g2": {{
        "BACKLASH": g2.BACKLASH, "YC": g2.YC, "CLR_P": g2.CLR_P,
    }},
    "sk": {{
        "BL": sk.BL, "PRESS": sk.PRESS, "CLR_J": sk.CLR_J,
        "CLR_PIN": sk.CLR_PIN, "CLR_HEX": sk.CLR_HEX,
        "CD": sk.CD, "ZC": sk.ZC, "D1": sk.D1, "D2": sk.D2,
    }},
}}))
"""
    env = dict(os.environ)
    env["DRUK3D_INTERFEJSY"] = str(tmp_ifc)
    proc = subprocess.run(
        [sys.executable, "-c", kod],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, f"Blad ladowania generatorow:\n{proc.stderr}\n{proc.stdout}"
    out = json.loads(proc.stdout.strip().splitlines()[-1])

    assert out["g1"]["CLR_P"] == pytest.approx(0.35)
    assert out["g1"]["CLR_PIN"] == pytest.approx(0.25)
    assert out["g1"]["PRESS"] == pytest.approx(-0.05)
    assert out["g1"]["CLR_J"] == pytest.approx(0.28)
    assert out["g1"]["CLR_HEX"] == pytest.approx(0.18)
    assert out["g1"]["hole_press"] == pytest.approx((4.0 - 0.05) / 2.0)
    assert out["g1"]["hole_run"] == pytest.approx((4.0 + 0.25) / 2.0)

    assert out["g2"]["BACKLASH"] == pytest.approx(0.25)
    assert out["g2"]["YC"] == pytest.approx(36.0 + 0.25)
    assert out["g2"]["CLR_P"] == pytest.approx(0.35)

    assert out["sk"]["BL"] == pytest.approx(0.25)
    assert out["sk"]["PRESS"] == pytest.approx(-0.05)
    assert out["sk"]["CLR_J"] == pytest.approx(0.28)
    assert out["sk"]["CLR_PIN"] == pytest.approx(0.25)
    assert out["sk"]["CLR_HEX"] == pytest.approx(0.45)
    assert out["sk"]["CD"] == pytest.approx(36.25)
    assert out["sk"]["ZC"] == pytest.approx(33.75)
    assert out["sk"]["D1"] == pytest.approx(29.5)
    assert out["sk"]["D2"] == pytest.approx(24.25)


@pytest.mark.unit
def test_kalibruj_ustaw_dry_run_sync_and_validation_guard(repo_root: Path, tmp_path: Path):
    tmp_ifc = tmp_path / "interfejsy.json"
    shutil.copy2(repo_root / "interfejsy.json", tmp_ifc)
    przed = tmp_ifc.read_text(encoding="utf-8")

    # 1. --dry-run nie moze zapisac nic na dysk
    res_dry = kalibruj.ustaw_luzy(
        tmp_ifc,
        clr_p=0.35,
        press=-0.05,
        backlash=0.25,
        drukarka="DryPrinter",
        data="2026-12-08",
        dry_run=True,
    )
    assert res_dry["ok"] is True
    assert res_dry["zapisano"] is False
    assert len(res_dry["zmiany"]) > 10
    assert tmp_ifc.read_text(encoding="utf-8") == przed

    # 2. Pelna aktualizacja + synchronizacja tolerancji, przekladni i wszystkich portow
    res_set = kalibruj.ustaw_luzy(
        tmp_ifc,
        clr_p=0.35,
        clr_pin=0.28,
        press=-0.05,
        clr_j=0.26,
        clr_hex=0.18,
        clr_hex_skrzynia=0.45,
        backlash=0.25,
        drukarka="Prusa XL",
        data="2026-12-08",
        status="skalibrowany",
        dry_run=False,
    )
    assert res_set["ok"] is True
    assert res_set["zapisano"] is True

    wal = kontrakt.waliduj_interfejsy(tmp_ifc)
    assert wal["ok"] is True
    assert wal["bledy"] == []

    po = json.loads(tmp_ifc.read_text(encoding="utf-8"))
    pl = po["globalne"]["parametry_luzow"]
    assert pl["CLR_P"]["wartosc_robocza_mm"] == pytest.approx(0.35)
    assert pl["CLR_HEX"]["wariant_skrzynia_af13_mm"] == pytest.approx(0.45)
    assert pl["BACKLASH"]["status"] == "skalibrowany"
    assert pl["BACKLASH"]["drukarka"] == "Prusa XL"
    assert pl["BACKLASH"]["data_kalibracji"] == "2026-12-08"

    tol = po["globalne"]["tolerancje_bazowe_mm"]
    assert tol["wcisk_kolka"] == pytest.approx(-0.05)
    assert tol["luz_obrotowy"] == pytest.approx(0.26)
    assert tol["luz_szesciokat"] == pytest.approx(0.18)

    przek = po["globalne"]["przekladnie"]
    assert przek["rozrzad_v8"]["rozstaw_osi_mm"] == pytest.approx(49.75)
    assert przek["rozrzad_v8"]["z_cam_mm"] == pytest.approx(95.75)
    assert przek["skrzynia_glowna"]["rozstaw_osi_mm"] == pytest.approx(36.25)
    assert przek["skrzynia_glowna"]["zc_nad_stolem_mm"] == pytest.approx(33.75)
    assert przek["skrzynia_glowna"]["zc_swiat_mm"] == pytest.approx(9.75)
    assert przek["skrzynia_wsteczny"]["d1_mm"] == pytest.approx(29.5)
    assert przek["skrzynia_wsteczny"]["d2_mm"] == pytest.approx(24.25)

    porty = {p["id"]: p for p in po["porty"]}
    assert porty["korpus_hex_korbka_out"]["luz_nominalny"] == pytest.approx(0.18)
    assert porty["korpus_hex_korbka_out"]["status_luzu"] == "skalibrowany"
    assert porty["sk_piasta_A_hex_out"]["luz_nominalny"] == pytest.approx(0.45)
    assert porty["sk_tuleja_A_hex_in"]["luz_nominalny"] == pytest.approx(0.45)
    assert porty["sk_tuleja_A_hex_in"]["status_luzu"] == "skalibrowany"
    assert porty["zamach_kolki_out"]["luz_nominalny"] == pytest.approx(-0.05)
    assert porty["blok_cylinder_tlok_out"]["luz_nominalny"] == pytest.approx(0.35)
    assert porty["korbowod_sworzen_in"]["luz_nominalny"] == pytest.approx(0.28)
    # Port bez parametr_luzu nietkniety
    assert porty["wal_napedowy_rura_out"]["luz_nominalny"] == pytest.approx(1.2)

    # 3. Ochrona przed niepoprawnym pasowaniem (PRESS > 0.05 lamie kontrakt wcisku) -> brak zapisu
    stan_przed_bledem = tmp_ifc.read_text(encoding="utf-8")
    res_bad = kalibruj.ustaw_luzy(tmp_ifc, press=0.20)
    assert res_bad["ok"] is False
    assert res_bad["zapisano"] is False
    assert len(res_bad["walidacja"]["bledy"]) > 0
    assert tmp_ifc.read_text(encoding="utf-8") == stan_przed_bledem


@pytest.mark.unit
def test_kalibruj_pokaz_and_root_interfejsy_untouched(repo_root: Path):
    txt = kalibruj.pokaz_luzy(repo_root / "interfejsy.json")
    for token in ("CLR_P", "CLR_PIN", "PRESS", "CLR_J", "CLR_HEX", "CLR_HEX (AF13)", "BACKLASH", "do_kalibracji"):
        assert token in txt

    ifc = json.loads((repo_root / "interfejsy.json").read_text(encoding="utf-8"))
    for k in ("CLR_P", "CLR_PIN", "PRESS", "CLR_J", "CLR_HEX", "BACKLASH"):
        assert ifc["globalne"]["parametry_luzow"][k]["status"] == "do_kalibracji"


@pytest.mark.unit
def test_manifest_consistency_with_bom_and_disk_stls(repo_root: Path):
    man_path = repo_root / "wyjscie" / "manifest.json"
    assert man_path.is_file(), "Brak wyjscie/manifest.json"

    manifest = json.loads(man_path.read_text(encoding="utf-8"))
    bom = kontrakt.waliduj_bom(repo_root / "LISTA_CZESCI.md")
    mats = json.loads((repo_root / "narzedzia" / "materialy.json").read_text(encoding="utf-8"))
    assert bom["ok"] is True

    czesci = manifest["czesci"]
    drukowane = [c for c in czesci if not c.get("kupna")]
    kupne = [c for c in czesci if c.get("kupna")]

    assert len(drukowane) == 98
    assert sum(c["ilosc"] for c in drukowane) == 214
    assert len(kupne) == 19
    assert sum(c["ilosc"] for c in kupne) == 142

    bom_mapa = {p["czesc"]: p for p in bom["pozycje"]}
    man_mapa = {c["nazwa"]: c for c in czesci}
    assert set(man_mapa.keys()) == set(bom_mapa.keys())

    for nazwa, bp in bom_mapa.items():
        mc = man_mapa[nazwa]
        assert mc["ilosc"] == bp["szt"], f"Niezgodna ilosc dla {nazwa}"
        assert mc["material"] == bp["material"], f"Niezgodny material dla {nazwa}"
        assert mc["material"] in mats, f"Nieznany material {mc['material']} dla {nazwa}"
        if bp["material"] == "STAL_KOLKI":
            assert mc["kupna"] is True
        else:
            assert mc["kupna"] is False
            assert mc["stl"], f"Brak sciezki STL dla {nazwa}"
            stl_abs = repo_root / mc["stl"]
            assert stl_abs.is_file(), f"Plik STL nie istnieje na dysku: {mc['stl']}"
            assert mc["szczelny"] is True, f"STL nieszczelny: {nazwa}"
            assert mc["objetosc_szt_cm3"] > 0.0

    # Kanoniczne mapowania kluczowych czesci
    assert man_mapa["korbka"]["stl"] == "projekty/silnik-v113/wyjscie/stl/korbka.stl"
    assert man_mapa["plyta_dzwonu"]["stl"] == "projekty/silnik-v15/wyjscie/stl/plyta_dzwonu.stl"
    assert man_mapa["tuleja_wejsciowa"]["stl"] == "projekty/silnik-v15/wyjscie/stl/tuleja_wejsciowa.stl"
    assert man_mapa["sk_kolo_wejsciowe"]["stl"] == "projekty/silnik-skrzynia/wyjscie/stl/kolo_wejsciowe.stl"
    assert man_mapa["tlumik"]["stl"] == "projekty/silnik-wydech/wyjscie/stl/tlumik.stl"


# -------------------- @pytest.mark.integration --------------------


@pytest.mark.integration
def test_kalibruj_buduj_cli_to_tmp_path(repo_root: Path, tmp_path: Path):
    out_man = tmp_path / "manifest.json"
    out_rap = tmp_path / "etap4_ocena_zespol.md"
    out_png = tmp_path / "etap4_podsumowanie_materialow.png"

    proc = subprocess.run(
        [
            sys.executable,
            str(repo_root / "narzedzia" / "kalibruj.py"),
            "buduj",
            "--out-manifest",
            str(out_man),
            "--out-raport",
            str(out_rap),
            "--out-png",
            str(out_png),
        ],
        cwd=repo_root,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, f"kalibruj.py buduj nie powiodl sie:\n{proc.stderr}\n{proc.stdout}"
    assert out_man.is_file()
    assert out_rap.is_file()
    assert out_png.is_file()

    man = json.loads(out_man.read_text(encoding="utf-8"))
    assert man["podsumowanie"]["lacznie"]["drukowane_pozycje"] == 98
    assert man["podsumowanie"]["lacznie"]["sztuki"] == 214
    assert man["podsumowanie"]["lacznie"]["kupne_pozycje"] == 19
    assert man["podsumowanie"]["lacznie"]["kupne_sztuki"] == 142

    rap = out_rap.read_text(encoding="utf-8")
    for mat in ("PLA", "PETG", "PA12", "TPU-95A", "STAL_KOLKI"):
        assert mat in rap, f"Raport nie zawiera materialu {mat}"
    assert "kalibruj.py ustaw" in rap

    png_bytes = out_png.read_bytes()
    assert len(png_bytes) > 10_000
    assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n"


@pytest.mark.integration
def test_etap4_repo_artifacts_present_and_complete(repo_root: Path):
    man_p = repo_root / "wyjscie" / "manifest.json"
    rap_p = repo_root / "wyjscie" / "raporty" / "etap4_ocena_zespol.md"
    png_p = repo_root / "wyjscie" / "podglad" / "etap4_podsumowanie_materialow.png"

    for p in (man_p, rap_p, png_p):
        assert p.is_file() and p.stat().st_size > 0, f"Brak lub pusty artefakt Etapu 4: {p}"

    assert png_p.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"

    rap = rap_p.read_text(encoding="utf-8")
    for token in ("PLA", "PETG", "PA12", "TPU-95A", "98", "214", "kalibruj.py ustaw"):
        assert token in rap

    res = kontrakt.sprawdz_projekt(repo_root)
    assert res["ok"] is True, f"Bledy sprawdz_projekt: {res['bledy']}"
    assert res["bledy"] == []
