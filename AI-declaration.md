# AI declaration

This file declares how generative AI was used in NIGUILib. It is part of the repository and must be updated with every
change made with AI assistance (section 6).

| | |
|---|---|
| Project | NIGUILib — Qt GUI libraries of the neutron imaging tools (QtAddons, QtImaging, QtModuleConfigure, ReaderGUI) with demo programs |
| Repository | <https://github.com/neutronimaging/NIGUILib> |
| Responsible maintainer | Anders Kaestner, PSI – Laboratory for Neutron Scattering and Imaging |
| AI system | Claude (Anthropic), used through Claude Code; models Claude Opus 5.5 and 5.6 (from the commit trailers; the serving model can differ from the configured one). One commit of May 2025 has GitHub Copilot as co-author (section 2) |
| Period | December 2026 – (ongoing) |
| Last updated | 2027-01-01 |

## 1. Summary

The **library source code is human-written.** QtAddons, QtImaging, QtModuleConfigure and ReaderGUI, the test
`testQtAddons` and the demo programs come from [imagingsuite](https://github.com/neutronimaging/imagingsuite) and were
developed there by the imagingsuite authors since 2012. The history before December 2026 (605 commits) has one commit
with an AI co-author trailer, a log message written with GitHub Copilot. Trailers only show use that was recorded.

The **AI (Claude) wrote the build and packaging infrastructure** of this repository: the root CMake and Conan files, the
GitHub Actions workflow, the Conan package with its consumer test, the upload to Cloudsmith and the documentation (README,
this file). It imported the code with its history, and it made **two mechanical changes in the library code**: Qt's
`foreach` replaced by range-based `for`, and `SIGNAL()`/`SLOT()` strings by function pointers (section 2).

Every commit made with Claude carries a `Co-Authored-By: Claude …` trailer, also those made in imagingsuite before the
import:

```bash
git log -i --grep="Co-Authored-By: Claude" --oneline
```

## 2. Division of work

| activity | human (maintainer) | AI |
|---|---|---|
| Library code (`QtAddons/`, `QtImaging/`, `QtModuleConfigure/`, `ReaderGUI/`) | written in imagingsuite; unchanged except for the changes on the right | Claude: 3 `foreach` loops in `roimanager.cpp` and `setgraylevelsdlg.cpp` (4515e3b); 18 `connect` calls in `plotter.cpp`, `AddModuleDialog.cpp`, `singlemoduleconfiguratorwidget.cpp`, `modulechainconfiguratorwidget.cpp`, `findskiplistdialog.cpp`, `readerconfiglistwidget.cpp` (b7b61ba). GitHub Copilot: one log message in `imageviewerwidget.cpp` (0384593, 2025-05-23) |
| Demo programs (`demos/`) | written in imagingsuite | Claude: CMake files (for `WidgetTests` reworked, for `ImagingTests` and `PlotTests` new); in `WidgetTests/mainwindow.cpp` one call adapted to the changed logger interface, the `foreach` loops and the connects (eb0032d, 4adda6d) |
| Import with history | decided the extraction, the repository name, the licence and what is imported | Claude: `git filter-repo` runs and merges (1b18b47, d5d846b) |
| Build system | requirements (NICoreLib package, Qt 6.10.3 outside Conan) | Claude: `CMakeLists.txt`, `cmake/`, `conanfile.py`, `demos/CMakeLists.txt`. The CMake files of the libraries come from imagingsuite (one include path changed); `profiles/` and `conan-config/` are copies from imagingsuite, where Claude helped to write them |
| Conan package and upload | set up Cloudsmith, the service account and OIDC; decided the version 4.6.0 | Claude: package with one component per library, Qt version check, `test_package/`, upload steps |
| CI | approved the changes, merged the pull requests | Claude: `.github/workflows/build.yml` |
| Tests | `UnitTests/testQtAddons` written in imagingsuite; clicked through the changed buttons and dialogs in MuhRec | Claude: link fix in the CMake file of `testQtAddons` (0e87844, made in imagingsuite) |
| Documentation | review | Claude: `README.md`, `AI-declaration.md` |
| Decisions (what to change, push, merge, release) | yes | no |

## 3. Verification status

CI is the workflow *Build* on windows-2025 (MSVC 2026), ubuntu-22.04 (GCC 11) and macos-15 (Apple clang 17) with
Qt 6.10.3. The only unit test program, `tQtAddons`, has one test (`testQMarker`): **most of the GUI code is not covered by
automatic tests.**

| item | verified where | result |
|---|---|---|
| Imported files identical to imagingsuite 1999e63d | locally, macOS arm64 | libraries and test at the import 1b18b47, demos at d5d846b |
| Libraries and `tQtAddons` (NIGUILib#1) | GitHub Actions run 50681880698 (a088b91); locally macOS arm64, also from a clean clone | green on the three platforms, 1/1 test program each. The first run (50679448744) failed on Linux, `libjpeg.so.9` not found; fixed by the runpaths in a088b91 |
| Range-based `for` instead of `foreach` (NIGUILib#2) | GitHub Actions run 50787157361 (4515e3b); locally macOS arm64 | builds with `QT_NO_FOREACH`, `tQtAddons` 1/1. The changed loops have no test of their own |
| Function-pointer connects (NIGUILib#3) | GitHub Actions run 50794802742 (b7b61ba); buttons and dialogs clicked through in MuhRec by the maintainer (macOS, reported 2026-12-23) | builds, `tQtAddons` 1/1; all buttons and dialogs worked. Not clicked through on Linux and Windows |
| Demo programs (NIGUILib#4) | GitHub Actions run 50897884851 (4adda6d); locally macOS arm64 | built on the three platforms; on macOS all three start without a display and still run after 5 s. Not started on Linux and Windows, not clicked through |
| Conan package and `test_package` (NIGUILib#5) | GitHub Actions run 50982997374 (0d7d2e6); locally macOS arm64 | package created and `test_package` (one widget of each library) runs on the three platforms. Locally: each of the 44 packaged headers compiles alone; both Qt version checks stop on another version |
| Same recipe revision on all platforms (NIGUILib#6) | GitHub Actions run 51123279586 (f0a4d4b) | 6784018d on the three platforms; before, Windows had another one (CRLF checkout) |
| Upload to Cloudsmith (NIGUILib#7) | GitHub Actions runs 51126799768 (branch) and 51140862055 (`main`, ac4d6af), second attempts; the first ones failed or ran before the OIDC provider was set up | development versions on `niguilib-devel`, three packages each. Used from Cloudsmith in a separate small project on macOS arm64: builds and runs |
| Release 4.6.0 (tag `v4.6.0`, ac4d6af) | GitHub Actions run 51164691639; Cloudsmith listing (2026-12-27) | green, `tQtAddons` 1/1 on the three platforms; `niguilib/4.6.0` on `niguilib-release`, recipe revision 982fee94, packages for Linux, macOS and Windows |
| Use in MuhRec (neutronimaging/imagingsuite#881, #882) | imagingsuite CI run 51432459047 (Linux, macOS, Windows); locally macOS arm64 | tests, reconstruction baseline and installer smoke test pass with the package on the three platforms; locally the reconstructed images are bitwise identical to those of the build with the libraries in imagingsuite. These checks run without a GUI, they show that the libraries load, not how the widgets behave |
| Checkout used by another project (`conan editable add`, 2026-12-28) | locally macOS arm64 | imagingsuite (branch `local-checkouts`) builds with checkouts of NICoreLib and NIGUILib, MuhRec loads their libraries, reference reconstruction within tolerance; `tQtAddons` 1/1. The package is unchanged: `conan create` with `test_package` passes, same file list as 4.6.0 |
| Version 4.6.1 with NICoreLib 4.7.1 (2026-12-31) | locally macOS arm64 | `tQtAddons` 1/1, the three demos start without a display and still run after 5 s; `conan create` with `test_package` passes; same 52 files as 4.6.0, only the four libraries (and the manifest) differ. MuhRec (imagingsuite 011b201c) with this package: 7/7 test programs, 12/12 saved configurations, reference reconstruction bitwise identical |
| Release 4.6.1 (tag `v4.6.1`, 65bafce) | GitHub Actions run 53013734767 | green, `tQtAddons` 1/1 on the three platforms, built with the released NICoreLib 4.7.1; `niguilib/4.6.1` uploaded to `niguilib-release`, recipe revision 8ff238fb, packages for Linux, macOS and Windows (from the log) |
| Version 4.6.2 with NICoreLib 4.8.1 (2027-01-01) | locally macOS arm64 | `tQtAddons` 1/1, the three demos start without a display and still run after 5 s; `conan create` with `test_package` passes; same 52 files as 4.6.1, only the four libraries (and Conan's two information files) differ. imagingsuite 07cbeb9a with both packages: 144/144 tests, 12/12 saved configurations, reference reconstruction bitwise identical; MuhRec starts when the sample name of the last reconstruction is empty or has an `&`. Linux and Windows not run |

**Not verified:** the widgets on Linux and Windows beyond `tQtAddons` and `test_package`; macOS x86_64 and Linux arm64;
static libraries (the package has shared libraries only); `conan editable` use on Linux and Windows.

## 4. Third-party code and provenance

* The library code, the test and the demos come from imagingsuite, with their history. `LICENSE` is the GPL-3.0 text;
  imagingsuite has the same licence.
* `conan-config/extensions/plugins/compatibility/compatibility.py` is a modified copy of Conan's default plugin
  (2.33/2.34), taken from imagingsuite. No other code from other projects was copied into this repository by the AI.
* Dependencies are used as packages and are not part of the repository: NICoreLib and its dependencies through Conan
  (`conanfile.py`), and Qt 6.10.3 with Qt Charts from a separate installation.

## 5. Known limitations of the AI contribution

* The AI could only observe macOS arm64 directly, without clicking through the GUI; Linux and Windows results come from
  GitHub Actions logs.
* `test_package` prints 1024 "Ignored NaN" lines from Qt Charts, probably from the histogram of the image viewer. The cause
  has not been found.
* The nicorelib package does not pass on the headers of its dependencies, which kipl's headers include. `conanfile.py`
  therefore requires these dependencies directly; their versions must be kept equal to those of NICoreLib.
* The copy of Conan's compatibility plugin replaces the default one and must be compared with it after Conan updates.

## 6. Maintenance rules

1. Every AI-assisted change gets a change-log row below (requested / produced / verified where) and a `Co-Authored-By`
   trailer in the commit.
2. If the verification of an item changes, update section 3. Never strengthen a statement there without a run that shows
   it; give the platform and commit.
3. Library code changes by the AI are listed separately in section 2.

## 7. Change log

The rows before 2026-12-27 were written afterwards, from the commits, the pull requests and the CI runs.

| date | commit(s) | requested | produced | verified |
|---|---|---|---|---|
| 2026-12-12 | b24c294, 81dedaa (made in imagingsuite) | ReaderGUI belongs to the GUI libraries | moved to `GUI/qt`, paths in the CMake and `.pro` files | neutronimaging/imagingsuite#858 |
| 2026-12-20 | 0e87844, eb0032d (made in imagingsuite) | build `testQtAddons` and the demos before the extraction | CMake files, one source fix in `WidgetTests` | neutronimaging/imagingsuite#879 (CI), #880 (demos: macOS arm64 only) |
| 2026-12-20 | 1b18b47, b532dd8, a088b91 | extract the GUI libraries into this repository with their history; build files | import, CMake, Conan, CI, README; runpaths on Linux | section 3, NIGUILib#1 |
| 2026-12-21 | 4515e3b | remove discouraged Qt usage: `foreach` | range-based `for`, `QT_NO_FOREACH` | section 3, NIGUILib#2 |
| 2026-12-21 | b7b61ba | remove discouraged Qt usage: string-based connects | 18 function-pointer connects | section 3, NIGUILib#3 |
| 2026-12-21 | d5d846b, 4adda6d | move the demo programs here and build them | import with history, `demos/CMakeLists.txt`, option `BUILD_DEMOS`, CMake file for `PlotTests` | section 3, NIGUILib#4 |
| 2026-12-21 | 0d7d2e6 | Conan package, Qt outside Conan | package with four components, Qt version check, `test_package`, CI step | section 3, NIGUILib#5 |
| 2026-12-22 | f0a4d4b | same recipe revision on all platforms | LF checkout on Windows | section 3, NIGUILib#6 |
| 2026-12-22 | b75162b, 0a2d44d | upload to Cloudsmith; version 4.6.0 | upload steps in CI, version, README | section 3, NIGUILib#7 and release 4.6.0 |
| 2026-12-27 | ccbde62 | AI declaration, as in NICoreLib | `AI-declaration.md`, link in `README.md` | commit hashes, authors and trailers against the git history; CI runs against GitHub |
| 2026-12-28 | d763f9c | test and repair the workflow with local checkouts (roadmap #D5) | `conanfile.py`: folders of the checkout in `layout()`, Qt module file also in the build folder | macOS arm64 only: imagingsuite builds with checkouts of NICoreLib and NIGUILib (`conan editable add`), `testQtAddons` passes, reference reconstruction within tolerance; `conan create` with `test_package` passes, same file list as the released 4.6.0. Linux and Windows not run |
| 2026-12-28 | 7681ccd | remove old project files (imagingsuite roadmap #T9, step 1) | the four qmake files (`.pro`) of the unit test and the demos, which CMake builds | macOS arm64 locally: library builds, `testQtAddons` passes; the demos were not built. Afterwards libraries, test and demos on the three platforms: GitHub Actions run 52386601877 (NIGUILib#10) |
| 2026-12-31 | 26b874b | release 4.6.1, built against NICoreLib 4.7, before the next MuhRec release | version in `CMakeLists.txt`; CI removes `nicorelib` from the restored cache: it built against the cached 4.6.2 although newer releases exist | section 3, macOS arm64 locally; afterwards the three platforms in the release build |
| 2027-01-01 | (this commit) | release 4.6.2, built against NICoreLib 4.8.1, so that MuhRec gets its crash fix | version in `CMakeLists.txt` | section 3, macOS arm64 only; Linux and Windows not run |
