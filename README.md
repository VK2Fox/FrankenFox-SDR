# FrankenFox SDR
Experimental RF field toolkit for HackRF One / PortaPack H2 by VK2Fox.

**v0.10.0 HamHub integration (alpha.1) — experimental.** Uses Mayhem v3.0.0
(commit `93e59c888f745a93899343cf7fc4784e124113f3`) as the upstream source.
## HamHub integration (new in v10)
Open **FrankenFox-HamHub.html** from the manager ZIP in a Web Serial capable
Chromium browser, or use HamHub's authenticated Engineering > SDR Device Manager
preview. Boot the H2 normally, close PuTTY/other serial tools, then select Connect
H2. USB VID/PID must be 1D50:6018; the browser must also confirm the PortaPack
Application response. The tool uses only info, sysinfo, radioinfo and applist
to show a local snapshot, version match and reported compatible SD apps. App
inventory checks header compatibility reported by the device, not app execution.
RX target is configured frequency, not proof of live reception.

Windows 7/unsupported browsers: run the bundled native manager and choose option
1; import its saved logs/diagnostics-*.txt into the page. The native manager now
attempts the app list separately; a missing inventory does not prevent saving
other diagnostics. Download or clear a snapshot explicitly. No device data is
uploaded, no automatic polling or writes take place, and firmware flashing and
backups remain in the native manager. Physical USB testing of the new browser
workflow is pending. No mesh radio companion bridge is included.

## Mesh Survey (retained from v9)
Receive > Mesh Survey reuses the existing capture DSP to display live relative
channel peak-power reports, session peak, above-threshold report count and
fraction. Threshold is adjustable; retuning or changing RF gain/threshold resets
the session and skips three settling reports. The fixed 750 kS/s sample rate is
not an exact RF-channel filter bandwidth. Results are uncalibrated and are
neither packet counts nor airtime/duty-cycle measurements. No data recording,
message decoding, protocol identification or TX is implemented.

Preset centres: MeshCore AU Mid 915.075 MHz, Narrow 916.575 MHz, Wide
915.800 MHz; generic AU 915/433 band centres. For Meshtastic, tune manually to
your own node's configured centre frequency. For a broader scan use Spectrum
(Looking Glass) and select FF_AU_MESH / AU Mesh 915 (915–928 MHz).
See [Mesh radio feasibility](docs/MESH_RADIO.md) for sources and next steps.
Native MeshCore and Meshtastic firmware are not installable as H2 apps as-is.

## FrankenFox splash screens
The early boot logo remains in firmware. The optional startup screen now uses
three original 240x304 RGB BMP designs with the FrankenFox fox mark and
wordmark: Blue (default), Amber and Green. Copy the matching SD package to
the card. Firmware reads /ffboot.bmp for the selected splash and /FFSPLASH for
random selection. The legacy /splash.bmp and /SPLASH are ignored, so existing
Mayhem files no longer appear, even on an older card. If no valid image is
available, the embedded logo is used. Existing user preference for Show splash
is preserved.

To choose an image: More Apps > Settings > Splash settings > Select pict.,
open a BMP and press Right. To randomise, enable Random splash on boot and
Save. Back up /ffboot.bmp before overwriting a custom selection on later updates.
The images are generated reproducibly from the firmware logo by
scripts/splash_art.py. No additional full-screen images consume SPI flash.

## Digital Radio preview (retained from v7)
- Receive > Digital ID: experimental live 4800-symbol/s DMR and P25 Phase 1 C4FM outer-symbol sync candidate detector. A protocol is labelled likely only on repeat hits within 2 seconds. Tune manually to an authorized test signal. No voice, talkgroups, IDs, trunking, payload, encrypted decoding or P25 Phase 2 support. Identification may miss or misclassify signals and requires RF validation on H2.
- Receive > Pager Activity: counts POCSAG batches, sync and bitrate only, without rendering addresses/messages, saving a log or forwarding data over serial. The existing POCSAG receiver is unchanged.
- APRS monitor: session packet counter and explicit opt-in logging checkbox. Logging is disabled on fresh settings; the existing station list and map remain available.
- Battery code and home layout are unchanged from v0.6.0.

