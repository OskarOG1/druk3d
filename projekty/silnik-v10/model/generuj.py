"""Silnik v1.0 - V8 90 st., wal krzyzowy (czopy 0/90/270/180). Cienka nakladka na generator v0.4 z konfiguracja V8.

Uzycie (z katalogu glownego repo):  python3 projekty/silnik-v10/model/generuj.py
Konfiguracja V8 (N=4, PSI, przesuniecia krzywek) jest w ../../silnik-v04/model/generuj.py (zmienna SILNIK_TYP=V8).
"""
import importlib.util
import os
import sys
from pathlib import Path

os.environ["SILNIK_TYP"] = "V8"
_MY = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("generuj_v04", _MY.parents[2] / "archiwum" / "projekty" / "silnik-v04" / "model" / "generuj.py")
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
globals().update({k: v for k, v in vars(_mod).items() if not k.startswith("__")})

if __name__ == "__main__":
    main(_MY.parent / "wyjscie")
