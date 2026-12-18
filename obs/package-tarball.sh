#!/bin/bash
# package-tarball.sh -- repackage ONE built Linux output tree of the
# unified Chromium build as a portable, per-architecture tarball.
#
# The Linux build is a single build (see build/LTS.md). This script
# does not build anything and there are no per-architecture build
# variants: it only wraps the binaries that were built for the
# architecture of the tree it is given. Display resolution and other
# device differences are runtime settings, never packaging inputs.
#
# Usage:
#   package-tarball.sh <chromium-out-dir> <version> <commit> <arch> <dest-dir>
# Example:
#   package-tarball.sh out/lin64 150.0.7871.290 abc1234 x86_64 ./dist
#
# Output (release naming rule, 2026-12-11):
#   fluorite-<version>-<commit>-linux-<arch>.tar.xz
set -euo pipefail

OUT_DIR="${1:?out dir required}"
VERSION="${2:?version required}"
COMMIT="${3:?commit required}"
ARCH="${4:?arch required}"
DEST="${5:-.}"

STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
APP="$STAGE/fluorite"
mkdir -p "$APP"

# The runtime layout Chromium expects: the chrome binary plus its
# resources, locales, snapshot blobs and helper binaries, side by side.
for f in chrome chrome_sandbox chrome_crashpad_handler \
         icudtl.dat resources.pak chrome_100_percent.pak \
         chrome_200_percent.pak v8_context_snapshot.bin \
         snapshot_blob.bin angledata locales libEGL.so libGLESv2.so \
         libvk_swiftshader.so libvulkan.so.1 vk_swiftshader_icd.json; do
  if [ -e "$OUT_DIR/$f" ]; then
    cp -a "$OUT_DIR/$f" "$APP/"
  fi
done
# ANGLE / SwiftShader subtrees are optional; copy when present.
for d in angledata; do
  [ -d "$OUT_DIR/$d" ] && cp -a "$OUT_DIR/$d" "$APP/" || true
done

# Launcher wrapper: self-contained (Flatpak-like) -- everything is
# resolved relative to the extracted directory, no distro paths.
cat > "$APP/fluorite" <<'EOF'
#!/bin/sh
# Fluorite launcher -- runs the bundled binaries from this directory.
DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export LD_LIBRARY_PATH="$DIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$DIR/chrome" --disable-gpu-sandbox=false "$@"
EOF
chmod +x "$APP/fluorite"
# The binary itself is also present as ./chrome inside the bundle.

mkdir -p "$DEST"
TARBALL="$DEST/fluorite-$VERSION-$COMMIT-linux-$ARCH.tar.xz"
tar -C "$STAGE" -cJf "$TARBALL" fluorite
echo "wrote $TARBALL"
