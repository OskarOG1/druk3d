"""Testy akceptacyjne i regresyjne Etapu 1: scalenie V8 + skrzynia + wydech, kontrakt i BOM."""
import ast
import importlib.util
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from narzedzia import kontrakt, ocena


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# 1. Wspolny kontrakt interfejsy.json i BOM LISTA_CZESCI.md w katalogu glownym
@pytest.mark.unit
@pytest.mark.integration
def test_root_kontrakt_and_bom_valid(repo_root: Path):
    res = kontrakt.sprawdz_projekt(repo_root)
    assert res["ok"] is True, f"Bledy kontraktu: {res['bledy']}"
    assert res["bledy"] == []
    assert res["ostrzezenia"] == []
    assert res["interfejsy"]["ok"] is True
    assert res["interfejsy"]["porty_sprawdzone"] >= 20
    assert res["bom"] is not None
    assert res["bom"]["ok"] is True


# 2. Sparametryzowane luzy w kontrakcie nie moga byc zamrozone ani niespojne z portami
@pytest.mark.unit
def test_parametrized_clearances_not_frozen(repo_root: Path):
    data = json.loads((repo_root / "interfejsy.json").read_text(encoding="utf-8"))
    luzy = data["globalne"]["parametry_luzow"]

    wymagane = {"CLR_P", "CLR_PIN", "PRESS", "CLR_J", "CLR_HEX", "BACKLASH"}
    assert set(luzy.keys()) >= wymagane

    for nazwa in wymagane:
        param = luzy[nazwa]
        assert param["status"] == "do_kalibracji", f"{nazwa} nie moze miec zamrozonego statusu"
        zakres = param["zakres_probek_mm"]
        assert isinstance(zakres, list) and len(zakres) >= 2, f"{nazwa}: zakres_probek_mm za krotki"
        assert param["wartosc_robocza_mm"] in zakres, f"{nazwa}: wartosc_robocza_mm poza zakresem probek"

    clr_hex = luzy["CLR_HEX"]
    assert "wariant_skrzynia_af13_mm" in clr_hex
    assert "zakres_skrzynia_mm" in clr_hex
    assert len(clr_hex["zakres_skrzynia_mm"]) >= 2
    assert clr_hex["wariant_skrzynia_af13_mm"] in clr_hex["zakres_skrzynia_mm"]

    porty_mapa = {p["id"]: p for p in data["porty"]}

    # Regresja 3a/3b/3c: porty o luzach stalych/specjalnych nie moga blednie deklarowac parametru kalibracyjnego
    for fixed_port in ("wal_napedowy_rura_out", "plyta_pompy_walek_in", "korbka_kolek_gniazdo"):
        assert fixed_port in porty_mapa
        assert not porty_mapa[fixed_port].get("parametr_luzu"), (
            f"{fixed_port} ma staly luz i nie powinien miec parametr_luzu"
        )

    assert porty_mapa["sk_piasta_A_hex_out"]["parametr_luzu"] == "CLR_HEX"
    assert porty_mapa["sk_piasta_A_hex_out"]["parametr_wariant"] == "wariant_skrzynia_af13_mm"

    for port in data["porty"]:
        p_name = port.get("parametr_luzu")
        if not p_name:
            continue
        assert p_name in luzy, f"Port '{port['id']}' odwoluje sie do nieznanego parametru '{p_name}'"
        assert port.get("status_luzu") == "do_kalibracji", (
            f"Port '{port['id']}' musi zachowac status_luzu='do_kalibracji'"
        )
        klucz_wartosci = port.get("parametr_wariant", "wartosc_robocza_mm")
        assert klucz_wartosci in luzy[p_name], (
            f"Port '{port['id']}': brak klucza '{klucz_wartosci}' w parametry_luzow['{p_name}']"
        )
        assert port["luz_nominalny"] == pytest.approx(luzy[p_name][klucz_wartosci]), (
            f"Port '{port['id']}': luz_nominalny={port['luz_nominalny']} != {p_name}.{klucz_wartosci}"
        )


