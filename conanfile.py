import os

from conan import ConanFile
from conan.tools.cmake import CMakeToolchain, CMake, cmake_layout, CMakeDeps
from conan.tools.env import VirtualRunEnv
from conan.tools.files import copy


class NIGUILibRecipe(ConanFile):
    """NIGUILib: the Qt GUI libraries of the neutron imaging tools (developer and CI builds: `conan build .`).

    The core libraries come from the NICoreLib package (remotes: conan-config/remotes.json). Qt is not a Conan
    dependency (roadmap #D2): set QTPATH to the Qt installation (e.g. ~/Qt/6.10.3/macos). There is no NIGUILib
    package yet: package() and package_info() follow once #D2 decides how the package declares Qt.
    """
    name = "niguilib"
    description = "Qt GUI libraries for the neutron imaging tools (QtAddons, QtImaging, QtModuleConfigure, ReaderGUI)"
    url = "https://github.com/neutronimaging/NIGUILib"
    license = "GPL-3.0-only"   # LICENSE, as imagingsuite, where the code comes from
    settings = "os", "compiler", "build_type", "arch"
    options = {"with_tests": [True, False], "with_demos": [True, False]}
    default_options = {"*:shared": True, "with_tests": True, "with_demos": True}

    def configure(self):
        # Dependency options as in NICoreLib's conanfile.py: the prebuilt binaries of nicorelib and its
        # dependencies on Cloudsmith (nicorelib-release, nicorelib-devel) are built with these options; with
        # other values Conan builds them from source.
        if self.settings.os == "Macos" and self.settings.arch == "armv8":
            self.options["openblas"].dynamic_arch = False
            self.options["openblas"].target = "VORTEX"
        elif self.settings.os != "Windows":
            self.options["openblas"].dynamic_arch = True
        if self.settings.arch == "x86_64":
            self.options["openblas"].target = "HASWELL"
        self.options["armadillo"].use_hdf5 = False

    def requirements(self):
        # kipl's public headers include headers of these dependencies (e.g. <armadillo>, fitsio.h), but the
        # nicorelib package (4.6.2) does not declare them with transitive_headers, so a consumer does not get their
        # include directories. Required here directly, with the same version ranges as NICoreLib, as imagingsuite does.
        self.requires("zlib/[1.3.1]")
        self.requires("openblas/[>=0.3.30 <4]")
        self.requires("libxml2/[2.15.0]")
        self.requires("armadillo/[12.6.4]")
        self.requires("libtiff/[4.7.1]")
        self.requires("fftw/[3.3.10]")
        self.requires("cfitsio/[4.6.3]")
        self.requires("nlohmann_json/[3.12.0]")
        if self.settings.os == "Windows":
            self.requires("dirent/1.24")  # header only
        # Last: declared before the requirements above, Conan reports a conflict on its shared dependencies
        # (as in imagingsuite's conanfile.py)
        self.requires("nicorelib/[>=4.6.2 <5]")

    def build_requirements(self):
        self.tool_requires("ninja/[1.13.1]")
        self.tool_requires("cmake/[4.1.2]")

    def layout(self):
        cmake_layout(self, build_folder="../build-NIGUILib")

    def generate(self):
        CMakeDeps(self).generate()
        tc = CMakeToolchain(self, generator="Ninja")
        tc.cache_variables["BUILD_TESTS"] = bool(self.options.with_tests)
        tc.cache_variables["BUILD_DEMOS"] = bool(self.options.with_demos)
        tc.generate()
        VirtualRunEnv(self).generate()

        # The shared libraries of the dependencies next to the built ones, so the tests run without the Conan
        # run environment (Windows: bin/Release, where the DLLs are built; Linux, macOS: lib, see the runpaths
        # in CMakeLists.txt).
        bin_folder = os.path.abspath(os.path.join(self.build_folder, "bin", self.cpp.build.bindir))
        lib_folder = os.path.abspath(os.path.join(self.build_folder, "lib"))
        for dep in self.dependencies.host.values():
            if dep.cpp_info.bindirs:
                copy(self, "*.dll", dep.cpp_info.bindirs[0], bin_folder)
            if dep.cpp_info.libdirs:
                copy(self, "*.so*", dep.cpp_info.libdirs[0], lib_folder)
                copy(self, "*.dylib", dep.cpp_info.libdirs[0], lib_folder)

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()
