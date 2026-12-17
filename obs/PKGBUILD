# Maintainer: Natalie (AcreetionOS) <natalie@acreetionos.org>
#
# Fluorite -- the Linux output of the one unified Chromium LTS build,
# for the Arch repository of home:Sprungle/Fluorite_Chromium_Browser
# on the openSUSE Build Service.
#
# ONE build, same as everywhere else: pinned LTS Chromium + the
# Fluorite patch stack. The Arch package is a TRANSPORT (OBS only
# publishes repository packages); the ship format inside it is the
# portable per-architecture tarball produced by package-tarball.sh,
# plus the unpacked tree under /opt/fluorite. See obs/README.md in
# the Fluorite repo.
#
# NOTE on placement: this package is SCM-synced (_scmsync) from
# github.com/spivanatalie64/fluorite, so this file must land at the
# package source root to be seen as the build description for the
# Arch target. In the GitHub repo it is kept in obs/ for tidiness;
# when submitting via osc, place it at the package root.
pkgname=fluorite-chromium-browser
pkgver=150.0.7871.290
pkgrel=1
pkgdesc="Fluorite -- Chromium LTS browser (portable tarball build)"
arch=('x86_64' 'aarch64')
url="https://github.com/spivanatalie64/fluorite"
license=('BSD' 'LGPL')
depends=('nss' 'alsa-lib' 'gtk3' 'libdrm' 'mesa')
makedepends=('ninja' 'nodejs' 'python' 'clang' 'lld' 'gn')
source=("chromium-$pkgver.tar.xz"
        "fluorite-patches.tar.gz"
        "cromite.gn_args"
        "package-tarball.sh"
        "RELEASE")
sha256sums=('SKIP' 'SKIP' 'SKIP' 'SKIP' 'SKIP')

prepare() {
  cd "chromium-$pkgver"
  while read -r P; do
    case "$P" in *.patch) ;; *) continue;; esac
    patch -p1 --forward --ignore-whitespace < "$srcdir/../fpatches/$P" || return 1
  done < "$srcdir/cromite_patches_list.txt" 2>/dev/null || true
}

build() {
  cd "chromium-$pkgver"
  case "$CARCH" in
    x86_64)  CPU=x64 ;;
    aarch64) CPU=arm64 ;;
  esac
  gn gen out/lin --args="target_os=\"linux\" $(cat "$srcdir/cromite.gn_args") target_cpu=\"$CPU\""
  ninja -C out/lin chrome chrome_sandbox
}

package() {
  cd "chromium-$pkgver"
  mkdir -p "$pkgdir/opt/fluorite"
  cp -a out/lin/chrome out/lin/chrome_sandbox out/lin/*.pak \
        out/lin/*.dat out/lin/*.bin out/lin/locales \
        "$pkgdir/opt/fluorite/" 2>/dev/null || true
  for so in libEGL.so libGLESv2.so libvk_swiftshader.so libvulkan.so.1; do
    [ -e "out/lin/$so" ] && cp -a "out/lin/$so" "$pkgdir/opt/fluorite/" || true
  done
  mkdir -p "$pkgdir/usr/share/fluorite/dist"
  bash "$srcdir/package-tarball.sh" out/lin "$pkgver" obs "$CARCH" \
       "$pkgdir/usr/share/fluorite/dist"
}