# 3. Spojnosc zbiorczego BOM LISTA_CZESCI.md oraz brak duplikatow i czesci wycofanych
@pytest.mark.unit
def test_unified_bom_consistency_and_no_superseded_duplicates(repo_root: Path):
    bom_path = repo_root / "LISTA_CZESCI.md"
    res = kontrakt.waliduj_bom(bom_path)
    assert res["ok"] is True, f"Bledy BOM: {res['bledy']}"
    assert res["bledy"] == []
    assert res["ostrzezenia"] == []

    pozycje = res["pozycje"]
    nazwy = [p["czesc"] for p in pozycje]
    assert len(nazwy) == len(set(n.lower() for n in nazwy)), "Wykryto duplikaty nazw w tabeli BOM"

    wycofane = {"wspornik_pompy", "tuleja_sprzegla", "raczka", "kolek_4x40", "kolek_4x70", "pret_8x238"}
    assert wycofane.isdisjoint(set(nazwy)), f"Wycofane czesci w BOM: {wycofane & set(nazwy)}"

    mapa = {p["czesc"]: p for p in pozycje}
    drukowane_mat = {"PLA", "PETG", "PA12", "TPU-95A"}
    drukowane = [p for p in pozycje if p["material"] in drukowane_mat]
    stal = [p for p in pozycje if p["material"] == "STAL_KOLKI"]

    assert len(drukowane) == 98
    assert sum(p["szt"] for p in drukowane) == 214
    assert len(stal) == 19
    assert sum(p["szt"] for p in stal) == 142

    core_mods = {
        "silnik_korpus",
        "silnik_obudowy",
        "silnik_sprzeglo_dzwon",
        "silnik_osprzet",
        "silnik_chlodzenie_pompa",
        "silnik_korbka",
    }
    osprzet_mods = {
        "silnik_zaplon",
        "silnik_paliwo_olej",
        "silnik_rozrusznik",
        "silnik_wal_napedowy",
        "silnik_lapy",
    }

    core_drukowane = [p for p in drukowane if p["modul"] in core_mods]
    osprzet_drukowane = [p for p in drukowane if p["modul"] in osprzet_mods]
    skrzynia_drukowane = [p for p in drukowane if p["modul"] == "skrzynia_biegow"]
    wydech_drukowane = [p for p in drukowane if p["modul"] == "uklad_wydechowy"]

    assert (len(core_drukowane), sum(p["szt"] for p in core_drukowane)) == (49, 139)
    assert (len(osprzet_drukowane), sum(p["szt"] for p in osprzet_drukowane)) == (18, 34)
    assert (len(skrzynia_drukowane), sum(p["szt"] for p in skrzynia_drukowane)) == (25, 27)
    assert (len(wydech_drukowane), sum(p["szt"] for p in wydech_drukowane)) == (6, 14)

    # Kluczowe czesci ze scalonych galezi + elementy stalowe
    assert mapa["korbka"]["wersja"] == "v1.13" and mapa["korbka"]["szt"] == 1
    assert mapa["plyta_stojaka"]["wersja"] == "v1.13" and mapa["plyta_stojaka"]["szt"] == 1
    assert mapa["waz_dolny"]["wersja"] == "v1.13" and mapa["waz_dolny"]["szt"] == 1
    assert mapa["waz_gorny"]["wersja"] == "v1.13" and mapa["waz_gorny"]["szt"] == 1
    assert mapa["tuleja_wejsciowa"]["wersja"] == "v1.5" and mapa["tuleja_wejsciowa"]["szt"] == 1
    assert mapa["plyta_dzwonu"]["wersja"] == "v1.5" and mapa["plyta_dzwonu"]["szt"] == 1
    assert mapa["sk_pierscien"]["szt"] == 3
    assert mapa["blok_V"]["szt"] == 3 and mapa["blok_V_czolo"]["szt"] == 1
    assert mapa["laczka_podstaw"]["szt"] == 1
    assert mapa["kolektor_zbiorczy_L"]["wersja"] == "wydech v1.4"
    assert mapa["kolektor_zbiorczy_P"]["wersja"] == "wydech v1.4"

    for steel_name in ("kolek_4x120", "pret_8x270", "kolek_4x28"):
        assert steel_name in mapa and mapa[steel_name]["material"] == "STAL_KOLKI"

    for i in range(1, 5):
        assert mapa[f"przewod_{i}"]["szt"] == 2
    assert mapa["lapa_L"]["szt"] == 2
    assert mapa["lapa_P"]["szt"] == 2


