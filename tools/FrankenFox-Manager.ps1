# SPDX-License-Identifier: GPL-3.0-or-later
# Windows 7 / PowerShell 2.0 syntax; hardware validation pending.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root
$firmware = Join-Path $root 'firmware'
$utils = Join-Path $root 'utils'
$releaseFile = Join-Path $root 'RELEASE.txt'
$releaseName = 'v0.10.0-alpha.1'
$expectedFirmware = 'v3.0.0-ff.0.10.0'
$expectedDisplay = 'FF 0.10.0'
function PackageIdentity {
    if (!(Test-Path -LiteralPath $releaseFile -PathType Leaf)) { throw 'Missing RELEASE.txt. Extract the full versioned ZIP into a new folder.' }
    $metadata = Get-Content -LiteralPath $releaseFile
    if (($metadata -notcontains ('Release=' + $releaseName)) -or ($metadata -notcontains ('EmbeddedVersion=' + $expectedFirmware)) -or ($metadata -notcontains ('DisplayVersion=' + $expectedDisplay))) { throw 'Package identity mismatch. Use a fresh versioned ZIP.' }
    $path = CheckedImage 'frankenfox_hackrf.bin' 1048576
    $contents = [Text.Encoding]::ASCII.GetString([IO.File]::ReadAllBytes($path))
    if (!$contents.Contains($expectedFirmware) -or !$contents.Contains($expectedDisplay)) { throw 'Image version mismatch. Do not flash.' }
    Write-Host ("Package verified: " + $releaseName + " | expected screen: " + $expectedDisplay) -ForegroundColor Green
    Write-Host ("Firmware SHA256: " + (HashFile $path))
}
function Tool($name) {
    $p = Join-Path $utils $name
    if (!(Test-Path -LiteralPath $p -PathType Leaf)) { throw "Missing utility: $p. Use the complete build artifact." }
    return $p
}
function HashFile($path) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    $stream = [System.IO.File]::OpenRead($path)
    try { return ([BitConverter]::ToString($sha.ComputeHash($stream))).Replace('-','').ToLowerInvariant() }
    # .NET 2.0/3.5 expose Clear(), not a public Dispose() on HashAlgorithm.
    finally { $stream.Close(); $sha.Clear() }
}
function ReadSerial($p, $command, $timeoutMs = 5000) {
    $p.DiscardInBuffer()
    $p.Write($command + [char]13)
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $buffer = ''
    while ($sw.ElapsedMilliseconds -lt $timeoutMs) {
        $buffer += $p.ReadExisting()
        if ($buffer.Length -gt 250000) { throw 'Serial response too large.' }
        if ($buffer -match ('(?ms)(?:^|\n)(?:ch> *)? *' + [regex]::Escape($command) + '\r?\n.*(?:^|\n)ch> *$')) { return $buffer }
        Start-Sleep -Milliseconds 50
    }
    throw "No complete shell response for $command. Close other serial apps or restart the H2."
}
function Diagnostics {
    $ports = @([System.IO.Ports.SerialPort]::GetPortNames() | Sort-Object)
    if ($ports.Count -eq 0) { throw 'No COM ports available.' }
    Write-Host ('COM ports: ' + ($ports -join ', '))
    $name = (Read-Host 'Choose the H2 COM port, e.g. COM2').ToUpperInvariant()
    if ($ports -notcontains $name) { throw 'Invalid port.' }
    $p = New-Object System.IO.Ports.SerialPort($name,115200,[System.IO.Ports.Parity]::None,8,[System.IO.Ports.StopBits]::One)
    $p.DtrEnable = $true
    $p.RtsEnable = $true
    try {
        $p.Open()
        Start-Sleep -Milliseconds 250
        $out = @()
        $hello = ReadSerial $p 'info'
        if ($hello -notmatch 'PortaPack Application') { throw 'Not a confirmed PortaPack serial shell.' }
        $out += $hello
        if ($hello -match ([regex]::Escape($expectedFirmware))) {
            Write-Host ("Running firmware matches " + $releaseName) -ForegroundColor Green
        } else {
            Write-Host ("Running firmware does not report " + $expectedFirmware + ". See info response below.") -ForegroundColor Yellow
        }
        foreach ($c in @('sysinfo','radioinfo','cpld_info hackrf','cpld_info portapack')) { $out += (ReadSerial $p $c) }
        try {
            Write-Host 'Reading compatible SD applications (up to 30 seconds)...'
            $out += (ReadSerial $p 'applist' 30000)
        } catch { Write-Host 'App list unavailable; saving the other diagnostic results.' -ForegroundColor Yellow }
        $out | ForEach-Object { Write-Host $_ }
        $dir = Join-Path $root 'logs'
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
        $dest = Join-Path $dir ('diagnostics-' + (Get-Date -Format yyyyMMdd-HHmmss) + '.txt')
        $out | Out-File -FilePath $dest -Encoding utf8
        Write-Host "Saved $dest"
    } finally { if ($p.IsOpen) { $p.Close() }; $p.Dispose() }
}
function HackRFCheck {
    $exe = Tool 'hackrf_info.exe'
    $out = @(& $exe 2>&1 | ForEach-Object { $_.ToString() })
    $code = $LASTEXITCODE
    $out | ForEach-Object { Write-Host $_ }
    if ($code -ne 0 -or @($out | Where-Object { $_ -match '^Index:\s*\d+' }).Count -ne 1 -or ($out -join ' ') -notmatch 'HackRF One') {
        throw 'Exactly one HackRF One must be detected. Disconnect other SDRs and select HackRF mode on your H2.'
    }
    $board = [regex]::Match(($out -join "`n"), '(?m)^Board ID Number:\s*(2|4)\b')
    if (!$board.Success) { throw 'Unrecognised HackRF One board ID; do not flash.' }
    return [int]$board.Groups[1].Value
}
function Backup {
    $boardId = HackRFCheck
    # Bundled hackrf_spiflash defaults to 2 MiB for OG board ID 2, 1 MiB for R9 ID 4.
    # Read the entire tool-addressable range because SPI erase affects the whole flash.
    $backupSize = 1048576
    if ($boardId -eq 2) { $backupSize = 2097152 }
    $dir = Join-Path $root 'backups'
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    $dest = Join-Path $dir ('H2-' + (Get-Date -Format yyyyMMdd-HHmmss) + '.bin')
    if (Test-Path $dest) { throw 'Backup destination already exists.' }
    $exe = Tool 'hackrf_spiflash.exe'
    Write-Host "Reading $backupSize bytes from SPI flash..."
    & $exe -l $backupSize -r $dest
    $readExit = $LASTEXITCODE
    $actual = 0
    if (Test-Path -LiteralPath $dest -PathType Leaf) { $actual = (Get-Item -LiteralPath $dest).Length }
    if ($readExit -ne 0 -or $actual -ne $backupSize) { throw "Backup failed: exit $readExit, read $actual of $backupSize bytes. Do not flash." }
    (HashFile $dest) + '  ' + [IO.Path]::GetFileName($dest) | Out-File ($dest + '.sha256') -Encoding ascii
    Write-Host "Saved verified $backupSize-byte backup: $dest"
}
function CheckedImage($name, $size) {
    $path = Join-Path $firmware $name
    $manifest = Join-Path $firmware 'SHA256SUMS.txt'
    if (!(Test-Path $path) -or !(Test-Path $manifest)) { throw 'Image or SHA256 manifest missing. Use complete build artifact.' }
    if ($size -gt 0 -and (Get-Item $path).Length -ne $size) { throw 'Unexpected firmware image size.' }
    $match = @(Get-Content $manifest | Where-Object { $_ -match ('^[0-9a-fA-F]{64}\s+\*?' + [regex]::Escape($name) + '$') })
    if ($match.Count -ne 1) { throw 'Missing or ambiguous firmware checksum.' }
    $expected = ($match[0] -split '\s+')[0].ToLowerInvariant()
    if ((HashFile $path) -ne $expected) { throw 'Firmware checksum mismatch.' }
    return $path
}
function LoadDFU {
    Write-Host 'Disconnect other DFU devices. Hold DFU, tap RESET, release DFU.'
    if ((Read-Host 'Type RAM to load temporary firmware; otherwise cancel') -cne 'RAM') { return }
    $path = CheckedImage 'hackrf_usb.dfu' 0
    $exe = Tool 'dfu-util-static.exe'
    $list = @(& $exe -l 2>&1 | ForEach-Object { $_.ToString() })
    $list | ForEach-Object { Write-Host $_ }
    if (@($list | Where-Object { $_ -match 'Found DFU.*1fc9:000c' }).Count -ne 1) { throw 'Exactly one LPC DFU target required.' }
    & $exe --device 1fc9:000c --alt 0 --download $path
    Start-Sleep -Seconds 5
    [void](HackRFCheck)
    Write-Host 'RAM firmware confirmed. No SPI flash write performed.'
}
function Flash {
    PackageIdentity
    $path = CheckedImage 'frankenfox_hackrf.bin' 1048576
    Write-Host 'EXPERIMENTAL H2 firmware. Requires matching SD files; not hardware-validated.'
    Write-Host 'Select HackRF mode on the device first, or use RAM recovery.'
    Backup
    if ((Read-Host 'Type FLASH to overwrite firmware permanently; otherwise cancel') -cne 'FLASH') { Write-Host 'Cancelled.'; return }
    [void](HackRFCheck)
    $exe = Tool 'hackrf_spiflash.exe'
    & $exe -R -w $path
    if ($LASTEXITCODE -ne 0) { throw 'Flash command failed. Use DFU recovery, not repeated blind writes.' }
    Write-Host 'Flash utility reported success. Confirm device boot, screen, RX and USB manually.'
}
while ($true) {
    Write-Host ''
    Write-Host ('=== FrankenFox SDR ' + $releaseName + ' | H2 engineering tools ===') -ForegroundColor Cyan
    Write-Host '1. Serial identification and diagnostics (read-only)'
    Write-Host '2. HackRF USB identification'
    Write-Host '3. Backup full tool-addressable SPI flash'
    Write-Host '4. Temporary RAM recovery via DFU'
    Write-Host '5. Flash experimental FrankenFox firmware (backup required)'
    Write-Host '6. Verify downloaded firmware package (read-only)'
    Write-Host '0. Exit'
    $c = Read-Host 'Choice'
    if ($c -eq '0') { break }
    try {
        switch ($c) {
            '1' { Diagnostics }
            '2' { [void](HackRFCheck) }
            '3' { Backup }
            '4' { LoadDFU }
            '5' { Flash }
            '6' { PackageIdentity }
            default { Write-Host 'Unknown option.' }
        }
    } catch { Write-Host $_.Exception.Message -ForegroundColor Red }
}
