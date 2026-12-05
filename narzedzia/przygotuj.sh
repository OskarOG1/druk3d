#!/usr/bin/env bash
# Przygotowanie narzedzi: forma-3d (modelowanie) i PrusaSlicer (czas, gramy, 3MF).
# Uruchom z katalogu glownego repo: bash narzedzia/przygotuj.sh
set -euo pipefail
FORMA_WERSJA="0.4.5"
KAT=".narzedzia/forma"
if [ ! -f "$KAT/package/bin/forma.mjs" ]; then
  mkdir -p "$KAT"
  (cd "$KAT" && npm pack "forma-3d@$FORMA_WERSJA" >/dev/null 2>&1 && tar xzf "forma-3d-$FORMA_WERSJA.tgz")
fi
node "$KAT/package/bin/forma.mjs" --version
if ! command -v prusa-slicer >/dev/null 2>&1; then
  echo "Brak PrusaSlicera. Linux: sudo apt-get install -y prusa-slicer" \
       "| Windows: zainstaluj PrusaSlicer i dodaj do PATH. Bez niego ocena nie poda czasu druku."
else
  prusa-slicer --help 2>/dev/null | sed -n 1p
fi