# 3b. Regresja Gate 2: wszystkie sciezki STL w sekcji "Probki jednorazowe" LISTA_CZESCI.md istnieja na dysku
@pytest.mark.unit
def test_bom_sample_stl_paths_exist(repo_root: Path):
    bom_txt = (repo_root / "LISTA_CZESCI.md").read_text(encoding="utf-8")
    m = re.search(r"^## Próbki jednorazowe\s*(.*?)(?=^## |\Z)", bom_txt, re.M | re.S)
    assert m, "Brak sekcji '## Próbki jednorazowe' w LISTA_CZESCI.md"
    sekcja = m.group(1)
    sciezki = re.findall(r"`((?:archiwum/)?projekty/[^`]+\.stl)`", sekcja)
    assert len(sciezki) >= 10, f"Zbyt malo sciezek probek w sekcji: {sciezki}"
    for rel in sciezki:
        assert (repo_root / rel).is_file(), f"Brak pliku probki STL wskazanego w LISTA_CZESCI.md: {rel}"


# 4. Regresja D1, D2, D3: zespol.py stosuje mocowanie.patch(en) -> X_GB0=-251.55, a silnik-v110 X_FACE=-391.55
@pytest.mark.unit
def test_zespol_xgbo_patch_and_silnik_v110_xface_alignment(repo_root: Path):
    zespol = _load_module("test_zespol_etap1", repo_root / "projekty" / "silnik-skrzynia" / "model" / "zespol.py")
    m15 = _load_module("test_v15_etap1", repo_root / "projekty" / "silnik-v15" / "model" / "generuj.py")
    m110 = _load_module("test_v110_etap1", repo_root / "projekty" / "silnik-v110" / "model" / "generuj.py")

    assert zespol.en.TUL_L == pytest.approx(47.0)
    assert zespol.en.X_TUL0 == pytest.approx(-243.25)
    assert zespol.en.X_GB0 == pytest.approx(-251.55)
    assert zespol.en.X_GB_END == pytest.approx(-237.55)
    assert zespol.en.X_GB0 == pytest.approx(m15.m12.X_GB0)
    assert f"{zespol.en.X_GB0:.2f}" in zespol.TRANS
    assert m110.X_FACE == pytest.approx(zespol.en.X_GB0 - 140.0)
    assert m110.X_FACE == pytest.approx(-391.55)

    # Regresja D3: komentarze w silnik-v12/model/generuj.py maja poprawne wartosci bazowe (-196.25, -239.25, -247.25)
    v12_src = (repo_root / "projekty" / "silnik-v12" / "model" / "generuj.py").read_text(encoding="utf-8")
    assert "-192,25" not in v12_src
    assert "-235,25" not in v12_src
    assert "-196.25" in v12_src
    assert "-239.25" in v12_src
    assert "-247.25" in v12_src


