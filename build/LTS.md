# Unified Chromium LTS build -- Fluorite

Directed by Natalie, 2026-12-16.

## One build, everything included

There is exactly ONE Chromium build here:

- one source tree: Chromium at the pinned LTS version in `build/RELEASE`
- one patch stack: `build/patches/` + `build/cromite_patches_list.txt`
- one set of GN args: `build/cromite.gn_args` (it already carries
  per-target sections for android / win / linux)

The platform outputs -- Android, Linux, Windows, macOS -- are just
target settings (`target_os` / `target_cpu`) applied to that same build.
They are not separate build projects and not separate builds. Display
resolution and other device differences are runtime settings, never
build variants.

There is no iOS build and there never will be one in this pipeline
(WebKit is not worth it -- Natalie's words, 2026-12-16).

## The LTS pin

- Channel: Chromium **LTS** (Long Term Support). NOT Stable, NOT
  Extended Stable (Extended Stable is a different channel; it was
  M156 when this was written and is not what we track).
- Pinned version: see `build/RELEASE`.
- Pin verified 2026-12-16 against Google's VersionHistory API --
  `GET https://versionhistory.googleapis.com/v1/chrome/platforms/all/channels/lts/versions/all/releases?filter=endtime=none`
  returned exactly one serving LTS release: **150.0.7871.290**
  (serving since 2026-11-24). Cross-checked against the Chrome
  Releases blog ("Long Term Support Channel Update for ChromeOS --
  A new LTS-150 version 150.0.7871.290", 2026-11-27) and the CEF
  branch table (LTS = M150 / branch 7871, supported to ~2027-04-13).
- LTS mechanics: the milestone only changes about every 6 months
  (next LTS is expected at M160). Inside the pinned branch, Google
  ships security-only point releases (150.0.7871.x). Those are what
  the Security Layer tracks now -- see
  `.github/workflows/security-layer.yaml`.
- A milestone change of the LTS channel itself is a deliberate,
  manual decision (Security Watch), never an automatic jump.

## Pipeline architecture (final, directed 2026-12-16 ~22:20 PT)

Natalie's words: "OBS does all of the building and compiling, then
on github it repackages for the other OSes."

1. **OBS compiles everything.** The unified build is compiled on the
   openSUSE Build Service, package `home:Sprungle /
   Fluorite_Chromium_Browser`, recipe in `obs/`. Linux is the first
   output; the Linux build is ONE build, and its per-architecture
   tarballs (x86_64, aarch64) are a repackaging of it, not separate
   builds.
2. **GitHub only repackages.** `.github/workflows/repackage.yaml`
   polls the OBS API for that package's build status for the pinned
   LTS version. Only on `succeeded` does it download the OBS output
   and repackage it for the other OSes. If the OBS build fails,
   nothing is repackaged and nothing is compiled as a fallback --
   GitHub does no building/compiling at all under this architecture.
3. The old GitHub container pipeline (`build-fluorite.yaml`) and the
   short-lived native-runner draft (`build-unified.yaml`, written and
   removed the same evening) are superseded by this architecture.
   `build-fluorite.yaml` is left in place as legacy until Natalie
   says to delete it; do not dispatch it for new builds.

### What repackaging can and cannot produce (flagged, not faked)

- **Linux**: the OBS output itself (per-arch tarball). ✔
- **Android**: repackaging works IF OBS compiles the Android output
  first (same unified build, `target_os=android`, on OBS's Linux
  workers -- an OBS package that does not exist yet). GitHub's part
  is then zipalign + signing + release naming. ✔ once that OBS
  package exists.
- **Windows / macOS**: CANNOT be produced by repackaging. OBS
  workers are Linux machines and the compiled output is Linux ELF
  binaries; a Windows `chrome.exe` (PE, Windows SDK) and a macOS
  `Chromium.app` (Mach-O, macOS SDK) are different compiled
  binaries. Zipping ELF binaries would not be a Windows/macOS
  build. These two outputs are flagged for Natalie's decision --
  they need a compiler that can target them, which is outside the
  OBS-compiles / GitHub-repackages architecture as directed.

## Release naming

Personal releases, going forward (Natalie's rule, 2026-12-11):
`<name>-<version>-<commit>.<ext>`, e.g.
`fluorite-150.0.7871.290-<shortcommit>.apk`,
`fluorite-150.0.7871.290-<shortcommit>-linux-x86_64.tar.xz`.
The commit is the source commit the release was built from.
