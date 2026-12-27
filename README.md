# NIGUILib
GUI library for neutron imaging libraries

The Qt GUI libraries of the neutron imaging tools (MuhRec, ImageViewer and others), moved here with their git history
from [imagingsuite](https://github.com/neutronimaging/imagingsuite):

| Library | Contents |
|---|---|
| `QtAddons` | image viewer, plots, ROI widgets, logging dialogs |
| `QtImaging` | imaging dialogs (pixel size) |
| `QtModuleConfigure` | module chain configuration widgets |
| `ReaderGUI` | image reader configuration widgets |

Unit tests: `UnitTests/testQtAddons` (Qt Test).

Demo programs in `demos`, to try the widgets by hand (not installed):

| Demo | Shows |
|---|---|
| `WidgetTests` | image viewer, plotter, ROI widgets, logger, module chain and reader widgets |
| `ImagingTests` | pixel size dialog (`QtImaging`) |
| `PlotTests` | plot widget with curves, legend and cursors (`QtAddons`) |

They are built with the libraries into the `bin` folder of the build (on Windows `bin/Release`); switch them off with
`-o "&:with_demos=False"` (CMake: `BUILD_DEMOS=OFF`).

## Build

The core libraries (kipl, ModuleConfig, ReaderConfig, ImagingAlgorithms) come from the
[NICoreLib](https://github.com/neutronimaging/NICoreLib) Conan package; Qt 6 (with Qt Charts) is a separate
installation, given by `QTPATH`. Needs Conan 2.

```bash
conan config install conan-config        # remotes (NICoreLib on Cloudsmith, ConanCenter)
export QTPATH=~/Qt/6.10.3/macos          # your Qt installation
conan build . -pr:a profiles/macos_arm_clang_17_release --build=missing
QT_QPA_PLATFORM=offscreen ctest --test-dir ../build-NIGUILib/Release --output-on-failure
```

Profiles: `profiles/linux_gcc_11_release`, `profiles/macos_arm_clang_17_release`, `profiles/windows_msvc_18_release`
(on Windows the build folder is `../build-NIGUILib`). The build folder is next to the checkout. On Linux, run
`patchelf --set-rpath '$ORIGIN' *.so*` in `../build-NIGUILib/Release/lib` before the tests, as CI does.

## Conan package

```bash
export QTPATH=~/Qt/6.10.3/macos
conan create . -pr:a profiles/macos_arm_clang_17_release --build=missing
```

creates `niguilib/<version>` in the local Conan cache (libraries and headers, without tests and demos) and builds
`test_package` against it. In a project that uses it:

```cmake
find_package(NIGUILib REQUIRED)
target_link_libraries(myapp PRIVATE niguilib::QtAddons niguilib::ReaderGUI)
```

The targets are `niguilib::QtAddons`, `niguilib::QtImaging`, `niguilib::QtModuleConfigure` and `niguilib::ReaderGUI`.
They bring the NICoreLib targets and Qt. Qt itself is not a Conan package: `find_package(NIGUILib)` looks for it in
`QTPATH` or `CMAKE_PREFIX_PATH` and stops if its version is not the one the package was built with (Conan option
`qt_version`, default 6.10.3).

### Prebuilt packages (Cloudsmith)

CI uploads the package for the three profiles to [Cloudsmith](https://cloudsmith.com):

| Conan remote | Contents |
|---|---|
| `https://conan.cloudsmith.io/neutronimaging/niguilib-release/` | releases (tags `v*`) |
| `https://conan.cloudsmith.io/neutronimaging/niguilib-devel/` | development versions from `main` (`X.Y.Z-dev.N+g<commit>`) |

A project that uses `niguilib` also needs the remote `nicorelib-release` (NICoreLib and its dependencies, see
`conan-config/remotes.json`).

## AI declaration

Parts of this repository (build system, CI, packaging, documentation and two mechanical changes of the library code) were
made with AI assistance, see [AI-declaration.md](AI-declaration.md).
