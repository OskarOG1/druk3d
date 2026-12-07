# Przygotowanie srodowiska druk3d v2 (Windows)
# Uruchom z katalogu glownego repo: powershell -ExecutionPolicy Bypass -File narzedzia/przygotuj.ps1
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

$VenvDir = Join-Path $Root ".narzedzia\venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$FormaWersja = "0.4.5"
$FormaKat = Join-Path $Root ".narzedzia\forma"
$FormaBin = Join-Path $FormaKat "package\bin\forma.mjs"

$Pakiety = @(
    "build123d",
    "trimesh",
    "gmsh",
    "scikit-fem",
    "numpy",
    "scipy",
    "matplotlib",
    "Pillow",
    "pytest"
)

Write-Host "=== druk3d v2: przygotowanie srodowiska Windows ==="

$UzyjUvFallback = $false

if (-not (Test-Path $VenvPython)) {
    $PyCmd = Get-Command python -ErrorAction SilentlyContinue
    if ($PyCmd) {
        Write-Host "Tworzenie .narzedzia\venv przy uzyciu $($PyCmd.Source)..."
        & $PyCmd.Source -m venv $VenvDir
    } else {
        $UvCmd = Get-Command uv -ErrorAction SilentlyContinue
        if ($UvCmd) {
            Write-Host "Brak python na PATH; tworzenie .narzedzia\venv z Python 3.12 przez uv..."
            & $UvCmd.Source venv $VenvDir --python 3.12
            $UzyjUvFallback = $true
        } else {
            throw "Nie znaleziono python ani uv na PATH."
        }
    }
}

if (-not (Test-Path $VenvPython)) {
    throw "Nie udalo sie utworzyc $VenvPython"
}

Write-Host "Wersja Pythona w venv:"
& $VenvPython --version

function Install-WithPip {
    & $VenvPython -m pip install --upgrade pip
    & $VenvPython -m pip install @Pakiety
}

$PipOk = $true
try {
    Install-WithPip
} catch {
    Write-Warning "Instalacja pip nie powiodla sie ($($_.Exception.Message)). Proba fallbacku uv + Python 3.12..."
    $PipOk = $false
}

if ($PipOk) {
    try {
        & $VenvPython -c "import build123d, trimesh, gmsh, skfem, pytest; print('Import OK')"
    } catch {
        Write-Warning "Import pakietow w domyslnym venv nie powiodl sie. Proba fallbacku uv + Python 3.12..."
        $PipOk = $false
    }
}

if (-not $PipOk) {
    $UvCmd = Get-Command uv -ErrorAction SilentlyContinue
    if (-not $UvCmd) {
        Write-Host "Instalacja uv poza .narzedzia\venv..."
        $UvBootstrap = Join-Path $Root ".narzedzia\uv-bootstrap"
        New-Item -ItemType Directory -Force -Path $UvBootstrap | Out-Null
        & $VenvPython -m pip install --upgrade --target $UvBootstrap uv
        $UvExe = @(
            (Join-Path $UvBootstrap "bin\uv.exe"),
            (Join-Path $UvBootstrap "Scripts\uv.exe")
        ) | Where-Object { Test-Path $_ } | Select-Object -First 1
        if (-not $UvExe) {
            throw "Nie znaleziono binarnego uv.exe po instalacji w $UvBootstrap."
        }
    } else {
        $UvExe = $UvCmd.Source
    }
    if (Test-Path $VenvDir) {
        Remove-Item -Recurse -Force $VenvDir
    }
    & $UvExe venv $VenvDir --python 3.12
    & $UvExe pip install --python $VenvPython @Pakiety
    & $VenvPython -c "import build123d, trimesh, gmsh, skfem, pytest; print('Import OK (uv Python 3.12)')"
}

# forma-3d
$NpmCmd = Get-Command npm -ErrorAction SilentlyContinue
$NodeCmd = Get-Command node -ErrorAction SilentlyContinue
if (-not (Test-Path $FormaBin)) {
    if ($NpmCmd) {
        Write-Host "Instalacja forma-3d@$FormaWersja w .narzedzia\forma..."
        New-Item -ItemType Directory -Force -Path $FormaKat | Out-Null
        Push-Location $FormaKat
        try {
            & $NpmCmd.Source pack "forma-3d@$FormaWersja" | Out-Null
            $Tgz = Join-Path $FormaKat "forma-3d-$FormaWersja.tgz"
            if (Test-Path $Tgz) {
                tar -xzf $Tgz
            }
        } finally {
            Pop-Location
        }
    } else {
        Write-Host "[OPCJA] npm niedostepny — pominieto instalacje forma-3d@$FormaWersja."
    }
}

if ((Test-Path $FormaBin) -and $NodeCmd) {
    $FormaVer = & $NodeCmd.Source $FormaBin --version 2>$null
    Write-Host "[OK] forma-3d: $FormaVer"
} else {
    Write-Host "[OPCJA] forma-3d niedostepny (wymagany tylko dla starszych projektow forma-3d)."
}

# PrusaSlicer (opcjonalny)
$PrusaPaths = @(
    (Get-Command prusa-slicer -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue),
    (Get-Command prusa-slicer-console -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue),
    "C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer-console.exe",
    "C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer.exe"
) | Where-Object { $_ -and (Test-Path $_) }

if ($PrusaPaths.Count -gt 0) {
    Write-Host "[OK] PrusaSlicer: $($PrusaPaths[0])"
} else {
    Write-Host "[OPCJA] Brak PrusaSlicera na PATH ani w standardowej sciezce Windows. Bez niego ocena.py pominie czas druku, gramature i koszt."
}

# CalculiX ccx (opcjonalny)
$CcxCmd = Get-Command ccx -ErrorAction SilentlyContinue
if ($CcxCmd) {
    Write-Host "[OK] CalculiX ccx: $($CcxCmd.Source)"
} else {
    Write-Host "[OPCJA] Brak CalculiX (ccx) na PATH. Narzedzie fea.py uzyje domyslnie wbudowanego solvera scikit-fem."
}

Write-Host "=== Gotowe ==="
