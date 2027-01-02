# ZZF uninstaller: UNINSTALL-ZZF.bat, next to mhgurecomp.exe, runs it. It takes ZZF out of the mods folder and leaves one
# plugin of it, mhgu-sdk.nro: with it the game still opens a save that has ZZF gear, and that gear is back with ZZF.
# It never touches the saves. What it takes out is moved to zzf-backups\<time>, where a later install finds it.
$ErrorActionPreference = 'Stop'

function Say([string]$en, [string]$es) { Write-Host "$en`n  $es" }
# Whole or not at all, unlike Move-Item. An antivirus may still be reading the files: try again for five seconds.
function Move-Folder([string]$from, [string]$to) {
    for ($try = 1; ; $try++) {
        try { [IO.Directory]::Move($from, $to); return }
        catch { if ($try -ge 10) { throw } }
        Start-Sleep -Milliseconds 500
    }
}

$mod = $PSScriptRoot  # <Recomp>\mods\MHGU-ZZF
$recomp = Split-Path -Parent (Split-Path -Parent $mod)
$keeper = 'romfs\nativeNX\plugins\mhgu-sdk.nro'
$backups = Join-Path (Join-Path $recomp 'zzf-backups') (Get-Date -Format 'yyyyMMdd-HHmmss')
while (Test-Path -LiteralPath $backups) { $backups += '+' }  # never touch an earlier backup
$moved = $false
try {
    if ($null -ne (Get-Process -Name 'mhgurecomp' -ErrorAction SilentlyContinue)) {
        throw 'the game is running, close it first / el juego esta abierto, cierralo primero'
    }
    Set-Location -LiteralPath $recomp  # Windows does not move the folder a program is in
    $new = Join-Path $backups 'new'
    New-Item -ItemType Directory -Path (Split-Path (Join-Path $new $keeper)) -Force | Out-Null
    Copy-Item -LiteralPath (Join-Path $mod $keeper) -Destination (Join-Path $new $keeper)
    Move-Folder $mod (Join-Path $backups 'MHGU-ZZF')
    $moved = $true
    Move-Folder $new $mod
} catch {
    $why = $_.Exception.Message
    try {
        if ($moved) { Move-Folder (Join-Path $backups 'MHGU-ZZF') $mod }
        if (Test-Path -LiteralPath $backups) { Remove-Item -LiteralPath $backups -Recurse -Force }  # only a copy is left in it
    } catch {
        Say "FAILED: $why. ZZF is in $backups" "ERROR: $why. ZZF esta en $backups"
        exit 1
    }
    Say "NOT REMOVED: $why" 'SIN QUITAR. No se ha cambiado nada.'
    exit 1
}
foreach ($name in 'UPDATE-ZZF.bat', 'UNINSTALL-ZZF.bat') {  # they need the folder that is gone
    Remove-Item -LiteralPath (Join-Path $recomp $name) -Force -ErrorAction SilentlyContinue
}
Say 'ZZF is out. Your ZZF gear and progress stay in your save: do not sell what the box shows as unavailable.' `
    'ZZF esta quitado. Tu equipo y tu progreso de ZZF siguen en tu partida: no vendas lo que el baul muestre como no disponible.'
Say 'Leave the small MHGU-ZZF folder in mods: without it a save with ZZF gear does not open.' `
    'Deja la carpeta pequena MHGU-ZZF en mods: sin ella no se abre una partida con equipo de ZZF.'
Say "To have ZZF again, run INSTALL-ZZF.bat from its zip. The old files are in $backups" `
    "Para volver a tener ZZF, abre INSTALL-ZZF.bat, el de su zip. Los archivos antiguos estan en $backups"
