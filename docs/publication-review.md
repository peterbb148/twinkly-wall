# Publication review

Reviewed on 15 December 2026 for [issue #94](https://github.com/peterbb148/twinkly-wall/issues/94).
The source baseline is `06d653d`. Historical GitHub releases and retained
Actions artifacts are listed separately because they were built from different
revisions.

## Source and release inventory

| Surface | Evidence |
| --- | --- |
| Current source | The bottle image and both Wi-Fi setup scripts named in #74 are absent. The demo has no reference to the removed image. The PyInstaller spec declares no project data files, and the smoke check generates unbranded PPM images. |
| Live tags and source archives | All five public tags, from `v0.1.0` through `v0.2.3`, were checked in a fresh mirror. Each tag has a GitHub release with zero uploaded assets. None of the five downloaded GitHub source archives contains the flagged image or scripts. |
| Public branches and pull-request refs | At `cf961ce`, 48 branch refs and five tag refs reached 207 commits. None of those commits has history for the three flagged paths. Of 60 advertised pull-request refs, 27 reach at least one of the flagged paths in history. Some older commits remain accessible from GitHub by SHA. |
| Retained binaries | The three non-expired archives in [run 46150129295](https://github.com/peterbb148/twinkly-wall/actions/runs/46150129295) were built from `cfba604`. Checksums matched for macOS ARM64, Raspberry Pi ARM64 and Ubuntu ARM64. The tar member lists and recursive PyInstaller archive listings contain none of the three flagged filenames. |
| Older artifacts | The GitHub Actions artifact listing exposed only the three archives above. Expired and deleted artifacts, and copies distributed outside GitHub, were outside this inspection. |

The earlier tag inventory used stale tags from a local checkout. Check tags
against a fresh remote mirror before drawing conclusions about published files.
The current `v0.2.3` tag resolves to `d0cca42` and still has the old author
metadata and no project license. The other publication entries below remain
under review.

The retained archives predate #93. Current source has an MIT license, verified
by GitHub after #110. The release tag and retained binary tarballs lack a
top-level project license. Rebuild future distributions from a licensed revision
and verify the license and third-party notices that actually ship in each format.

## Items to resolve before promotion

| Item | Evidence and follow-up |
| --- | --- |
| Historical bottle image | The image was introduced with local image support and remains reachable through older pull requests. No redistribution permission was established in this review. Obtain documented permission or approve separate remediation of public copies. |
| Current branding and characters | Source still includes a Carlsberg Research Lab card and Pac-Man-themed cards. Review the names and programmatically drawn material with the relevant rights holders before promoting demos. |
| Bitmap glyphs | The repository contains inline glyph tables dating to the initial source. No standalone font file was found. Confirm the origin and document any attribution required for the glyph data. |
| Binary dependencies | The recursive listings show bundled third-party components. Inventory their notices against the next binary builds and record which notices the archives carry. |
| Configuration | The reviewed tree contains both a tracked device configuration and a settings example. Historical setup scripts also contain network defaults. Use public-safe examples for distribution and decide whether the tracked deployment settings or historical defaults require remediation. Configuration values are omitted here. |

The current cleanup supports the scope of #74. The open items above need
documented decisions and verification before the publication review can close.
Any history rewrite, removal of published material, or change in repository
visibility requires separate authorization.

## Repeat the inventory

1. Create a fresh mirror in a temporary directory with `git clone --mirror`.
   Inspect branch and tag reachability separately from `refs/pull/*`. Use
   `git log <ref> -- <path>` to check history and
   `git ls-tree -r --name-only <revision>` to check a tip. Record the commit
   behind each tag with `git rev-parse '<tag>^{commit}'`. Download and list
   the current GitHub-generated source archives to check their packaged trees.
2. Compare `gh release list` and the release asset lists with the Actions
   artifact listing. Record each artifact's workflow run and source commit.
3. Download the retained artifacts with `gh run download <run-id> --dir <dir>`.
   Verify each checksum with `shasum -a 256 -c <checksum-file>` and list tar
   members with `tar -tzf <archive>`.
4. Extract only the bundled executable to a temporary directory. Inspect it
   without executing it using
   `uv run --locked --group build pyi-archive_viewer -r -b <executable>`.
   Check the output for the removed filenames and for license and notice files.
   An archive filename inventory cannot establish the provenance or license
   coverage of every bundled component.

## Gallery captures

The gallery assessment covers three new GIFs rendered from Twinkly Wall's
procedural cards at `1580505`. Their source history traces to maintainer-authored
changes for `rainbow` (`df14d9f`), `starfield` (`19d4c5e`), and
`torch_vertical` (`026b3e9`). The renderers create RGB pixels from numeric
color and geometry and do not read external images, fonts, sound, or service
data. The captures use public example settings, with no brand graphics,
third-party characters, or deployment values. These findings are scoped to
the [three gallery files](gallery/README.md). Historical releases and the
other items above retain their separate review status.

## Project license in future native archives

The native builders now use a shared archive packager that includes the root
`LICENSE` and verifies the archived bytes before writing the checksum. This
covers newly built macOS, Ubuntu, and Raspberry Pi archives. The prior retained
archives are unchanged. The third-party notice inventory remains separate.

## Python distribution notices in future native archives

The native builders compare PyInstaller's input files with installed Python
distribution records. Each new archive ships files from the wheel's
[license directory](https://packaging.python.org/en/latest/specifications/binary-distribution-format/#the-dist-info-licenses-directory)
and conventional license, copying, notice, and copyright files for matching
distributions under `third-party-notices/`. Paths are preserved inside each distribution's
versioned directory, including bundled vendor notices when the wheel records
them. The packager compares the archived notice tree with the generated tree
before writing the checksum.

The archive includes `PYTHON-LICENSE.txt` from the standard-library directory
of the exact CPython runtime used to build the executable. The packager
checks the extracted file byte for byte before writing the checksum.
[CPython license and notices](https://docs.python.org/3/license.html)

Verify separate notices for native libraries and vendored material whose
notices are absent from the installed distribution records. The publication
decisions above remain open.

## Readline in Raspberry Pi archives

The retained historical Raspberry Pi executable contains the Python Readline
extension and `libreadline.so.8`. The current PyInstaller spec excludes
Python's interactive line editor and checks the native inputs for separate
Readline binaries. Use the archive viewer to check both names in a new
Raspberry Pi build, and run the standard clean-install and CLI smoke checks.
[Debian Readline package](https://packages.debian.org/en/trixie/libreadline8t64)

## Linux system package notices

The Ubuntu and Raspberry Pi builds map the shared libraries and extensions
collected from the system library directories to the installed Debian package
database. The archive's `third-party-notices/linux-packages/contents.tsv`
records the bundled path, package, and installed version. The same directory
contains the packages' copyright files and the common license texts those
files reference. A build stops if a system file cannot be attributed.
[Debian copyright files](https://www.debian.org/doc/debian-policy/ch-docs.html#copyright-information)

## Wheel component inventories

The archive preserves the software bills of materials (SBOMs) supplied by
bundled wheels under their versioned directories in `third-party-notices/`.
These are the wheel authors' component and license inventories for the
distribution. They help trace embedded components such as Pydantic Core's
Rust dependencies and Pillow's native libraries. Review the corresponding
license and attribution texts separately. [PEP 770](https://peps.python.org/pep-0770/)

## Pydantic Core Rust source notices

The three native wheels tested record the same 101 registry crate identities
and SHA-256 hashes. The release archive preserves the exact upstream notice
texts found in 99 checksum-verified crate archives. The accompanying manifest
records the registry URL, source checksum, license expression, original file
paths and exact byte ranges for the deduplicated notice texts. The build checks
the manifest against the installed wheel's SBOM.

The registry archives for r-efi and wit-bindgen-rt omit standalone license
texts. Their verified crate manifests place them behind the UEFI and WASI
Preview 2 branches of getrandom respectively. Those targets are outside the
native CLI release platforms. The manifest retains both entries from the
upstream inventory for traceability. The inventory describes the wheel
publisher's Cargo graph, which can include target-specific or build-time code.

To refresh this snapshot, use the new installed wheel's SBOM to download exact
crate versions from the registry and verify them against its SHA-256 entries.
Collect the source license, notice and copyright files, record their original
paths and review exceptions before replacing the versioned snapshot.
[Cargo registry checksum format](https://doc.rust-lang.org/stable/cargo/reference/registry-index.html)


## Managed CPython native notices

Native archives include Astral's 19 upstream license texts when the bundled
libpython matches a verified Python Build Standalone release. The packager
identifies the Apple Silicon runtime by its Mach-O UUID and the Ubuntu runtime
by the SHA-256 of the libpython build input. The verified 3.11.16 and 3.11.17
archives carry identical notice texts. Each packaged notice copy includes the
matched release URL, source checksum, and original notice byte ranges.

The hosted Apple Silicon and Ubuntu release jobs use managed CPython 3.11.16.
They check the managed runtime provenance entry before uploading each archive.
The existing CPython license and installed Debian package notices identify
the Raspberry Pi runtime. Before distributing an archive built with a
different Python source, check its native attribution against that source.
[Astral distribution metadata](https://docs.astral.sh/python-build-standalone/distributions/)
