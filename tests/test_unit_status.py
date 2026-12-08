"""Testy jednostkowe dla narzedzia/status.py (v2 7-etapowy + zgodnosc wsteczna v1)."""
import shutil
import sys
from pathlib import Path

import pytest

from narzedzia import status


@pytest.fixture
def patched_status_root(tmp_path: Path, monkeypatch):
    """Przekierowuje status.plik() na tmp_path/projekty/<projekt>/status.md."""
    def _plik(projekt: str) -> Path:
        return tmp_path / "projekty" / projekt / "status.md"

    monkeypatch.setattr(status, "plik", _plik)
    return tmp_path


def _run_cli(monkeypatch, *args: str):
    monkeypatch.setattr(sys, "argv", ["status.py", *args])
    status.main()


@pytest.mark.unit
def test_v2_seven_stage_workflow_and_invalidation(patched_status_root: Path, monkeypatch, capsys):
    assert status.KROKI_V2 == [
        "opis",
        "architektura",
        "material_fizyka",
        "model",
        "polaczenia",
        "weryfikacja",
        "ocena_wydanie",
    ]
    assert status.KROKI_V1 == ["opis", "model", "polaczenia", "ocena", "wydanie"]

    proj = "nowy-v2"
    # Nowy projekt domyslnie startuje w v2
    _run_cli(monkeypatch, "pokaz", proj)
    out = capsys.readouterr().out
    for krok in status.KROKI_V2:
        assert krok in out

    # Kroki 1-6 przechodza na "gotowy" bez zatwierdzania
    for krok in status.KROKI_V2[:-1]:
        _run_cli(monkeypatch, "ustaw", proj, krok, "gotowy")
        capsys.readouterr()

    # "do zatwierdzenia" jest niedozwolone na wczesniejszych krokach
    with pytest.raises(SystemExit):
        _run_cli(monkeypatch, "ustaw", proj, "model", "do zatwierdzenia")

    # Krok 7 (ocena_wydanie): "do zatwierdzenia" -> "zatwierdzony" przez Og
    _run_cli(monkeypatch, "ustaw", proj, "ocena_wydanie", "do zatwierdzenia", "--uwagi", "v0.1")
    capsys.readouterr()

    # zatwierdz wymaga --kto
    with pytest.raises(SystemExit):
        _run_cli(monkeypatch, "zatwierdz", proj, "ocena_wydanie")

    _run_cli(monkeypatch, "zatwierdz", proj, "ocena_wydanie", "--kto", "Og", "--uwagi", "OK")
    capsys.readouterr()

    # Cofniecie wczesniejszego kroku uniewaznia zatwierdzenie ocena_wydanie -> "w pracy"
    _run_cli(monkeypatch, "ustaw", proj, "model", "w pracy", "--uwagi", "poprawka")
    capsys.readouterr()

    w = status.czytaj(proj)
    assert w["ocena_wydanie"][1] == "w pracy"
    assert w["model"][1] == "w pracy"

    # Ponowne do zatwierdzenia -> odrzuc
    _run_cli(monkeypatch, "ustaw", proj, "ocena_wydanie", "do zatwierdzenia")
    capsys.readouterr()
    _run_cli(monkeypatch, "odrzuc", proj, "ocena_wydanie", "--kto", "Og", "--uwagi", "popraw luz")
    capsys.readouterr()
    assert status.czytaj(proj)["ocena_wydanie"][1] == "odrzucony"


@pytest.mark.unit
@pytest.mark.parametrize("legacy_project", ["silnik", "silnik-wydech"])
def test_v1_backwards_compatibility_without_repo_mutation(
    legacy_project: str, repo_root: Path, tmp_path: Path, monkeypatch, capsys
):
    baza = "archiwum/projekty" if legacy_project == "silnik" else "projekty"
    src = repo_root / baza / legacy_project / "status.md"
    assert src.exists()
    original_bytes = src.read_bytes()

    # Najpierw czytaj bez mutacji bezposrednio z repo (tylko odczyt)
    w_ro = status.czytaj(legacy_project)
    assert list(w_ro.keys()) == status.KROKI_V1
    assert w_ro["wydanie"][1] == "zatwierdzony"

    # Nastepnie skopiuj do tmp_path i przetestuj operacje zapisu na kopii
    dst_dir = tmp_path / "projekty" / legacy_project
    dst_dir.mkdir(parents=True)
    dst_file = dst_dir / "status.md"
    shutil.copy2(src, dst_file)

    monkeypatch.setattr(status, "plik", lambda p: tmp_path / "projekty" / p / "status.md")

    _run_cli(monkeypatch, "pokaz", legacy_project)
    out = capsys.readouterr().out
    assert "wydanie | zatwierdzony" in out
    assert "ocena_wydanie" not in out

    # Krok typowy tylko dla v2 na projekcie v1 musi zwrocic czytelny blad (SystemExit)
    with pytest.raises(SystemExit):
        _run_cli(monkeypatch, "ustaw", legacy_project, "architektura", "gotowy")

    # Zmiana kroku v1 cofa "wydanie" do "w pracy", ale nie migruje pliku na v2
    _run_cli(monkeypatch, "ustaw", legacy_project, "model", "w pracy", "--uwagi", "test kopii")
    capsys.readouterr()
    w_copy = status.czytaj(legacy_project)
    assert list(w_copy.keys()) == status.KROKI_V1
    assert w_copy["wydanie"][1] == "w pracy"

    # Oryginalny plik w repo nie mogl ulec zadnej zmianie
    assert src.read_bytes() == original_bytes
