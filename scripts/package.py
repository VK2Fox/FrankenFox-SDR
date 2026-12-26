"""Package actual 1 MiB firmware, matching SD files, tools and checksums."""
import hashlib
import struct
import pathlib
import shutil
import sys
import tarfile
import zipfile
from splash_art import generate_splashes

ROOT = pathlib.Path(__file__).resolve().parents[1]
release = "v0.10.0-alpha.1"
embedded = "v3.0.0-ff.0.10.0"
display = "FF 0.10.0"
prefix = f"FrankenFox-SDR-{release}"
src, dist = map(lambda s: pathlib.Path(s).resolve(), sys.argv[1:])
dist.mkdir(parents=True, exist_ok=True)
build = src / "build"
binary = build / "firmware/portapack-mayhem-firmware.bin"
if binary.stat().st_size != 1048576:
    raise SystemExit("Firmware is not the expected 1 MiB image")
if embedded.encode() not in binary.read_bytes() or display.encode() not in binary.read_bytes():
    raise SystemExit("Wrong firmware version or visible version identifier")
stage = dist / "manager"
stage.mkdir(exist_ok=True)
fw = stage / "firmware"
fw.mkdir(exist_ok=True)
shutil.copy2(binary, fw / "frankenfox_hackrf.bin")
shutil.copy2(build / "hackrf/firmware/hackrf_usb/hackrf_usb.dfu", fw / "hackrf_usb.dfu")
shutil.copytree(src / "flashing/utils", stage / "utils", dirs_exist_ok=True)
shutil.copytree(src / "flashing/driver", stage / "driver", dirs_exist_ok=True)
for tool in (ROOT / "tools").glob("FrankenFox-Manager.*"):
    shutil.copy2(tool, stage)
shutil.copy2(ROOT / "tools/FrankenFox-Workbench.html", stage)
shutil.copy2(ROOT / "tools/FrankenFox-HamHub.html", stage)
shutil.copy2(ROOT / "README.md", stage)
shutil.copy2(ROOT / "docs/MESH_RADIO.md", stage)
shutil.copy2(ROOT / "LICENSE", stage)
(fw / "SHA256SUMS.txt").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(fw.iterdir()) if p.suffix in (".bin", ".dfu")), encoding="ascii")
release_info = f"Release={release}\nEmbeddedVersion={embedded}\nDisplayVersion={display}\n"
(stage / "RELEASE.txt").write_text(release_info, encoding="ascii")
sd = dist / "sdcard"
# The new firmware uses only FFSPLASH and ffboot.bmp, so legacy startup
# images can remain on the user's card without appearing on FrankenFox.
shutil.copytree(src / "sdcard", sd, dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("SPLASH", "splash.bmp"))
generate_splashes(src, sd)
(sd / "FF_RELEASE.txt").write_text(release_info, encoding="ascii")
apps = sd / "APPS"
apps.mkdir(exist_ok=True)
for p in list((build / "firmware/application").glob("*.ppma")) + list((build / "firmware/standalone").glob("*/*.ppmp")):
    shutil.copy2(p, apps)
ppma = list(apps.glob("*.ppma"))
if not ppma:
    raise SystemExit("Missing external application build output")
# The upstream CMake expression hashes the version plus echo's newline.
# Cortex-M external app headers begin with two 32-bit pointers, then
# uint32 header_version and app_version. Fail before packaging mixed apps.
expected_version = int(hashlib.md5((embedded + "\n").encode()).hexdigest()[:8], 16)
for app in ppma:
    with app.open("rb") as f:
        header = f.read(16)
    if len(header) != 16 or struct.unpack_from("<II", header, 8) != (3, expected_version):
        raise SystemExit(f"Outdated or malformed external app: {app.name}")
for required in ("foxhunt_rx.ppma", "ff_field_tools.ppma", "ff_repeaters.ppma", "ff_digital_sync.ppma", "ff_pager_activity.ppma", "ff_mesh_survey.ppma"):
    if not (apps / required).is_file():
        raise SystemExit(f"Required SD application missing: {required}")
updates = sd / "FIRMWARE"
updates.mkdir(exist_ok=True)
shutil.copy2(binary, updates / "frankenfox_hackrf.bin")
shutil.copy2(build / "firmware/portapack-mayhem_OCI.ppfw.tar", updates / "frankenfox_hackrf.ppfw.tar")
for directory, name in [(stage, f"{prefix}-H2-manager.zip"), (sd, f"{prefix}-H2-SD-no-map.zip")]:
    with zipfile.ZipFile(dist / name, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(directory.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(directory))
# The exact patched source and submodules (no build outputs nor .git metadata).
def source_filter(info):
    if any(part in {".git", "build"} for part in pathlib.PurePosixPath(info.name).parts):
        return None
    return info
with tarfile.open(dist / f"{prefix}-corresponding-source.tar.gz", "w:gz") as t:
    t.add(src, arcname="upstream", filter=source_filter)
    for name in ("patches", "scripts", "tools", "docs", "tests", "README.md", "LICENSE"):
        t.add(ROOT / name, arcname=f"frankenfox/{name}")
