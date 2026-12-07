"""Wspolna konfiguracja i fixtury pytest dla systemu druk3d v2."""
import shutil
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
NARZEDZIA_DIR = REPO_ROOT / "narzedzia"

for _p in (str(REPO_ROOT), str(NARZEDZIA_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return REPO_ROOT


@pytest.fixture(scope="session")
def narzedzia_dir() -> Path:
    return NARZEDZIA_DIR


@pytest.fixture(scope="session")
def materialy_path() -> Path:
    return NARZEDZIA_DIR / "materialy.json"


@pytest.fixture(scope="session")
def wzorzec_dir() -> Path:
    return REPO_ROOT / "projekty" / "wzorzec-korbka"


@pytest.fixture(scope="session")
def silnik_dir() -> Path:
    return REPO_ROOT / "projekty" / "silnik"


@pytest.fixture(scope="session")
def silnik_wydech_dir() -> Path:
    return REPO_ROOT / "projekty" / "silnik-wydech"


@pytest.fixture
def copy_project_to_tmp(tmp_path: Path):
    """Kopiuje wybrany projekt do tmp_path, aby testy nie modyfikowaly repozytorium."""
    def _copy(project_name: str) -> Path:
        src = REPO_ROOT / "projekty" / project_name
        dst_root = tmp_path / "projekty" / project_name
        shutil.copytree(src, dst_root)
        return dst_root

    return _copy
