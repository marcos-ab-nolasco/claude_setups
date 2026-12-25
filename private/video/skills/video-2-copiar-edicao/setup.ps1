# Instalador da skill Clonar Estilo para Windows 10/11.
# Rode:  powershell -ExecutionPolicy Bypass -File setup.ps1
# Opções: -Leve (sem Demucs)  -Refazer (reinstala do zero)
param([switch]$Leve, [switch]$Refazer)
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONUTF8 = "1"
$Aqui = Split-Path -Parent $MyInvocation.MyCommand.Path

# Serve o Python de 64 bits comum (x64), do 3.10 ao 3.14: é para ele que os pacotes existem, mesmo em PC com processador ARM.
$Teste = "import sys, sysconfig; print(sys.executable if (3, 10) <= sys.version_info[:2] <= (3, 14) and sysconfig.get_platform() == 'win-amd64' else '')"
function Testar-Python([string]$Programa, [string[]]$Antes) {
    try {
        $p = & $Programa @Antes -c $Teste 2>$null | Select-Object -Last 1
        if ($LASTEXITCODE -eq 0 -and $p) { return "$p".Trim() }
    } catch {}
    return $null
}
function Achar-Python {
    foreach ($v in @("3.12", "3.11", "3.13", "3.10", "3.14")) {
        $p = Testar-Python "py" @("-$v")
        if ($p) { return $p }
        $p = Join-Path $env:LOCALAPPDATA ("Programs\Python\Python" + $v.Replace(".", "") + "\python.exe")
        if (Test-Path -LiteralPath $p) { $p = Testar-Python $p @(); if ($p) { return $p } }
    }
    foreach ($nome in @("python", "python3")) {
        $cmd = Get-Command $nome -CommandType Application -ErrorAction SilentlyContinue | Where-Object { $_.Source -notlike "*WindowsApps*" } | Select-Object -First 1
        if ($cmd) { $p = Testar-Python $cmd.Source @(); if ($p) { return $p } }
    }
    return $null
}

Write-Host "▶ Clonar Estilo — instalação (Windows)"
$py = Achar-Python
if (-not $py) {
    Write-Host "  ! Não achei um Python que sirva (3.10 a 3.14, 64 bits). Instalando o 3.12 (pode abrir uma janela pedindo permissão)..."
    $winget = Get-Command winget -ErrorAction SilentlyContinue
    if (-not $winget) {
        Write-Host "  ✘ Não achei o 'winget'. Instale o Python 3.12 em https://www.python.org/downloads/ "
        Write-Host "    (marque 'Add python.exe to PATH') e rode este instalador de novo."
        exit 1
    }
    winget install -e --id Python.Python.3.12 --architecture x64 --scope user --silent --accept-package-agreements --accept-source-agreements | Out-Host
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "User") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "Machine")
    $py = Achar-Python
    if (-not $py) {
        Write-Host "  ✘ O Python foi instalado mas ainda não aparece. Feche e abra o Claude e rode o instalador de novo."
        exit 1
    }
}
Write-Host "  ✔ Python: $py"
$argsPy = @("$Aqui\instalar.py")
if ($Leve) { $argsPy += "--leve" }
if ($Refazer) { $argsPy += "--refazer" }
& $py @argsPy
exit $LASTEXITCODE
