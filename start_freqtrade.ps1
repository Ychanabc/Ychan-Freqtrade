[CmdletBinding()]
param(
  [ValidateSet('webserver','trade')]
  [string]$Mode = 'webserver',

  [string]$Config = '',

  [string]$UserDir = 'user_data',

  [ValidateSet('en','zh_CN','')]
  [string]$Language = '',

  [switch]$InstallDeps
)

$ErrorActionPreference = 'Stop'

$RepoRoot = $PSScriptRoot
$VenvDir = Join-Path $RepoRoot '.venv'
$PythonExe = Join-Path $VenvDir 'Scripts\python.exe'
$PipExe = Join-Path $VenvDir 'Scripts\pip.exe'
$FreqtradeExe = Join-Path $VenvDir 'Scripts\freqtrade.exe'

function Resolve-ConfigPath {
  param([string]$ConfigArg, [string]$UserDirArg)

  if (-not [string]::IsNullOrWhiteSpace($ConfigArg)) {
    return $ConfigArg
  }

  $UserConfig = Join-Path (Join-Path $RepoRoot $UserDirArg) 'config.json'
  if (Test-Path $UserConfig) {
    return $UserConfig
  }

  $RootConfig = Join-Path $RepoRoot 'config.json'
  if (Test-Path $RootConfig) {
    return $RootConfig
  }

  throw "No config.json found. Provide -Config <path>, or create '$UserConfig' or '$RootConfig'."
}

if (-not (Test-Path $PythonExe)) {
  Write-Host "Creating .venv ..."
  $SystemPython = Get-Command python -ErrorAction SilentlyContinue
  if (-not $SystemPython) {
    throw 'python not found in PATH. Please install Python 3.11+ and try again.'
  }
  & $SystemPython.Source -m venv $VenvDir
}

if (-not (Test-Path $PipExe)) {
  throw 'pip not found inside .venv (unexpected). Recreate .venv.'
}

if ($InstallDeps) {
  Write-Host 'Installing dependencies (requirements-dev.txt) ...'
  & $PythonExe -m pip install -r (Join-Path $RepoRoot 'requirements-dev.txt')

  Write-Host 'Installing freqtrade (editable) ...'
  & $PipExe install -e $RepoRoot
}

if (-not (Test-Path $FreqtradeExe)) {
  Write-Host 'freqtrade entrypoint not found in .venv. Installing freqtrade (editable) ...'
  & $PipExe install -e $RepoRoot
}

$ResolvedConfig = Resolve-ConfigPath -ConfigArg $Config -UserDirArg $UserDir

$ArgsList = @($Mode, '-c', $ResolvedConfig, '--userdir', (Join-Path $RepoRoot $UserDir))

if (-not [string]::IsNullOrWhiteSpace($Language)) {
  $ArgsList += @('--language', $Language)
}

Write-Host "Running: freqtrade $($ArgsList -join ' ')"
& $FreqtradeExe @ArgsList
