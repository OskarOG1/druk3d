#!/usr/bin/env bash
# Przygotowanie narzedzi druk3d v2: Python .narzedzia/venv (build123d, trimesh, gmsh, scikit-fem, pytest),
# forma-3d (modelowanie legacy) oraz status opcjonalnych narzedzi (prusa-slicer, ccx).
# Uruchom z katalogu glownego repo: bash narzedzia/przygotuj.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

VENV_DIR="$ROOT/.narzedzia/venv"
VENV_PY="$VENV_DIR/bin/python"
PAKIETY=(build123d trimesh gmsh scikit-fem numpy scipy matplotlib Pillow pytest)

if [ ! -x "$VENV_PY" ]; then
  if command -v python3 >/dev/null 2>&1; then
    python3 -m venv "$VENV_DIR"
  elif command -v uv >/dev/null 2>&1; then
    uv venv "$VENV_DIR" --python 3.12
  else
    echo "Blad: nie znaleziono python3 ani uv na PATH." >&2
    exit 1
  fi
fi

install_ok=1
if ! ("$VENV_PY" -m pip install --upgrade pip && "$VENV_PY" -m pip install "${PAKIETY[@]}"); then
  install_ok=0
fi

if [ "$install_ok" -eq 1 ]; then
  if ! "$VENV_PY" -c "import build123d, trimesh, gmsh, skfem, pytest" >/dev/null 2>&1; then
    install_ok=0
  fi
fi

if [ "$install_ok" -eq 0 ]; then
  echo "Proba fallbacku uv + Python 3.12..."
  if ! command -v uv >/dev/null 2>&1; then
    UV_BOOTSTRAP="$ROOT/.narzedzia/uv-bootstrap"
    mkdir -p "$UV_BOOTSTRAP"
    "$VENV_PY" -m pip install --upgrade --target "$UV_BOOTSTRAP" uv
    UV_BIN="$UV_BOOTSTRAP/bin/uv"
    if [ ! -x "$UV_BIN" ]; then
      echo "Blad: nie znaleziono pliku wykonywalnego uv w $UV_BOOTSTRAP/bin/uv." >&2
      exit 1
    fi
  else
    UV_BIN="$(command -v uv)"
  fi
  rm -rf "$VENV_DIR"
  "$UV_BIN" venv "$VENV_DIR" --python 3.12
  "$UV_BIN" pip install --python "$VENV_PY" "${PAKIETY[@]}"
  "$VENV_PY" -c "import build123d, trimesh, gmsh, skfem, pytest"
fi

echo "[OK] Python venv: $("$VENV_PY" --version)"

FORMA_WERSJA="0.4.5"
KAT=".narzedzia/forma"
if [ ! -f "$KAT/package/bin/forma.mjs" ]; then
  if command -v npm >/dev/null 2>&1; then
    mkdir -p "$KAT"
    (cd "$KAT" && npm pack "forma-3d@$FORMA_WERSJA" >/dev/null 2>&1 && tar xzf "forma-3d-$FORMA_WERSJA.tgz")
  else
    echo "[OPCJA] npm niedostepny — pominieto instalacje forma-3d@$FORMA_WERSJA."
  fi
fi

if [ -f "$KAT/package/bin/forma.mjs" ] && command -v node >/dev/null 2>&1; then
  echo "[OK] forma-3d: $(node "$KAT/package/bin/forma.mjs" --version)"
else
  echo "[OPCJA] forma-3d niedostepny (opcjonalny dla projektow legacy)."
fi

if ! command -v prusa-slicer >/dev/null 2>&1; then
  echo "[OPCJA] Brak PrusaSlicera. Linux: sudo apt-get install -y prusa-slicer | Bez niego ocena.py pominie czas druku i gramature."
else
  echo "[OK] PrusaSlicer: $(prusa-slicer --help 2>/dev/null | sed -n 1p || true)"
fi

if ! command -v ccx >/dev/null 2>&1; then
  echo "[OPCJA] Brak CalculiX (ccx) na PATH. Narzedzie fea.py uzyje domyslnie wbudowanego solvera scikit-fem."
else
  echo "[OK] CalculiX ccx: $(command -v ccx)"
fi
