#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
upstream="$root/.build/upstream"
version="v3.0.0-ff.0.10.0"
pin="93e59c888f745a93899343cf7fc4784e124113f3"
mkdir -p "$root/.build"
if [[ ! -d "$upstream/.git" ]]; then
  git clone --branch v3.0.0 --depth 1 https://github.com/portapack-mayhem/mayhem-firmware.git "$upstream"
fi
[[ "$(git -C "$upstream" rev-parse HEAD)" == "$pin" ]]
git -C "$upstream" submodule update --init --recursive
# A fresh checkout is expected; repeated calls can reuse the already-applied patch.
for p in "$root"/patches/*.patch; do
  if git -C "$upstream" apply --check "$p"; then git -C "$upstream" apply "$p"
  elif ! git -C "$upstream" apply --reverse --check "$p"; then exit 1
  fi
done
# Host-side sync classifier regression; real RF validation remains separate.
g++ -std=c++17 -O2 -Wall -Wextra -I"$upstream/firmware/common" "$upstream/tools/test_ff_digital_sync.cpp" -o "$root/.build/test_ff_digital_sync"
"$root/.build/test_ff_digital_sync"
g++ -std=c++17 -O2 -Wall -Wextra -I"$upstream/firmware/common" "$upstream/tools/test_ff_mesh_survey.cpp" -o "$root/.build/test_ff_mesh_survey"
"$root/.build/test_ff_mesh_survey"
docker build -t frankenfox-sdr-build -f "$upstream/dockerfile-nogit" "$upstream"
docker run --rm -e VERSION_STRING="$version" -v "$upstream:/havoc" frankenfox-sdr-build -DFLASH_MB_SIZE=2 -DFLASH_MB_LIMIT_SIZE=1 -j2
# Archive matching source, including submodules and patch, for GPL compliance.
mkdir -p "$root/dist"
python3 "$root/scripts/package.py" "$upstream" "$root/dist"
