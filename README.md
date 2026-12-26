# FrankenFox SDR
Experimental RF field toolkit for HackRF One / PortaPack H2 by VK2Fox.

**v0.3.0 interface preview — experimental.** Uses Mayhem v3.0.0
(commit `93e59c888f745a93899343cf7fc4784e124113f3`) as the upstream source.
The H2 home menu presents eight larger tiles: Receive, Scanner, Spectrum, Capture, RF Tools, Settings, More Apps, and HackRF. More Apps groups Transceiver, Transmit, Replay, Games, and external apps previously on Home. The default theme slot now uses a high-contrast navy/cyan FrankenFox Blue palette; other existing theme choices remain available. Legacy default grey menu colour renders as blue without rewriting saved settings. The change also adds project identification to About. The embedded titlebar, early boot screen and SD splash overlay now display an original FrankenFox SDR pixel logo (cyan on the splash). Original application command names, USB protocol, hardware drivers and CPLD code are retained. This is not a new DSP engine or a verified TX lockout.

## Build
GitHub Actions runs the pinned upstream Docker toolchain with a 1 MiB firmware
limit. It packages the actual image, matching external apps and SD files,
Windows USB tools, a native PowerShell manager, SHA-256 manifest and corresponding
source. The SD archive omits the optional full world map. On Linux with Git and
Docker, run `bash scripts/build.sh`. The workflow uploads artifacts and publishes the verified packages as an
experimental prerelease, not a stable release. Do not flash unless the build succeeded and the package is complete.

## Windows 7 / H2
Extract the manager ZIP; run FrankenFox-Manager.bat from the extracted folder.
Review the manager script before running. The launcher applies a process-only
PowerShell execution policy for compatibility; it does not change system policy.
Manager hotfix: use older .NET-compatible SHA-256 cleanup (Close/Clear), preserving
checksum verification. The backup also uses the bundled utility's full read range
for the detected board ID and validates its exit status and byte count before writing.
Existing alpha.1 users can replace the two manager scripts
from main in their extracted package; no firmware rebuild is required.
Close PuTTY and browser serial tabs. Normal mode (1D50:6018) uses USB Serial CDC;
HackRF mode (1D50:6089) and LPC DFU (1FC9:000C) use WinUSB.
The manager uses PowerShell 2.0-compatible syntax, not browser Web Serial.
It offers read-only serial diagnostics, USB identification, full tool-addressable SPI flash
backup (2 MiB for board ID 2, 1 MiB for board ID 4), temporary RAM recovery and explicitly confirmed flashing. One H2 owner confirmed backup, flash and normal reboot with v0.1 and the updated manager on Windows 7, and confirmed v0.2 branding. The v0.3 interface has not yet been tested on physical hardware. If needed, use the proven official Mayhem batch file
and original release to recover. Verify the COM port belongs to the H2.

Backup the SD card separately. To restore the original firmware use the
official release or verified backup with matching tools. Do not write CPLDs.
Extract the matching SD archive onto a backed-up FAT32 card; never overwrite
existing user recordings or configuration without a backup.

## Next development
- H2 boot/cold reset, RF RX, USB and SD hardware acceptance tests.
- Validate the new home and More Apps layout; consistent RF controls and Australian amateur presets.
- Saved scans, RF analysis and a HamHub management interface.
- Digital receive feasibility and processor budget tests; no promise of voice decoding.

## License and attribution
GPL-3.0, see LICENSE. Based on [PortaPack Mayhem](https://github.com/portapack-mayhem/mayhem-firmware)
and its upstream PortaPack/HackRF contributors; all existing notices remain.
Upstream is pinned and patches are provided here; the build also archives the
corresponding source and submodules. The project is independent of Mayhem.
