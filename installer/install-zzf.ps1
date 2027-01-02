# ZZF installer: puts ZZF and the player's own files (player-files.sha256 lists them) into MHGU Recomp's mods folder as
# one mod, MHGU-ZZF. ZZF never ships those files: they are made from Monster Hunter games (INSTALL.md, section 2).
# Runs on Windows PowerShell 5.1 and PowerShell 7. What it replaces is moved to zzf-backups\<time> next to
# mhgurecomp.exe first (never inside mods, where Recomp could load it), so the install can be undone by hand.
param(
    [string]$RecompDir = '',   # the folder with mhgurecomp.exe; default: the folder of INSTALL-ZZF.bat, else asked
    [string]$PlayerFiles = '', # the player's own files; default: the player-files folder next to INSTALL-ZZF.bat
    [switch]$Yes               # do not ask before taking 403JT's Magnet-Spike out
)
$ErrorActionPreference = 'Stop'

$MS_FOLDER = 'Magnet-Spike'  # 403JT's mod: the same weapons, so the two never run together
$ZZF_FOLDER = 'MHGU-ZZF'
$TAB_MARK = '# Written by the Mods tab'  # first line of a load_order.txt saved in Recomp's Mods tab

function Say([string]$en, [string]$es) { Write-Host "$en`n  $es" }
# Whole or not at all: Move-Item stops halfway at a file in use. An antivirus may still be reading the
# files just copied, and Windows then refuses the move: try again for five seconds.
function Move-Folder([string]$from, [string]$to) {
    for ($try = 1; ; $try++) {
        try { [IO.Directory]::Move($from, $to); return }
        catch { if ($try -ge 10) { throw } }
        Start-Sleep -Milliseconds 500
    }
}