# 5. Regresja D1, D8, D11, D12: spojnosc stalych miedzy modulami z interfejsy.json i przenosnosc gif_*.py na Windows
@pytest.mark.unit
def test_cross_module_geometry_constants_and_gif_portability(repo_root: Path):
    ifc = json.loads((repo_root / "interfejsy.json").read_text(encoding="utf-8"))
    uklad = ifc["globalne"]["uklad_wspolrzednych"]
    przek = ifc["globalne"]["przekladnie"]
    wyd_geo = ifc["globalne"]["wydech_geometria"]

    m03 = _load_module("test_v03_etap1", repo_root / "archiwum" / "projekty" / "silnik-v03" / "model" / "generuj.py")
    m12 = _load_module("test_v12_etap1", repo_root / "projekty" / "silnik-v12" / "model" / "generuj.py")
    m13 = _load_module("test_v13_etap1", repo_root / "projekty" / "silnik-v13" / "model" / "generuj.py")
    m113 = _load_module("test_v113_etap1", repo_root / "projekty" / "silnik-v113" / "model" / "generuj.py")
    sk = _load_module("test_sk_etap1", repo_root / "projekty" / "silnik-skrzynia" / "model" / "generuj.py")
    wy = _load_module("test_wy_etap1", repo_root / "projekty" / "silnik-wydech" / "model" / "generuj.py")

    # Os walu nad stolem: silnik == skrzynia == interfejsy.json (70.0 mm)
    assert m03.AX_Z - m12.TABLE_Z == pytest.approx(70.0)
    assert sk.AZ == pytest.approx(70.0)
    assert uklad["os_nad_stolem_mm"] == pytest.approx(70.0)

    # D8: kanoniczne wartosci v0.2 / v0.3 zgodne z kodem
    assert m03.m2.CAM_HALF == pytest.approx(przek["rozrzad_v8"]["cam_half_deg"])
    assert m03.m2.PUSH_L == pytest.approx(przek["rozrzad_v8"]["push_l_mm"], abs=0.01)
    assert m03.m2.ROCK_L == pytest.approx(przek["rozrzad_v8"]["rock_l_mm"])
    assert m03.Z_CAM == pytest.approx(przek["rozrzad_v8"]["z_cam_mm"])

    # D11: wydech v1.4 <-> blok_V (BLK_R=23.0) i obrot kolektora v1.3 o 45 st.
    assert wy.BLK_R == pytest.approx(m03.RTOP)
    assert wy.BLK_R == pytest.approx(wyd_geo["blk_r_mm"])
    ex_yc = sum(m13.EX_Y) / 2.0
    ex_zc = sum(m13.EX_Z) / 2.0 - m03.AX_Z
    rot_y = -(ex_yc * math.cos(math.radians(45)) - ex_zc * math.sin(math.radians(45)))
    rot_z = m03.AX_Z + (ex_yc * math.sin(math.radians(45)) + ex_zc * math.cos(math.radians(45)))
    assert abs(wy.M_Y - rot_y) <= 0.02
    assert abs(wy.M_Z - rot_z) <= 0.02
    assert wy.M_Y == pytest.approx(wyd_geo["m_y_mm"], abs=0.02)
    assert wy.M_Z == pytest.approx(wyd_geo["m_z_mm"], abs=0.02)

    # D11: rozlacznosc X wydechu (<= 103.25 mm) vs zmienionych/przesunietych czesci silnik-v113 (> +124 mm)
    assert wy.col_x("L")[1] <= 103.25 + 1e-6
    assert wy.col_x("P")[1] <= 103.25 + 1e-6
    assert m113.m14.PL_X0 >= 155.0
    assert m113.m15.LH_X0 >= 124.0
    assert m113.X_KNOB == pytest.approx(236.0)

    # Korbka v1.13: geometria trzpienia i pozycja galki przy theta=0 (Z = 46 - 22 = 24 mm)
    assert m113.X_KNOB == pytest.approx(uklad["x_korbka_galka_mm"])
    assert 112.5 + m113.g1.HEX_LEN + m113.STEM == pytest.approx(236.0)
    assert m113.ROD_L <= m113.g1.HEX_LEN + m113.STEM - 1.5
    porty = {p["id"]: p for p in ifc["porty"]}
    assert porty["korbka_kolek_gniazdo"]["pozycja"][2] == pytest.approx(m03.AX_Z - m113.g1.ARM)

    # D12: narzedzia z lgxyoa i przenosnosc sciezek tymczasowych Windows (brak "/tmp/")
    for rel in (
        "narzedzia/gif_korbka.py",
        "narzedzia/gif_zespol.py",
        "narzedzia/dostep_korbki.py",
        "projekty/silnik-v113/model/generuj.py",
    ):
        assert (repo_root / rel).exists(), f"Brak scalonego pliku {rel}"

    for gif_rel in ("narzedzia/gif_korbka.py", "narzedzia/gif_zespol.py"):
        src = (repo_root / gif_rel).read_text(encoding="utf-8")
        assert '"/tmp/' not in src and "'/tmp/" not in src, f"{gif_rel} nadal zawiera sztywne /tmp/"
        assert "tempfile.gettempdir()" in src, f"{gif_rel} musi uzywac tempfile.gettempdir()"


# 6. Szczelnosc STL ze scalonych galezi (v1.12, v1.13, skrzynia v0.2, wydech v1.4)
@pytest.mark.geom
@pytest.mark.parametrize(
    "rel_dir",
    [
        "projekty/silnik-v113/wyjscie/stl",
        "projekty/silnik-v112/wyjscie/stl",
        "projekty/silnik-skrzynia/wydania/v0.2-test/stl",
        "projekty/silnik-wydech/wyjscie/stl",
    ],
)
def test_merged_stl_and_v113_wydech_v14_watertight(rel_dir: str, repo_root: Path):
    stl_dir = repo_root / rel_dir
    stls = sorted(stl_dir.glob("*.stl"))
    assert len(stls) > 0, f"Brak STL w {stl_dir}"

    for stl_path in stls:
        an = ocena.analiza(stl_path)
        assert an["szczelny"] is True, f"{rel_dir}/{stl_path.name} nie jest szczelny (zle_krawedzie={an['zle_krawedzie']})"
        assert an["vol"] > 0.0, f"{rel_dir}/{stl_path.name} ma niepoprawna objetosc {an['vol']}"
        assert abs(an["zmin"]) <= 0.05, f"{rel_dir}/{stl_path.name} zmin={an['zmin']} przekracza tolerancje 0.05 mm"


