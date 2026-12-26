"""Package actual 1 MiB firmware, matching SD files, tools and checksums."""
import hashlib
import pathlib
import shutil
import sys
import tarfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
src, dist = map(lambda s: pathlib.Path(s).resolve(), sys.argv[1:])
dist.mkdir(parents=True, exist_ok=True)
build = src / "build"
binary = build / "firmware/portapack-mayhem-firmware.bin"
if binary.stat().st_size != 1048576:
    raise SystemExit("Firmware is not the expected 1 MiB image")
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
shutil.copy2(ROOT / "README.md", stage)
shutil.copy2(ROOT / "LICENSE", stage)
(fw / "SHA256SUMS.txt").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(fw.iterdir()) if p.suffix in (".bin", ".dfu")), encoding="ascii")
sd = dist / "sdcard"
shutil.copytree(src / "sdcard", sd, dirs_exist_ok=True)
apps = sd / "APPS"
apps.mkdir(exist_ok=True)
for p in list((build / "firmware/application").glob("*.ppma")) + list((build / "firmware/standalone").glob("*/*.ppmp")):
    shutil.copy2(p, apps)
if not list(apps.glob("*.ppma")):
    raise SystemExit("Missing external application build output")
updates = sd / "FIRMWARE"
updates.mkdir(exist_ok=True)
shutil.copy2(binary, updates / "frankenfox_hackrf.bin")
shutil.copy2(build / "firmware/portapack-mayhem_OCI.ppfw.tar", updates / "frankenfox_hackrf.ppfw.tar")
for directory, name in [(stage, "FrankenFox-SDR-H2-manager.zip"), (sd, "FrankenFox-SDR-H2-SD-no-map.zip")]:
    with zipfile.ZipFile(dist / name, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(directory.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(directory))
# The exact patched source and submodules (no build outputs nor .git metadata).
def source_filter(info):
    if any(part in {".git", "build"} for part in pathlib.PurePosixPath(info.name).parts):
        return None
    return info
with tarfile.open(dist / "FrankenFox-SDR-corresponding-source.tar.gz", "w:gz") as t:
    t.add(src, arcname="upstream", filter=source_filter)
    for name in ("patches", "scripts", "tools", "README.md", "LICENSE"):
        t.add(ROOT / name, arcname=f"frankenfox/{name}")
