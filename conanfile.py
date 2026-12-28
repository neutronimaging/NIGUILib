import os
import re

from conan import ConanFile
from conan.tools.cmake import CMakeToolchain, CMake, cmake_layout, CMakeDeps
from conan.tools.env import VirtualRunEnv
from conan.tools.files import copy, load, save
from conan.tools.scm import Git


class NIGUILibRecipe(ConanFile):
    """NIGUILib: the Qt GUI libraries of the neutron imaging tools.

    Two uses:
      * developer and CI builds in this checkout (`conan build .`): libraries, unit tests and demos,
      * a Conan package for other projects (`conan create .`): libraries and headers only, one component per
        library (niguilib::QtAddons, niguilib::QtImaging, niguilib::QtModuleConfigure, niguilib::ReaderGUI).

    The core libraries come from the NICoreLib package (remotes: conan-config/remotes.json). Qt is not a Conan
    dependency (roadmap #D2): set QTPATH to the Qt installation (e.g. ~/Qt/6.10.3/macos), here and in projects that
    use the package. Conan does not see that Qt, so its version is the option qt_version (part of the package id);
    CMake stops if it finds another version, here and in the projects.
    """
    name = "niguilib"
    description = "Qt GUI libraries for the neutron imaging tools (QtAddons, QtImaging, QtModuleConfigure, ReaderGUI)"
    url = "https://github.com/neutronimaging/NIGUILib"
    license = "GPL-3.0-only"   # LICENSE, as imagingsuite, where the code comes from
    package_type = "shared-library"
    settings = "os", "compiler", "build_type", "arch"
    options = {
        "qt_version": ["ANY"],          # version of the Qt installation in QTPATH
        "with_tests": [True, False],    # Qt Test unit tests
        "with_demos": [True, False],    # demo programs
    }
    default_options = {"*:shared": True, "qt_version": "6.10.3", "with_tests": True, "with_demos": True}
    exports_sources = ("LICENSE", "CMakeLists.txt", "cmake/*", "QtAddons/*", "QtImaging/*", "QtModuleConfigure/*",
                       "ReaderGUI/*")

    _libraries = ["QtAddons", "QtImaging", "QtModuleConfigure", "ReaderGUI"]
    # Old headers that no library is built from
    _unused_headers = ["qtlogviewer_old.h", "ModuleManagerWidget.h", "ModuleManagerWidget2.h",
                       "ParameterManagerWidget.h", "stdafx.h", "targetver.h"]

    def set_version(self):
        """Package version from the git tags, as in NICoreLib (a release is a tag vX.Y[.Z]):
          * on a tag:                    v1.2.0           -> 1.2.0
          * N commits after the tag:     v1.2.0-65-gabc12 -> 1.2.1-dev.65+gabc12 (a pre-release),
          * no tag yet, N commits:       project(NIGUILib VERSION 4.6.0) in CMakeLists.txt
                                                          -> 4.6.0-dev.N+gabc12 (a pre-release, never a release name),
          * no git (source archive):     the version in CMakeLists.txt.
        `conan create . --version x.y.z` overrides all of this."""
        if self.version:
            return
        try:
            describe = Git(self, folder=self.recipe_folder).run("describe --tags --long --match v[0-9]*")
        except Exception:
            describe = ""
        m = re.fullmatch(r"v(\d+)\.(\d+)(?:\.(\d+))?-(\d+)-g([0-9a-f]+)", describe.strip())
        if m:
            major, minor, patch, distance, commit = m.groups()
            patch = int(patch or 0)
            if int(distance) == 0:
                self.version = f"{major}.{minor}.{patch}"
            else:
                self.version = f"{major}.{minor}.{patch + 1}-dev.{distance}+g{commit}"
            return
        cmakelists = os.path.join(self.recipe_folder, "CMakeLists.txt")
        if not os.path.isfile(cmakelists):
            # The recipe alone, e.g. on a Conan server: the version comes from the package reference
            return
        self.version = re.search(r"project\(NIGUILib VERSION ([0-9.]+)", load(self, cmakelists)).group(1)
        try:
            git = Git(self, folder=self.recipe_folder)
            count = git.run("rev-list --count HEAD").strip()
            commit = git.run("rev-parse --short HEAD").strip()
        except Exception:
            return
        self.version += f"-dev.{count}+g{commit}"

    def config_options(self):
        # As a package (the recipe in the Conan cache, without the checkout) only the libraries are built:
        # exports_sources has no tests or demos
        if not os.path.isdir(os.path.join(self.recipe_folder, "UnitTests")):
            self.options.with_tests = False
            self.options.with_demos = False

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
        # NIGUILib's headers include kipl's, so users of the niguilib package get all of them (transitive).
        public = {"transitive_headers": True, "transitive_libs": True}
        self.requires("zlib/[1.3.1]", **public)
        self.requires("openblas/[>=0.3.30 <4]", **public)
        self.requires("libxml2/[2.15.0]", **public)
        self.requires("armadillo/[12.6.4]", **public)
        self.requires("libtiff/[4.7.1]", **public)
        self.requires("fftw/[3.3.10]", **public)
        self.requires("cfitsio/[4.6.3]", **public)
        self.requires("nlohmann_json/[3.12.0]", **public)
        if self.settings.os == "Windows":
            self.requires("dirent/1.24", **public)  # header only
        # Last: declared before the requirements above, Conan reports a conflict on its shared dependencies
        # (as in imagingsuite's conanfile.py)
        self.requires("nicorelib/[>=4.6.2 <5]", **public)

    def build_requirements(self):
        self.tool_requires("ninja/[1.13.1]")
        self.tool_requires("cmake/[4.1.2]")

    def package_id(self):
        # Tests and demos are not in the package
        del self.info.options.with_tests
        del self.info.options.with_demos

    def layout(self):
        cmake_layout(self, build_folder="../build-NIGUILib")
        # `conan editable add`: where another project finds the headers and libraries in this checkout and its
        # build folder (package_info() describes the package, which is laid out differently).
        config_folder = self.cpp.build.bindir      # "Release" with a multi-config layout, otherwise "."
        lib_folder = os.path.normpath(os.path.join("lib", config_folder))
        bin_folder = os.path.normpath(os.path.join("bin", config_folder))
        for name in self._libraries:
            self.cpp.source.components[name].includedirs = [name]
            self.cpp.build.components[name].libdirs = [lib_folder]
            self.cpp.build.components[name].bindirs = [bin_folder]
        # Written by generate()
        self.cpp.build.set_property("cmake_build_modules", [os.path.normpath(
            os.path.join(self.recipe_folder, self.folders.build, self._qt_module))])

    def generate(self):
        CMakeDeps(self).generate()
        tc = CMakeToolchain(self, generator="Ninja")
        tc.cache_variables["BUILD_TESTS"] = bool(self.options.with_tests)
        tc.cache_variables["BUILD_DEMOS"] = bool(self.options.with_demos)
        tc.cache_variables["NIGUILIB_QT_VERSION"] = str(self.options.qt_version)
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

        self._save_qt_module(self.build_folder)     # for `conan editable add`

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE", self.source_folder, os.path.join(self.package_folder, "licenses"))
        for name in self._libraries:
            copy(self, "*.h", os.path.join(self.source_folder, name), os.path.join(self.package_folder, "include", name),
                 excludes=self._unused_headers)
            # Only this project's libraries: the build folders also hold copies of the dependencies' (generate())
            for pattern in [f"*/lib{name}.so*", f"*/lib{name}.dylib", f"*/{name}.lib"]:
                copy(self, pattern, self.build_folder, os.path.join(self.package_folder, "lib"), keep_path=False)
            copy(self, f"*/{name}.dll", self.build_folder, os.path.join(self.package_folder, "bin"), keep_path=False)
        self._save_qt_module(self.package_folder)

    def _save_qt_module(self, folder):
        qt_module = load(self, os.path.join(self.source_folder, "cmake", "NIGUILibQt.cmake.in"))
        save(self, os.path.join(folder, self._qt_module),
             qt_module.replace("@QT_VERSION@", str(self.options.qt_version)))

    _qt_module = os.path.join("lib", "cmake", "NIGUILibQt.cmake")

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "NIGUILib")
        self.cpp_info.set_property("cmake_target_name", "niguilib::niguilib")
        # Finds Qt, checks its version and links it to the targets below
        self.cpp_info.set_property("cmake_build_modules", [self._qt_module])

        def component(name, requires):
            c = self.cpp_info.components[name]
            c.set_property("cmake_target_name", f"niguilib::{name}")
            c.libs = [name]
            c.includedirs = [os.path.join("include", name)]
            c.requires = requires

        # The dependencies whose headers kipl's headers include, see requirements()
        kipl = ["nicorelib::kipl", "zlib::zlib", "openblas::openblas", "libxml2::libxml2", "armadillo::armadillo",
                "libtiff::libtiff", "fftw::fftw", "cfitsio::cfitsio", "nlohmann_json::nlohmann_json"]
        if self.settings.os == "Windows":
            kipl.append("dirent::dirent")
        component("QtAddons", kipl)
        component("QtImaging", ["QtAddons", "nicorelib::ReaderConfig", "nicorelib::ImagingAlgorithms"])
        component("QtModuleConfigure", kipl + ["nicorelib::ModuleConfig"])
        component("ReaderGUI", ["QtAddons", "nicorelib::ReaderConfig"])