# 7. Weryfikacja 3D przez forma.mjs: brak kolizji interfejsowych v1.13 + skrzynia v0.2 + wydech v1.4
@pytest.mark.integration
def test_v113_skrzynia_wydech_interface_no_overlap_via_forma(repo_root: Path):
    node_bin = shutil.which("node")
    forma_mjs = repo_root / ".narzedzia" / "forma" / "package" / "bin" / "forma.mjs"
    if not node_bin or not forma_mjs.exists():
        pytest.skip("Brak node lub .narzedzia/forma/package/bin/forma.mjs")

    from narzedzia import osprzet

    mod = osprzet.modul("silnik-v113")
    sc = osprzet.scena(mod, 0, 1, 5, mod.DODATKI)
    queries = "\n".join([
        "clearance(tuleja_wejsciowa, sk_sciana_przod)",
        "clearance(plyta_dzwonu, sk_podstawa)",
        "clearance(kolektor_zbiorczy_L, blok_V_m1)",
        "clearance(korbka, kolektor_zbiorczy_P)",
    ])
    proc = subprocess.run(
        [node_bin, str(forma_mjs), "eval", "--strict"],
        input=sc + "\n" + queries,
        text=True,
        capture_output=True,
        timeout=120,
    )
    assert proc.returncode == 0, f"forma.mjs blad: {proc.stderr}\n{proc.stdout[-400:]}"
    out = proc.stdout

    def _dist(a: str, b: str) -> tuple[str, float]:
        m = re.search(rf"clearance\({a}, {b}\): (CLEAR|INTERSECTING).*?min_dist=([-\d.]+)", out)
        assert m, f"Brak wyniku clearance({a}, {b}) w wyjsciu forma:\n{out[-500:]}"
        return m.group(1), float(m.group(2))

    st_tul, d_tul = _dist("tuleja_wejsciowa", "sk_sciana_przod")
    assert st_tul == "CLEAR" and d_tul >= 0.25, f"D1 regresja: tuleja vs sciana_przod = {st_tul} ({d_tul})"

    st_col, d_col = _dist("kolektor_zbiorczy_L", "blok_V_m1")
    assert st_col == "CLEAR" and d_col >= 0.25, f"Opaska wydechu vs blok_V_m1 = {st_col} ({d_col})"

    st_kor, d_kor = _dist("korbka", "kolektor_zbiorczy_P")
    assert st_kor == "CLEAR" and d_kor > 10.0, f"korbka vs kolektor_zbiorczy_P = {st_kor} ({d_kor})"

    # Styk czolowy plyta_dzwonu <-> sk_podstawa na X=-237.55 (brak nachodzenia o 4.3 mm z D1)
    bb = osprzet.bboxy(out)
    assert bb["plyta_dzwonu"][0][0] == pytest.approx(-237.55, abs=0.02)
    assert bb["sk_podstawa"][1][0] == pytest.approx(-237.55, abs=0.02)
    _st_ply, d_ply = _dist("plyta_dzwonu", "sk_podstawa")
    assert d_ply == pytest.approx(0.0, abs=0.01)

    # Regresja Gate 2: wspolrzedne X portow skrzyni w interfejsy.json mieszcza sie w rzeczywistych bboxach 3D obu czesci
    ifc = json.loads((repo_root / "interfejsy.json").read_text(encoding="utf-8"))
    porty = {p["id"]: p for p in ifc["porty"]}

    strict_pairs = [
        ("sk_wal_wejsciowy_lozysko_out", "sk_sciana_przod_lozysko_in", "sk_wal_wejsciowy", "sk_sciana_przod"),
        ("sk_wal_glowny_out", "sk_sciana_tyl_lozysko_in", "sk_wal_glowny", "sk_sciana_tyl"),
        ("sk_piasta_A_hex_out", "sk_tuleja_A_hex_in", "sk_piasta_A", "sk_tuleja_A"),
    ]
    for p_a, p_b, part_a, part_b in strict_pairs:
        xa = porty[p_a]["pozycja"][0]
        xb = porty[p_b]["pozycja"][0]
        assert xa == pytest.approx(xb, abs=0.01)
        assert bb[part_a][0][0] < xa < bb[part_a][1][0], f"{p_a} X={xa} poza bbox {part_a}: {bb[part_a]}"
        assert bb[part_b][0][0] < xb < bb[part_b][1][0], f"{p_b} X={xb} poza bbox {part_b}: {bb[part_b]}"

    # Tuleja wejsciowa styka sie czolem X=-243.25 z walem wejsciowym (wcisk wewnatrz tulei i walu)
    xt = porty["tuleja_wejsciowa_pret_in"]["pozycja"][0]
    xw = porty["sk_wal_wejsciowy_out"]["pozycja"][0]
    assert xt == pytest.approx(xw, abs=0.01)
    assert bb["tuleja_wejsciowa"][0][0] - 0.01 <= xt <= bb["tuleja_wejsciowa"][1][0] + 0.01
    assert bb["sk_wal_wejsciowy"][0][0] < xw < bb["sk_wal_wejsciowy"][1][0]


