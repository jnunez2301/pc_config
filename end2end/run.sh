#!/usr/bin/env bash
# Tests the setup in a throwaway Fedora container. Nothing touches this machine.
#   end2end/run.sh          guided setup, dotfiles and a virtual Plasma desktop
#   end2end/run.sh system   also repositories, codecs and package names (slower)
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
marker="not system"
[[ ${1:-} == system ]] && marker=""
image=localhost/pc-config-test
podman build -q -t "$image" -f end2end/Containerfile end2end
# machine/local/ is never mounted: the setup must also work without the private files.
mounts=()
for item in pc pyproject.toml uv.lock README.md src end2end \
  machine/packages machine/config machine/home machine/home-seed machine/fallback; do
  mounts+=(-v "$PWD/$item:/repository/$item:ro")
done
# ./pc runs first, to test that it installs uv on a machine without it.
podman run --rm --security-opt label=disable "${mounts[@]}" "$image" bash -euc '
  cp -r /repository ~/pc_config
  cd ~/pc_config
  shellcheck pc end2end/run.sh
  ./pc list
  ~/.local/bin/uv run --quiet --locked pytest end2end -v -m "$1"
' bash "$marker"