function Stop-Install([string]$en, [string]$es) {
    Write-Host ''
    Say "STOPPED: $en" "PARADO: $es"
    Write-Host 'Nothing was changed. / No se ha cambiado nada.'
    exit 1
}
function Get-Sha([string]$path) { (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() }
# ZZF's changes to the Accel Axe (MIT, knivesphere): its plugin cannot be built without Monster Hunter Explore's files, so
# these ARM instructions change in the installed copy: numbers, and the way the back blast flies. Offset = new bytes.
$AXE = 'romfs/nativeNX/plugins/accel_axe.nro'
$AXE_FROM = 'bf7f5580549f8d6cd953486c65e8e771ed581f614a59cad64b42b59aed9c6e35'
$AXE_BETA = '14cad8f35b1dfadf0237f3b703fca8e6bfb6713c6c2b96522c27b280e12f30ff'  # test copies of 0.7.0: the numbers only
$AXE_TO = '25fe960acff1fedf3efee789c87a89628df926b29dbb3bf11f908902cabcefd7'
$AXE_WORDS = [ordered]@{
    0x2dd0 = [byte[]](0x08, 0x1a, 0xb2, 0xee)   # fuel of a hit, first slash: 25 -> 12
    0x2d34 = [byte[]](0x00, 0x1a, 0xb2, 0xee)   # second slash: 15 -> 8
    0x2dc8 = [byte[]](0x04, 0x1a, 0xb3, 0xee)   # third slash: 40 -> 20
    0x2d70 = [byte[]](0x0e, 0x1a, 0xb2, 0xee)   # dash slash: 30 -> 15
    0x3fe0 = [byte[]](0x06, 0x1a, 0xb3, 0xee)   # falling slash: 45 -> 22
    0x167a4 = [byte[]](0x00, 0x2a, 0xb4, 0xee)  # what a hit gives back during Full Accel: x1.5 -> x0.125
    0x41f4 = [byte[]](0xa1, 0x7d, 0x00, 0xea)   # R + A, back blast: b 0x23880, unused space at the end of the code
    # there: the instruction replaced, then face away from the stick, for the hunter flies backwards; no stick, no turn
    0x23880 = [byte[]](0x3c, 0x10, 0x84, 0xe5,  # str r1, [r4, #0x3c]
        0x5c, 0x00, 0x9d, 0xe5,                 # ldr r0, [sp, #0x5c]   the hunter
        0xa2, 0xec, 0xff, 0xeb,                 # bl 0x1eb18            the stick's angle from the hunter's
        0x01, 0x00, 0x10, 0xe3,                 # tst r0, #1
        0xe4, 0x85, 0xff, 0x0a,                 # beq 0x5028            no stick
        0x5c, 0x20, 0x9d, 0xe5,                 # ldr r2, [sp, #0x5c]
        0xec, 0x0f, 0x00, 0xe3,                 # movw r0, #0xfec
        0xb0, 0x00, 0x92, 0xe1,                 # ldrh r0, [r2, r0]     where the hunter faces
        0x01, 0x00, 0x40, 0xe0,                 # sub r0, r0, r1
        0x02, 0x09, 0x80, 0xe2,                 # add r0, r0, #0x8000   half a turn: the only new step
        0x70, 0x00, 0xff, 0xe6,                 # uxth r0, r0
        0x5a, 0x82, 0xff, 0xea)                 # b 0x421c              set it, as before
}
function Set-AxeBalance([string]$path) {
    (Get-Item -LiteralPath $path).IsReadOnly = $false  # Copy-Item keeps the player's flag
    $bytes = [IO.File]::ReadAllBytes($path)
    foreach ($word in $AXE_WORDS.GetEnumerator()) { $word.Value.CopyTo($bytes, $word.Key) }
    [IO.File]::WriteAllBytes($path, $bytes)
    if ((Get-Sha $path) -ne $AXE_TO) { throw "$AXE could not be changed / no se ha podido cambiar" }
}
# Empty, or a plugin or a game archive (header, then 80 bytes an entry) that ends before its contents do
function Test-Cut([string]$path) {
    $data = [IO.File]::ReadAllBytes($path)
    if ($data.Length -eq 0) { return $true }
    if ($path -like '*.nro') {  # a plugin: "NRO0" at 16, then its own size at 24
        return $data.Length -ge 28 -and [Text.Encoding]::ASCII.GetString($data, 16, 4) -eq 'NRO0' -and [BitConverter]::ToUInt32($data, 24) -gt $data.Length
    }
    if ($path -notlike '*.arc') { return $false }
    if ($data.Length -lt 12) { return $true }
    $header = if ($data[8] -ne 0) { 8 } else { 12 }
    $count = [BitConverter]::ToUInt16($data, 6)
    if ($header + 80 * $count -gt $data.Length) { return $true }
    for ($at = $header; $at -lt $header + 80 * $count; $at += 80) {
        if ([long][BitConverter]::ToUInt32($data, $at + 68) + [BitConverter]::ToUInt32($data, $at + 76) -gt $data.Length) { return $true }
    }
    return $false
}
function Get-Full([string]$path) { [IO.Path]::GetFullPath($path).TrimEnd('\', '/') }

$here = $PSScriptRoot               # zzf-files, inside the extracted zip
$top = Split-Path -Parent $here
$source = Join-Path $here $ZZF_FOLDER
if (-not (Test-Path -LiteralPath (Join-Path $source 'romfs'))) {
    Stop-Install "the $ZZF_FOLDER folder is missing: extract the whole ZZF zip first." `
        "la carpeta $ZZF_FOLDER no esta: extrae primero el zip de ZZF entero."
}
if ($RecompDir -eq '') {
    $RecompDir = $top
    if (-not (Test-Path -LiteralPath (Join-Path $RecompDir 'mhgurecomp.exe'))) {
        $RecompDir = (Read-Host 'MHGU Recomp folder (the one with mhgurecomp.exe) / Carpeta de MHGU Recomp (la de mhgurecomp.exe)').Trim('"', ' ')
    }
}
if ($RecompDir -eq '' -or -not (Test-Path -LiteralPath (Join-Path $RecompDir 'mhgurecomp.exe'))) {
    Stop-Install "no mhgurecomp.exe in '$RecompDir'." "no hay mhgurecomp.exe en '$RecompDir'."
}
$RecompDir = (Resolve-Path -LiteralPath $RecompDir).ProviderPath
$mods = Join-Path $RecompDir 'mods'
if (((Get-Full $here) + '/').Replace('\', '/').StartsWith(((Get-Full $mods) + '/').Replace('\', '/'), [StringComparison]::OrdinalIgnoreCase)) {
    Stop-Install 'the ZZF zip was extracted inside mods: extract it into a new empty folder instead.' `
        'el zip de ZZF se extrajo dentro de mods: extraelo en una carpeta nueva y vacia.'
}
$order = Join-Path $mods 'load_order.txt'
$hadOrder = Test-Path -LiteralPath $order
$lines = @(if ($hadOrder) { [IO.File]::ReadAllLines($order) })
# A folder that starts with "_" is off, unless the list names it or the Mods tab wrote the list without marking it off
$byTab = $lines.Count -gt 0 -and $lines[0].TrimStart().StartsWith($TAB_MARK)
$there = @()
if (Test-Path -LiteralPath $mods) {
    $there = @(Get-ChildItem -LiteralPath $mods -Directory | Sort-Object Name | ForEach-Object { $_.Name } |
        Where-Object { $_ -notlike '_*' -or $lines -contains $_ -or ($byTab -and $lines -notcontains "# off: $_") })
}
$old = @($there | Where-Object { $_ -like "*$MS_FOLDER*" })
if (@($there | Where-Object { $_ -like '*Definitive*Edition*' }).Count -gt 0) {
    Stop-Install 'Definitive Edition is installed: ZZF does not run beside it. Remove its folder from mods first (see INSTALL.md).' `
        'Definitive Edition esta instalado: ZZF no funciona a su lado. Quita antes su carpeta de mods (mira INSTALL.es.md).'
}
if ($null -ne (Get-Process -Name 'mhgurecomp' -ErrorAction SilentlyContinue)) {
    Stop-Install 'the game is running: close it first.' 'el juego esta abierto: cierralo primero.'
}
if ($PlayerFiles -eq '') { $PlayerFiles = Join-Path $top 'player-files' }
$dest = Join-Path $mods $ZZF_FOLDER
$sources = @($PlayerFiles, $dest)
$kept = Join-Path $RecompDir 'zzf-backups'  # an install cut short left its files in the newest backup
if (Test-Path -LiteralPath $kept) {
    $sources += @(Get-ChildItem -LiteralPath $kept -Directory | Sort-Object Name -Descending | ForEach-Object { Join-Path $_.FullName $ZZF_FOLDER })
}
$table = @([IO.File]::ReadAllLines((Join-Path $here 'player-files.sha256')) | Where-Object { $_ -ne '' })
$known = @($table | Where-Object { $_ -like '#old *' } | ForEach-Object { $_.Substring(5) })  # files of earlier versions
$list = @($table | Where-Object { $_ -notlike '#*' } |
    ForEach-Object { , @($_.Substring(0, 64), $_.Substring(66)) })  # "<sha-256>  <path>", as sha256sum writes it
# A file the player did not bring again is taken from the ZZF already installed, so an update only needs the new ones.
$files = @(foreach ($line in $list) {
        $found = @($sources | ForEach-Object { Join-Path $_ $line[1] } |
            Where-Object { Test-Path -LiteralPath $_ -PathType Leaf })
        $good = @($line[0])
        if ($line[0] -eq $AXE_FROM) { $good += $AXE_TO, $AXE_BETA }  # the one an earlier install changed
        $right = @($found | Where-Object { $good -contains (Get-Sha $_) })  # an old player-files folder never wins
        [pscustomobject]@{ Name = $line[1]; Right = $right.Count -gt 0; From = @($right + $found)[0] }
    })
$missing = @($files | Where-Object { -not $_.From })
$other = @($files | Where-Object { $_.From -and -not $_.Right })
$cut = @($other | Where-Object { Test-Cut $_.From })
if ($cut.Count -gt 0) {
    $cut | ForEach-Object { Write-Host "  - $($_.From)" }
    Stop-Install 'the player files above are damaged: empty or cut short. Copy them again.' `
        'los archivos del jugador de arriba estan danados: vacios o cortados. Copialos otra vez.'
}
# Old: only in the ZZF already installed, or a known file of an earlier version. Playing on with it breaks quests online
$brought = (Get-Full $PlayerFiles) + [IO.Path]::DirectorySeparatorChar
$outdated = @($other | Where-Object { -not (Get-Full $_.From).StartsWith($brought, [StringComparison]::OrdinalIgnoreCase) -or
        $known -contains "$(Get-Sha $_.From)  $($_.Name)" })
if ($missing.Count + $outdated.Count -gt 0) {
    $missing | ForEach-Object { Write-Host "  - $($_.Name) (missing / falta)" }
    $outdated | ForEach-Object { Write-Host "  - $($_.Name) (old / antiguo)" }
    Stop-Install "of the $($files.Count) player files, $($missing.Count) are missing and $($outdated.Count) are from an older version, those listed above. Put the new ones in '$PlayerFiles' (INSTALL.md, section 2; are they your own work? Put your copies there)." `
        "de los $($files.Count) archivos del jugador, faltan $($missing.Count) y $($outdated.Count) son de una version anterior, los de la lista de arriba. Pon los nuevos en '$PlayerFiles' (INSTALL.es.md, apartado 2; si los has hecho tu, pon ahi los tuyos)."
}
if ($other.Count -gt 0) {
    $other | ForEach-Object { Write-Host "  - $($_.Name)" }
    Say 'NOTE: the files above are not the ones ZZF was tested with. They are installed anyway. To change them later, put the right ones in player-files and open INSTALL-ZZF.bat, from the release zip, again.' `
        'AVISO: los archivos de arriba no son los que se probaron con ZZF. Se instalan igualmente. Para cambiarlos despues, pon los buenos en player-files y abre otra vez INSTALL-ZZF.bat, el del zip de la version.'
}
if (-not $Yes -and $old.Count -gt 0) {
    Say "403JT's Magnet-Spike is installed and will be taken out. First, with it still installed: equip a base-game weapon, clear the equipment sets that use its weapons, sell those weapons, save and back up your save." `
        'El Magnet-Spike de 403JT esta instalado y se va a retirar. Antes, con el todavia puesto: equipate un arma del juego base, borra los sets con sus armas, vende esas armas, guarda y copia tu partida.'
    $answer = ''
    try { $answer = [string](Read-Host 'Done? Y = continue / Hecho? S = seguir') } catch { Write-Verbose 'no console: same as no' }
    if (-not ($answer -match '^\s*[ysYS]')) { Stop-Install 'you did not confirm.' 'no lo has confirmado.' }
}
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backups = Join-Path (Join-Path $RecompDir 'zzf-backups') $stamp
while (Test-Path -LiteralPath $backups) { $backups += '+' }  # never touch an earlier backup

# Everything checked: now change the mods folder; on any error, put back what was there
$moved = @()  # folders renamed so far: @(path, backup)
$new = Join-Path $backups 'new'  # built here and moved whole, so mods never holds half a ZZF
$placed = $false
$orderSaved = $false
try {
    if (-not (Test-Path -LiteralPath $mods)) { New-Item -ItemType Directory -Path $mods | Out-Null }
    New-Item -ItemType Directory -Path $backups | Out-Null
    Copy-Item -LiteralPath $source -Destination $new -Recurse
    foreach ($file in $files) {
        $to = Join-Path $new $file.Name
        New-Item -ItemType Directory -Path (Split-Path $to) -Force | Out-Null
        Copy-Item -LiteralPath $file.From -Destination $to
        if ($file.Name -eq $AXE -and @($AXE_FROM, $AXE_BETA) -contains (Get-Sha $to)) { Set-AxeBalance $to }
    }
    # with no load_order.txt Recomp loads every folder: list them, so the new file turns none off
    if (-not $hadOrder) { $lines = $there }
    else {
        Copy-Item -LiteralPath $order -Destination $backups
        $orderSaved = $true
    }
    foreach ($name in @($ZZF_FOLDER) + $old) {
        $folder = Join-Path $mods $name
        if (-not (Test-Path -LiteralPath $folder)) { continue }
        $backup = Join-Path $backups $name
        Move-Folder $folder $backup
        $moved += , @($folder, $backup)
        Say "Kept the old $name in $backup" "Guardado el $name anterior en $backup"
    }
    Move-Folder $new $dest
    $placed = $true
    Say "Installed $ZZF_FOLDER with $($files.Count) player files." "Instalado $ZZF_FOLDER con $($files.Count) archivos del jugador."
    # load_order.txt: the other mods keep their order, ZZF goes last; Recomp marks a mod turned off as "# off: <name>"
    $ours = "^\s*(#\s*off:\s*)?($(@(@($ZZF_FOLDER, $MS_FOLDER) + $old | ForEach-Object { [regex]::Escape($_) }) -join '|'))\s*$"
    $lines = @($lines | Where-Object { $_.Trim() -ne '' -and $_ -notmatch $ours })
    $lines += $ZZF_FOLDER
    if (Test-Path -LiteralPath $order) { (Get-Item -LiteralPath $order).IsReadOnly = $false }
    [IO.File]::WriteAllText($order, (($lines -join "`n") + "`n"))  # UTF-8 without BOM, as Recomp writes it
    foreach ($name in 'UPDATE-ZZF.bat', 'UNINSTALL-ZZF.bat') { Copy-Item -LiteralPath (Join-Path $here $name) -Destination $RecompDir -Force }
    Say "load_order.txt: $($lines -join ', ')" "load_order.txt: $($lines -join ', ')"
} catch {
    $why = $_.Exception.Message
    $left = @()  # each step on its own: one that fails must not stop the others
    try { if ($placed -and (Test-Path -LiteralPath $dest)) { Remove-Item -LiteralPath $dest -Recurse -Force } } catch { $left += $dest }
    foreach ($pair in $moved) { try { Move-Folder $pair[1] $pair[0] } catch { $left += $pair[0] } }
    try {
        if ($orderSaved) { Copy-Item -LiteralPath (Join-Path $backups 'load_order.txt') -Destination $order -Force }
        elseif (-not $hadOrder -and (Test-Path -LiteralPath $order)) { Remove-Item -LiteralPath $order }
    } catch { $left += $order }
    if ($left.Count -gt 0) {
        Say "FAILED: $why. NOT put back: $($left -join ', '). Your files are in $backups" `
            "ERROR: $why. SIN devolver a su sitio: $($left -join ', '). Tus archivos estan en $backups"
        exit 1
    }
    if (Test-Path -LiteralPath $backups) { Remove-Item -LiteralPath $backups -Recurse -Force -ErrorAction SilentlyContinue }  # only copies are left in it
    Stop-Install "$why (what was there before is back in place)" "$why (lo que habia antes vuelve a estar en su sitio)"
}

Write-Host ''
Say 'Done. To play, open mhgurecomp.exe. To get a new version of ZZF later, open UPDATE-ZZF.bat, next to it.' `
    'Listo. Para jugar, abre mhgurecomp.exe. Para tener mas adelante una version nueva de ZZF, abre UPDATE-ZZF.bat, que esta al lado.'
