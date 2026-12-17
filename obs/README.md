# Fluorite on the openSUSE Build Service (Linux output)

Directed by Natalie, 2026-12-16: the Linux output of the unified
Chromium LTS build is built on OBS and shipped as a portable tarball
per architecture -- "kind of like a Flatpak", not distro RPM/DEB
packages.

## The shape of it

- **One build.** `Fluorite_Chromium_Browser.spec` builds the same pinned LTS Chromium
  with the same patch stack for every architecture. OBS schedules it
  per architecture (x86_64, aarch64) because binaries are
  architecture-specific -- that is a repackaging of the same build,
  not different builds. There are no per-distro variants and no
  per-resolution variants; resolution is a runtime setting.
- **Ship format is the tarball.** `package-tarball.sh` wraps the
  built tree (chrome binary + resources + a self-contained launcher)
  as `fluorite-<version>-<commit>-linux-<arch>.tar.xz`.
- **The RPM is only a transport.** OBS publishes repository packages,
  not loose tarballs, so the spec's RPM payload carries both the
  unpacked tree (`/opt/fluorite`) and the ready tarball
  (`/usr/share/fluorite/dist/`). Get the tarball out with:

  ```sh
  rpm2cpio fluorite-150.0.7871.290-0.x86_64.rpm | cpio -idmv '*dist*'
  ```

  That intermediate step is forced by OBS's publishing model; it is
  not the ship format.

## Resources / _constraints

`_constraints` asks OBS for workers with >= 64 GB disk, >= 16 GB RAM,
8 processors. Why not more: public OBS has a finite worker pool --
the openSUSE forums carry a case where a ~107 GB build with a 110 GB
disk constraint got "no compliant workers" and could not build at
all. openSUSE's own chromium package carries a `_constraints` file
for the same reason (627 bytes in openSUSE:Factory; a 2020 commit in
the Factory package history set disk 16 G / physical memory 8 G --
modern Chromium needs more, hence our 64 G ask, which stays inside
what public workers can satisfy). The spec also builds from the
release tarball (not a full git checkout) and with symbol_level=0
from the shared GN args, which is what keeps the build inside that
envelope.

## Project namespace -- RESOLVED 2026-12-16

Creating an OBS *project* failed with OBS's standard refusal,
quoted verbatim from Natalie's attempt (2026-12-16 ~22:15 PT):

> Sorry, you are not authorized to create this project.

That refusal was about creating a PROJECT: top-level project
creation is not permitted for normal accounts on the public OBS
instance. It was not about packages. Natalie's OBS username is
**Sprungle**, her home project `home:Sprungle` exists, and she
created the package herself (~22:17 PT):

- Project: `home:Sprungle`
- Package: `Fluorite_Chromium_Browser`
- Address: https://build.opensuse.org/package/show/home:Sprungle/Fluorite_Chromium_Browser

Use THAT package. Do not create a new project or a different
package. The spec in this directory is named
`Fluorite_Chromium_Browser.spec` to match it.

### Starting state of that package (verified read-only, 2026-12-16 22:17-22:18 PT)

- Revision 1, committed by Sprungle 2026-12-17 06:17 UTC. Upstream
  SCM linked: https://github.com/spivanatalie64/fluorite
  Description is the Fluorite SOC summary Natalie pasted in.
- Source files present (7, via `_scmsync` from the GitHub repo):
  `_scmsync.obsinfo` (119 B), `build.obscpio` (112 MB),
  `build.specials.obscpio` (71.1 KB), `docs.obscpio` (38.7 MB),
  `LICENSE` (34.3 KB), `README.md` (8.85 KB), `tools.obscpio`
  (21.9 MB). These are the GitHub repo's top-level cpio bundles --
  NOT a Chromium source tarball and NOT a build recipe.
- Build results: ONLY repository `Arch`, arch `x86_64`, status
  **excluded**, with this message verbatim: "The package build has
  been disabled in package build description (for example in the
  .spec file) or does not provide a matching build description for
  the target."
- Repositories: inherited from `home:Sprungle` -- rows "All" and
  "Arch", x86_64 only. No Linux-distro repository, no aarch64.

So as it stands the package CANNOT build. What this recipe adds:

1. `PKGBUILD` (in this directory) -- the build description the
   **Arch** target understands. Because the package is SCM-synced,
   it must land at the package source root (repo root under
   scmsync, or package root when submitting via osc).
2. `Fluorite_Chromium_Browser.spec` + `_constraints` -- for a
   Linux-distro repository. One must be enabled on the package
   (project meta, via osc / the OBS web UI by Natalie): recommend
   `openSUSE_Tumbleweed` with x86_64 + aarch64. That repository
   enablement has NOT been done yet.
3. Real sources: the Chromium release tarball and the Fluorite
   patch bundle (see the file list under Submitting). The SCM cpio
   bundles currently in the package are not buildable sources for
   this recipe.

## Submitting (osc, from Natalie's PC)

Natalie has osc 1.28.0 set up on her PC, server-side OBS only (no
local osc build backend, deliberately). Nothing here has been
submitted yet. The submission step, when she says go:

```sh
osc -A https://api.opensuse.org checkout home:Sprungle/Fluorite_Chromium_Browser
# copy into the package dir:
#   Fluorite_Chromium_Browser.spec  _constraints  package-tarball.sh
#   chromium-150.0.7871.290.tar.xz      (Chromium release tarball)
#   fluorite-patches.tar.gz             (build/patches + cromite_patches_list.txt from this repo)
#   cromite.gn_args                     (build/cromite.gn_args)
#   RELEASE                             (build/RELEASE)
osc addremove
osc commit -m "Fluorite 150.0.7871.290 (Chromium LTS) - one Linux build, tarball output"
osc results -w   # watch x86_64 + aarch64
```

## What OBS cannot do (checked 2026-12-16)

OBS workers are Linux machines. It cannot produce Windows or macOS
binaries -- those target outputs of the unified build stay on GitHub
Actions (`build-unified.yaml`). Android could technically be built on
a Linux OBS worker as a script job, but it stays on GitHub Actions
too, where the existing container pipeline already works; OBS is
used for the Linux output only, as directed.