# 8. Regresja sk_pierscien: ilosc w LISTA_CZESCI.md musi rownac sie liczbie wywolan part_ring() w assembly() skrzyni
@pytest.mark.unit
def test_sk_pierscien_bom_matches_assembly_ring_count(repo_root: Path):
    gen_path = repo_root / "projekty" / "silnik-skrzynia" / "model" / "generuj.py"
    tree = ast.parse(gen_path.read_text(encoding="utf-8"), filename=str(gen_path))
    assembly_fn = next(
        (node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "assembly"),
        None,
    )
    assert assembly_fn is not None, "Brak funkcji assembly() w projekty/silnik-skrzynia/model/generuj.py"

    ring_names: list[str] = []
    for node in ast.walk(assembly_fn):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "part_ring":
            if node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                ring_names.append(node.args[0].value)
            else:
                ring_names.append("pierscien")

    assert len(ring_names) == 3, f"Oczekiwano 3 wywolan part_ring() w assembly(), znaleziono: {ring_names}"
    assert set(ring_names) == {"pierscien_wal_glowny", "pierscien_posr_przod", "pierscien_posr_tyl"}

    bom_res = kontrakt.waliduj_bom(repo_root / "LISTA_CZESCI.md")
    assert bom_res["ok"] is True
    mapa = {p["czesc"]: p for p in bom_res["pozycje"]}
    assert mapa["sk_pierscien"]["szt"] == len(ring_names) == 3


# 9. Regresja D5: kanoniczny STL plyta_dzwonu.stl w silnik-v15 ma dlugosc X=93.55 mm, jest szczelny i lezy na z=0
@pytest.mark.geom
def test_plyta_dzwonu_v15_stl_dimensions_watertight_and_z0(repo_root: Path):
    m15 = _load_module("test_v15_plyta_dzwonu", repo_root / "projekty" / "silnik-v15" / "model" / "generuj.py")
    assert m15.m12.X_GB_END == pytest.approx(-237.55)
    parts = m15.print_parts()
    assert "plyta_dzwonu" in parts, "silnik-v15/model/generuj.py:print_parts() musi generowac plyta_dzwonu"
    assert "box(93.55," in parts["plyta_dzwonu"]

    stl_path = repo_root / "projekty" / "silnik-v15" / "wyjscie" / "stl" / "plyta_dzwonu.stl"
    assert stl_path.is_file(), f"Brak kanonicznego pliku STL: {stl_path}"

    an = ocena.analiza(stl_path)
    assert an["szczelny"] is True, f"plyta_dzwonu.stl nie jest szczelny (zle_krawedzie={an['zle_krawedzie']})"
    assert an["zle_krawedzie"] == 0
    assert an["vol"] > 0.0
    assert abs(an["zmin"]) <= 0.01, f"plyta_dzwonu.stl nie lezy na z=0 (zmin={an['zmin']})"
    assert an["wym"][0] == pytest.approx(93.55, abs=0.1), f"Dlugosc X plyta_dzwonu.stl = {an['wym'][0]} != 93.55 mm"
    assert an["wym"][1] == pytest.approx(90.0, abs=0.1)
    assert an["wym"][2] == pytest.approx(8.0, abs=0.1)

    bom_res = kontrakt.waliduj_bom(repo_root / "LISTA_CZESCI.md")
    mapa = {p["czesc"]: p for p in bom_res["pozycje"]}
    assert mapa["plyta_dzwonu"]["wersja"] == "v1.5"
