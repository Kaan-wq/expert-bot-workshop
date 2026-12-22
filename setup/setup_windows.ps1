# Setup for the "Build your own AI crew" workshop: Windows.
# Run it ONCE, with internet. In PowerShell, from the repo folder:
#   powershell -ExecutionPolicy Bypass -File setup\setup_windows.ps1
#
# Everything goes INSIDE this folder: Python (.uv\), the packages (.venv\), and Ollama with
# the AI model (.ollama\). If uv or Ollama aren't installed, portable copies are downloaded
# into the folder: nothing is installed on Windows, nothing starts at login.
# Cleaning up = setup\cleanup_windows.ps1, then delete the folder.
# Errors are checked step by step (Windows PowerShell 5.1 turns harmless stderr text into errors under "Stop").
$ErrorActionPreference = "Continue"

function Fail($what) {
  Write-Host ""
  Write-Host "FAILED: $what" -ForegroundColor Red
  exit 1
}

# Download a file, with a progress bar when curl.exe exists (Windows 10 and 11 have it).
function Get-Download($url, $dest) {
  if (Get-Command curl.exe -ErrorAction SilentlyContinue) {
    & curl.exe -fL --progress-bar -o $dest $url | Out-Host
    return ($LASTEXITCODE -eq 0)
  }
  $ProgressPreference = "SilentlyContinue"   # Invoke-WebRequest is very slow with its progress bar
  try { Invoke-WebRequest -Uri $url -OutFile $dest -UseBasicParsing; return $true } catch { return $false }
}

function Expand-Zip($zip, $dir) {
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  if (Test-Path $dir) { Remove-Item -Recurse -Force $dir }
  [System.IO.Compression.ZipFile]::ExtractToDirectory($zip, $dir)
  Remove-Item -Force $zip
}

function Get-OllamaModels() {
  try { return ,@((Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 3).models | ForEach-Object { $_.name }) }
  catch { return $null }
}

Set-Location (Join-Path $PSScriptRoot "..")
$KitDir = (Get-Location).Path
$Model = if ($env:WORKSHOP_MODEL) { $env:WORKSHOP_MODEL } else { "qwen2.5:7b" }
$Arm = ($env:PROCESSOR_ARCHITECTURE -eq "ARM64")
$VenvPy = Join-Path $KitDir ".venv\Scripts\python.exe"

# ---------------------------------------------------------------------------
Write-Host "== 1/5  Getting uv (it installs Python inside this folder) =="
$Uv = $null
$PortableUv = Join-Path $KitDir ".uv\bin\uv.exe"
if (Get-Command uv -ErrorAction SilentlyContinue) {
  $Uv = (Get-Command uv).Source
  Write-Host "using the uv already on this computer: $Uv"
} elseif (Test-Path $PortableUv) {
  $Uv = $PortableUv
} else {
  $target = if ($Arm) { "aarch64-pc-windows-msvc" } else { "x86_64-pc-windows-msvc" }
  Write-Host "downloading a portable uv into .uv\bin (15 MB)"
  New-Item -ItemType Directory -Force (Join-Path $KitDir ".uv") | Out-Null
  $zip = Join-Path $KitDir ".uv\uv.zip"
  if (Get-Download "https://github.com/astral-sh/uv/releases/latest/download/uv-$target.zip" $zip) {
    Expand-Zip $zip (Join-Path $KitDir ".uv\unpacked")
    $found = Get-ChildItem (Join-Path $KitDir ".uv\unpacked") -Recurse -Filter uv.exe | Select-Object -First 1
    if ($found) {
      New-Item -ItemType Directory -Force (Join-Path $KitDir ".uv\bin") | Out-Null
      Get-ChildItem $found.DirectoryName -Filter *.exe | Copy-Item -Destination (Join-Path $KitDir ".uv\bin")
      Remove-Item -Recurse -Force (Join-Path $KitDir ".uv\unpacked")
      $Uv = $PortableUv
    }
  }
}