New SD-based Field Tools: antenna starting lengths, wavelength, power after cable loss, SWR reflection, and 6m/2m/70cm reference ranges and calling presets. AU Radio > Repeaters searches imported analog FM repeater lists by callsign/location/state and band; use the PC Workbench to export a filtered WIA list (no database bundled). The Fox Hunt app displays current and resettable peak relative dB with existing history; audible strength is deferred. Battery diagnostics rescan supported sensors on opening; NO SENS means no supported sensor detected, BAT N/A means a sensor has no valid reading. No software-only estimate is invented.

The H2 home menu presents ten spaced tiles: Receive, AU Radio, Fox Hunt, Scanner, Spectrum, Capture, RF Workbench, More Apps, Battery, and HackRF. AU Radio and RF Workbench are registered once on Home, rather than duplicated in Receive/RF Tools, to reduce flash usage; their app IDs remain unchanged. More Apps groups RF Tools, Settings, Transceiver, Transmit, Replay, Games, and external apps previously on Home. The footer reads FF 0.10.0 and the About screen identifies FrankenFox v0.10.0. The USB shell retains the Mayhem base version prefix and reports v3.0.0-ff.0.10.0 in full. The default theme slot now uses a high-contrast navy/cyan FrankenFox Blue palette; other existing theme choices remain available. Legacy default grey menu colour renders as blue without rewriting saved settings. The change also adds project identification to About. The embedded titlebar and early boot screen display an original FrankenFox SDR pixel logo (cyan on the splash). Remaining application command names, USB protocol, hardware drivers and CPLD code are retained. The legacy TouchTune jukebox remote/transmit app (including its jamming function) is excluded from this 1 MiB H2 build to reclaim flash space; no other application is intentionally removed. This is not a new DSP engine or a verified TX lockout.

## Fox Hunt and battery
Home > Fox Hunt launches the existing receive-only foxhunt_rx.ppma app from
the matching SD package. Home > Battery always opens diagnostics and requests an I2C rescan. The footer shows NO SENS if unsupported, BAT N/A if no valid reading has arrived, BAT~ for a voltage-derived approximate percentage, and + when charging
is reported. MAX17055 and ADS1110 are the existing supported battery sensors;
H2 hardware varies and firmware alone cannot measure an unconnected battery.
The home footer keeps time but omits the date to make room for the meter.
The SD package excludes legacy Mayhem splash graphics; the new splash paths
mean you can retain the old files for rollback.
All .ppma files in the release are checked for the exact embedded version.
Replace the entire APPS folder with the matching release after backing it up;
direct shortcuts reject incompatible applications instead of running them.

## Australian radio quick access
Open AU Radio from Home for quick NFM receive tuning on 52.525, 146.500 and
439.000 MHz. AU Channels opens the FF_AU_CALLS category on SD (five receive
presets, including 2m and 6m APRS). These are frequency entries, not new
decoders. Scanner and Freqman can use this category. Band Ranges opens Looking
Glass: choose AU 6m, AU 2m or AU 70cm from its preset selector.

Favourites opens or creates FF_FAVOURITES.TXT in /FREQMAN without truncating
an existing file. Add/edit entries there or use the existing frequency save
dialog and select FF_FAVOURITES. This personal file is deliberately excluded
from release packages. Back up the card before any update; protect all personal
files and recordings. Copy the matching SD files, including the two new FF_AU
preset files, from the release.

