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
