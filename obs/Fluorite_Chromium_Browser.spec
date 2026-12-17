#
# Fluorite -- the Linux output of the one unified Chromium LTS build.
#
# This spec builds Chromium once, from the pinned LTS source, with the
# Fluorite patch stack. There are no per-distro or per-target variants
# of this build: OBS compiles the same build for each architecture it
# schedules (x86_64, aarch64), and the result is repackaged -- not
# rebuilt -- as a portable tarball per architecture.
#
# SHIP FORMAT: the tarball, not the RPM. OBS's publishing model only
# hands out RPM/DEB repository artifacts, so the RPM here is a
# transport vehicle: its payload is the portable tree under
# /opt/fluorite plus the ready-made tarball in
# /usr/share/fluorite/dist/. Download the RPM for your architecture,
# extract the .tar.xz from it (rpm2cpio), and ship/extract that --
# it runs on any distro. See obs/README.md.
#
# Version must match build/RELEASE in the Fluorite repo (the GitHub
# build-unified workflow lints this).
#
Name:           Fluorite_Chromium_Browser
Version:        150.0.7871.290
Release:        0
Summary:        Fluorite -- Chromium LTS browser (portable tarball build)
License:        BSD-3-Clause AND LGPL-2.1-or-later
URL:            https://github.com/spivanatalie64/fluorite
Source0:        chromium-%{version}.tar.xz
Source1:        fluorite-patches.tar.gz
Source2:        cromite.gn_args
Source3:        package-tarball.sh
Source4:        RELEASE
BuildRequires:  gcc-c++
BuildRequires:  ninja
BuildRequires:  nodejs
BuildRequires:  python3
BuildRequires:  pkgconfig(gtk+-3.0)
BuildRequires:  pkgconfig(nss)
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libva)
BuildRequires:  xz
Requires:       nss
Requires:       alsa-lib

# Chromium needs far more disk/RAM than a normal package; _constraints
# in this directory tells OBS to only schedule compliant workers.
ExclusiveArch:  x86_64 aarch64

%description
Fluorite is the AcreetionOS Chromium browser: one unified build pinned
to the Chromium LTS channel, with the Cromite patch stack. This package
is the Linux output of that build, packaged as a portable,
self-contained tarball per architecture (Flatpak-like in spirit: no
distro-specific integration). Display resolution and device
differences are runtime settings, not build variants.

%prep
%setup -q -n chromium-%{version}
# Apply the unified patch stack (same list the GitHub builds use).
mkdir -p %{_builddir}/fpatches
tar -xzf %{SOURCE1} -C %{_builddir}/fpatches
while read -r P; do
  case "$P" in *.patch) ;; *) continue;; esac
  patch -p1 --forward --ignore-whitespace < "%{_builddir}/fpatches/$P"
done < %{_builddir}/fpatches/cromite_patches_list.txt

%build
cp %{SOURCE2} gn_args.txt
%ifarch x86_64
CPU=x64
%endif
%ifarch aarch64
CPU=arm64
%endif
gn gen out/lin --args="target_os=\"linux\" $(cat gn_args.txt) target_cpu=\"$CPU\""
ninja -C out/lin chrome chrome_sandbox

%install
mkdir -p %{buildroot}/opt/fluorite
cp -a out/lin/chrome out/lin/chrome_sandbox out/lin/*.pak \
      out/lin/*.dat out/lin/*.bin out/lin/locales \
      %{buildroot}/opt/fluorite/ 2>/dev/null || true
for so in libEGL.so libGLESv2.so libvk_swiftshader.so libvulkan.so.1; do
  [ -e out/lin/$so ] && cp -a out/lin/$so %{buildroot}/opt/fluorite/ || true
done
# Repackage this same build as the portable per-arch tarball.
mkdir -p %{buildroot}%{_datadir}/fluorite/dist
COMMIT=$(cat %{SOURCE4} >/dev/null; echo obs)
bash %{SOURCE3} out/lin %{version} "$COMMIT" %{_host_cpu} \
     %{buildroot}%{_datadir}/fluorite/dist

%files
/opt/fluorite
%{_datadir}/fluorite/dist/*.tar.xz

%changelog