if ($Uv) {
  $env:UV_PYTHON_INSTALL_DIR = Join-Path $KitDir ".uv\python"
  $env:UV_CACHE_DIR = Join-Path $KitDir ".uv\cache"
  $env:UV_PYTHON_PREFERENCE = "only-managed"
  $env:UV_PYTHON_BIN_DIR = Join-Path $KitDir ".uv\bin"   # never put python shortcuts in the user profile
  Write-Host "== 2/5  Creating the workshop environment (.venv, with Python 3.12 in .uv\) =="
  if (-not (Test-Path $VenvPy)) {
    & $Uv venv --python 3.12 .venv
    if ($LASTEXITCODE -ne 0) {
      # Some antivirus programs block uv while it copies python.exe / pythonw.exe ("os error 2").
      # Python's own venv tool copies them differently: try it with the Python uv just downloaded.
      Write-Host "uv couldn't create .venv (often an antivirus): trying with Python's own venv tool..." -ForegroundColor Yellow
      Remove-Item -Recurse -Force .venv -ErrorAction SilentlyContinue
      $managed = Get-ChildItem (Join-Path $KitDir ".uv\python") -Directory -Filter "cpython-3.12*" -ErrorAction SilentlyContinue | Select-Object -First 1
      if ($managed) { & (Join-Path $managed.FullName "python.exe") -m venv .venv }
      if (-not (Test-Path $VenvPy)) {
        Fail ("creating the .venv folder. Move the workshop folder out of Downloads (e.g. to C:\workshop), " +
              "delete .venv there, and run this again. If it still fails, an antivirus is blocking python.exe.")
      }
    }
  }
  & $Uv pip install --python $VenvPy -r setup\requirements.txt
  if ($LASTEXITCODE -ne 0) {
    Fail ("installing the Python packages. If you see 'connection forcibly closed' or a timeout, this network blocks " +
          "the public Python package index (PyPI): use another network or computer.")
  }
} else {
  Write-Host "Couldn't get uv: looking for a Python 3.10 to 3.13 on this computer instead."
  $Python = $null; $PyArgs = @()
  $check = "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,13) else 1)"
  if (Get-Command py -ErrorAction SilentlyContinue) {
    foreach ($v in @("3.12", "3.13", "3.11", "3.10")) {
      & py "-$v" -c $check 2>$null
      if ($LASTEXITCODE -eq 0) { $Python = "py"; $PyArgs = @("-$v"); break }
    }
  }
  if (-not $Python -and (Get-Command python -ErrorAction SilentlyContinue)) {
    & python -c $check 2>$null
    if ($LASTEXITCODE -eq 0) { $Python = "python" }
  }
  if (-not $Python) { Fail "no uv and no Python 3.10-3.13. Check the internet connection (uv is downloaded from github.com) and run this again." }
  Write-Host "== 2/5  Creating the workshop environment (.venv) =="
  & $Python @PyArgs -m venv .venv
  if ($LASTEXITCODE -ne 0) { Fail "creating the .venv folder. Delete .venv and run this again." }
  & $VenvPy -m pip install -r setup\requirements.txt
  if ($LASTEXITCODE -ne 0) { Fail "installing the Python packages." }
}

# ---------------------------------------------------------------------------
Write-Host "== 3/5  Getting Ollama (it runs the AI model) =="
$Ollama = $null
$PortableOllama = Join-Path $KitDir ".ollama\app\ollama.exe"
$InstalledOllama = Join-Path $env:LOCALAPPDATA "Programs\Ollama\ollama.exe"
if (Get-Command ollama -ErrorAction SilentlyContinue) {
  $Ollama = (Get-Command ollama).Source
  Write-Host "using the Ollama already on this computer: $Ollama"
} elseif (Test-Path $PortableOllama) {
  $Ollama = $PortableOllama
} elseif (Test-Path $InstalledOllama) {
  $Ollama = $InstalledOllama
  Write-Host "using the Ollama already on this computer: $Ollama"
} else {
  $file = if ($Arm) { "ollama-windows-arm64.zip" } else { "ollama-windows-amd64.zip" }
  Write-Host "downloading a portable Ollama into .ollama\app (about 1.8 GB, mostly graphics-card support)"
  New-Item -ItemType Directory -Force (Join-Path $KitDir ".ollama") | Out-Null
  $zip = Join-Path $KitDir ".ollama\ollama.zip"
  if (-not (Get-Download "https://github.com/ollama/ollama/releases/latest/download/$file" $zip)) {
    Fail "downloading Ollama. Check the internet connection and run this again."
  }
  Write-Host "unpacking Ollama (a minute or two)..."
  Expand-Zip $zip (Join-Path $KitDir ".ollama\app")
  if (-not (Test-Path $PortableOllama)) { Fail "the Ollama download looks incomplete. Delete .ollama\app and run this again." }
  $Ollama = $PortableOllama
}

# ---------------------------------------------------------------------------
Write-Host "== 4/5  Downloading the AI model $Model into .ollama (about 4.7 GB for qwen2.5:7b) =="
$env:OLLAMA_MODELS = Join-Path $KitDir ".ollama"
$running = Get-OllamaModels
if ($null -ne $running) {
  if ($running -contains $Model) {
    Write-Host "An Ollama is already running and already has ${Model}: nothing to download."
  } else {
    Fail ("another Ollama is already running (probably the Ollama app). Quit it (right-click the llama icon " +
          "near the clock > Quit Ollama) so the model goes inside this folder, then run this again.")
  }
} else {
  $server = Start-Process -FilePath $Ollama -ArgumentList "serve" -NoNewWindow -PassThru `
    -RedirectStandardOutput (Join-Path $KitDir ".ollama-server.log") -RedirectStandardError (Join-Path $KitDir ".ollama-server.err.log")
  try {
    for ($i = 0; $i -lt 30 -and $null -eq (Get-OllamaModels); $i++) { Start-Sleep -Seconds 1 }
    & $Ollama pull $Model
    if ($LASTEXITCODE -ne 0) { Fail "downloading the AI model. Check the internet connection and run this again (it resumes)." }
  } finally {
    & taskkill.exe /PID $server.Id /T /F 2>$null | Out-Null
  }
}

# ---------------------------------------------------------------------------
Write-Host "== 5/5  Checking the start button =="
if (-not (Test-Path (Join-Path $KitDir "start_workshop.bat"))) { Fail "start_workshop.bat is missing: download the workshop folder again." }

Write-Host ""
Write-Host "Done! Now check the laptop with a real dry run (a few minutes):" -ForegroundColor Green
Write-Host "   .venv\Scripts\python.exe setup\check_setup.py"
Write-Host "On the day, double-click start_workshop.bat"
