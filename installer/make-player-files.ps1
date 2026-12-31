# Makes some of the player files (player-files.sha256) on the player's own PC: ZZF's thirteen Accel Axes, from the player's
# MHGU, and the Frontier maps, from the player's MHGU and Frontier client. Both games are only read.
param(
    [string]$RecompDir = '',   # the folder with mhgurecomp.exe; default: the folder of MAKE-PLAYER-FILES.bat, else asked
    [string]$Frontier = '',    # the Frontier client, or its dat folder; asked when missing, empty = no maps
    [string]$PlayerFiles = ''  # where the files go; default: the player-files folder next to MAKE-PLAYER-FILES.bat
)
$ErrorActionPreference = 'Stop'

function Say([string]$en, [string]$es) { Write-Host "$en`n  $es" }
function Stop-Make([string]$en, [string]$es) {
    Say "STOPPED: $en" "PARADO: $es"
    exit 1
}
function Read-Folder([string]$question) {
    try { ([string](Read-Host $question)).Trim('"', ' ') } catch { '' }  # no console: same as nothing
}

$top = Split-Path -Parent $PSScriptRoot
$tools = Join-Path $top 'converter'
if ($PlayerFiles -eq '') { $PlayerFiles = Join-Path $top 'player-files' }
# .NET does not follow PowerShell's current folder
$PlayerFiles = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($PlayerFiles)
if ($RecompDir -eq '') {
    $RecompDir = $top
    if (-not (Test-Path -LiteralPath (Join-Path $RecompDir 'mhgurecomp.exe'))) {
        $RecompDir = Read-Folder 'MHGU Recomp folder (the one with mhgurecomp.exe) / Carpeta de MHGU Recomp (la de mhgurecomp.exe)'
    }
}
$game = "$($RecompDir.TrimEnd('\'))\data\romfs\nativeNX"
if ($RecompDir -eq '' -or -not (Test-Path -LiteralPath "$game\arc")) {
    Stop-Make "there is no game in '$game'." "no hay ningun juego en '$game'."
}
if ($Frontier -eq '') {
    $Frontier = Read-Folder 'Monster Hunter Frontier folder, for the maps (Enter = without maps) / Carpeta de Monster Hunter Frontier, para los mapas (Intro = sin mapas)'
}
$dat = ''
if ($Frontier -ne '') {
    # Without the last \ : Windows PowerShell would pass it to the program as an escaped quote
    $dat = @('', '\dat', '\Client\dat' | ForEach-Object { $Frontier.TrimEnd('\') + $_ } |
        Where-Object { Test-Path -LiteralPath "$_\stage\st458.pac" })[0]
    if (-not $dat) {
        Stop-Make "there is no Frontier client in '$Frontier' (looked for dat\stage\st458.pac)." `
            "no hay ningun cliente de Frontier en '$Frontier' (se busca dat\stage\st458.pac)."
    }
}
foreach ($part in 'zzf-convert.exe', 'zzf-maps.exe', 'axes\axes.json') {
    if (-not (Test-Path -LiteralPath (Join-Path $tools $part))) {
        Stop-Make "'converter\$part' is missing. Extract the whole zip again." "falta 'converter\$part'. Extrae otra vez el zip entero."
    }
}

# Made in a temporary folder: when a program fails or a file is missing, player-files stays as it is
$work = Join-Path ([IO.Path]::GetTempPath()) ('zzf-make-' + [guid]::NewGuid().ToString('N'))
$native = Join-Path $work 'romfs\nativeNX'
try {
    New-Item -ItemType Directory -Path $native | Out-Null
    $axes = Join-Path $tools 'axes'
    & (Join-Path $tools 'zzf-convert.exe') $axes (Join-Path $game 'arc') (Join-Path $native 'arc\frontier') (Join-Path $axes 'axes.json')
    if ($LASTEXITCODE -ne 0) { Stop-Make 'the Accel Axes could not be made.' 'no se han podido crear las Accel Axe.' }
    if ($dat) {
        & (Join-Path $tools 'zzf-maps.exe') $dat $game $native
        if ($LASTEXITCODE -ne 0) { Stop-Make 'the maps could not be made.' 'no se han podido crear los mapas.' }
    }
    $list = @([IO.File]::ReadAllLines((Join-Path $PSScriptRoot 'player-files.sha256')))
    $made = @(Get-ChildItem -LiteralPath $work -Recurse -File)
    $expected = (Get-Content -LiteralPath (Join-Path $axes 'axes.json') -Raw | ConvertFrom-Json).Count
    if ($dat) { $expected += 484 }  # files of the maps
    if ($made.Count -ne $expected) {
        Stop-Make "$($made.Count) files made instead of $expected. Is your game complete?" "se han creado $($made.Count) archivos en vez de $expected. Tu juego esta completo?"
    }
    # World's End is finished later, with Disufiroa's own arena and music (tools/prepare_disufiroa.py)
    $unfinished = '/(m76d/(a01|m76d)\.arc|m76a0[01]d\.opus)$'
    $later = 0
    $other = @()
    $kept = @()
    foreach ($file in $made) {
        $name = $file.FullName.Substring($work.Length + 1).Replace('\', '/')
        $sha = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        $target = Join-Path $PlayerFiles $name
        if ($list -cnotcontains "$sha  $name") {
            # Never replace a good file with one that is not
            if (Test-Path -LiteralPath $target) {
                $old = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant()
                if ($list -ccontains "$old  $name") { $kept += $name; continue }
            }
            if ($name -match $unfinished) { $later++ } else { $other += $name }
        }
        [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($target)) | Out-Null
        [IO.File]::Copy($file.FullName, $target, $true)
    }
} finally {
    if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue }
}
Write-Host ''
if ($other.Count -gt 0) {
    $other | ForEach-Object { Write-Host "  - $_" }
    Say 'NOTE: the files above are not the ones ZZF was tested with. Is your game 1.4.0, without changes?' `
        'AVISO: los archivos de arriba no son los que se probaron con ZZF. Tu juego es la 1.4.0, sin cambios?'
}
if ($kept.Count -gt 0) {
    Say "$($kept.Count) files you already had are the right ones and the new ones are not: yours stay." `
        "$($kept.Count) archivos que ya tenias son los correctos y los nuevos no: se quedan los tuyos."
}
if ($later -gt 0) {
    Say "$later files of World's End are finished in the next step, with Disufiroa's (INSTALL.md, section 2)." `
        "$later archivos del Fin del mundo se terminan en el paso siguiente, con los de Disufiroa (INSTALL.es.md, apartado 2)."
}
$checked = $made.Count - $other.Count - $later
Say "Done: $($made.Count) files in '$PlayerFiles', $checked of them checked." `
    "Listo: $($made.Count) archivos en '$PlayerFiles', $checked comprobados."
if (-not $dat) { Say 'The maps were not made.' 'Los mapas no se han creado.' }
Say 'Once the other player files are there too (INSTALL.md, section 2), open INSTALL-ZZF.bat.' `
    'Cuando esten tambien los demas archivos del jugador (INSTALL.es.md, apartado 2), abre INSTALL-ZZF.bat.'