Reference: [WIA Australian Amateur Radio Band Plan, February 2026](https://www.wia.org.au/members/bandplans/data/).
These are reception conveniences, not permission to transmit.

## RF Workbench
Open FrankenFox-Workbench.html (included in the manager ZIP) in a browser.
It works locally without a server or Web Serial. Download the official WIA
repeater CSV from https://www.wia.org.au/members/repeaters/data/ and select the
correct repeater OUTPUT frequency, mode and callsign/location columns. Filter
and export up to 150 unique explicitly analog output frequencies per list as
FF_AU_REPEATS.TXT into /FREQMAN on the SD card. The on-device AU Radio > Repeaters
shortcut searches that imported list by band and text. The full live WIA file is not bundled;
digital directory entries can be searched but are not decoded. Real WIA CSV
headers were not retrievable during implementation; manual column mapping is
provided and tested with synthetic CSV, not the live directory.

The offline workbench includes three VHF/UHF band shortcuts, wavelength and
antenna length estimation, dBm-to-watts, and activity-log summaries. Home >
RF Workbench opens existing antenna length, new FF Field Tools, Recon, Looking Glass
and file manager apps. The original calculator remains in RF Tools. Existing APRS decoding is retained; fresh defaults use
Australia and AU6/AU7 select 52.050/439.100 MHz respectively. Back up and use
matching SD apps. With Recon autosave enabled (not Scanner mode), each new
lock also attempts to append RTC timestamp, frequency Hz and relative dB
to /LOGS/FF_RF_ACTIVITY.CSV. No audio or message payload is included. Load the
log in the workbench to group activity by frequency and filter/export.
The log uses device RTC and uncalibrated receiver readings. USB control stays
in the existing native manager; the browser page is file-only.

## Selected app development backlog
- **v0.5 preview:** repeater CSV import, basic band explorer, antenna/RF
  calculations, frequency activity logging/survey, Australian APRS preset
  enhancements, local device-file workspace. No new protocol decoders.
- **Next:** satellite pass predictions and Doppler tools, POCSAG user interface
  and authorized test logging, band detail, repeater location and distance
  search, live opt-in HamHub integration.
- **Research:** expanded digital modulation identification, DMR and P25 receive
  signalling beyond sync detection, benchmark baseband CPU/RAM on H2 with known test signals.
  Real-time voice decode is not promised. No encrypted traffic decoding.

## Build
GitHub Actions runs the pinned upstream Docker toolchain with a 1 MiB firmware
limit. It packages the actual image, matching external apps and SD files,
Windows USB tools, a native PowerShell manager, SHA-256 manifest and corresponding
source. The SD archive omits the optional full world map. On Linux with Git and
Docker, run `bash scripts/build.sh`. The workflow uploads artifacts and publishes the verified packages as an
experimental prerelease, not a stable release. Do not flash unless the build succeeded and the package is complete.

## Windows 7 / H2
Extract the versioned manager ZIP into a new folder, not over an older
installation. Run FrankenFox-Manager.bat from that folder. The title shows
v0.10.0-alpha.1. Option 6 checks the package manifest, SHA-256, and embedded
version without connecting to the H2. Option 5 repeats those checks before
the existing backup and flash process. After restart, normal-mode option 1
compares serial info with the expected version. Copy the matching versioned
SD archive onto your backed-up card; FF_RELEASE.txt identifies that archive.
If using a saved nondefault theme, choose FrankenFox Blue from More Apps >
Settings > UI theme. User-selected alternate themes are not overwritten.
Review the manager script before running. The launcher applies a process-only
PowerShell execution policy for compatibility; it does not change system policy.
Manager hotfix: use older .NET-compatible SHA-256 cleanup (Close/Clear), preserving
checksum verification. The backup also uses the bundled utility's full read range
for the detected board ID and validates its exit status and byte count before writing.
Use the complete v0.10.0 manager and SD packages together; do not mix versions.
Close PuTTY and browser serial tabs. Normal mode (1D50:6018) uses USB Serial CDC;
HackRF mode (1D50:6089) and LPC DFU (1FC9:000C) use WinUSB.
The manager uses PowerShell 2.0-compatible syntax, not browser Web Serial.
It offers read-only serial diagnostics, USB identification, full tool-addressable SPI flash
backup (2 MiB for board ID 2, 1 MiB for board ID 4), temporary RAM recovery and explicitly confirmed flashing. One H2 owner confirmed backup, flash and normal reboot with v0.1 and the updated manager on Windows 7, and confirmed v0.2 branding. The v0.3 interface received positive owner feedback. The v0.5 additions have not yet been physically tested. If needed, use the proven official Mayhem batch file
and original release to recover. Verify the COM port belongs to the H2.

Backup the SD card separately. To restore the original firmware use the
official release or verified backup with matching tools. Do not write CPLDs.
Extract the matching SD archive onto a backed-up FAT32 card; never overwrite
existing user recordings or configuration without a backup.

## Next development
- H2 boot/cold reset, RF RX, USB and SD hardware acceptance tests.
- Validate AU Radio, tuning, SD preset selection, favourites preservation and consistent RF controls.
- Saved scans, RF analysis and a HamHub management interface.
- Digital receive feasibility and processor budget tests; no promise of voice decoding.

## License and attribution
GPL-3.0, see LICENSE. Based on [PortaPack Mayhem](https://github.com/portapack-mayhem/mayhem-firmware)
and its upstream PortaPack/HackRF contributors; all existing notices remain.
Upstream is pinned and patches are provided here; the build also archives the
corresponding source and submodules. The project is independent of Mayhem.
