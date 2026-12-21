cmake_minimum_required(VERSION 3.30)

# NIGUILib: the Qt GUI libraries of the neutron imaging tools (QtAddons, QtImaging, QtModuleConfigure,
# ReaderGUI), moved here with their history from imagingsuite (roadmap #P2). They use the core libraries
# (kipl, ModuleConfig, ReaderConfig, ImagingAlgorithms) from the NICoreLib Conan package.
# The version is taken from the git tags (conanfile.py set_version); this one is only the fallback while there is no tag.
project(NIGUILib VERSION 0.1.0 LANGUAGES CXX)

option(BUILD_TESTS "Build the Qt Test unit tests" ON)
option(BUILD_DEMOS "Build the demo programs WidgetTests, ImagingTests and PlotTests" ON)

if(NOT DEFINED CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 20)
endif()
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE "Release" CACHE STRING
      "Choose the type of build, options are: Debug Release RelWithDebInfo MinSizeRel." FORCE)
endif()

# Qt is not a Conan package (roadmap #D2): QTPATH is the Qt installation (e.g. ~/Qt/6.10.3/macos), as in imagingsuite.
# Conan's generated config files (conanfile.py) are in <build folder>/generators.
if(DEFINED ENV{QTPATH})
  list(APPEND CMAKE_PREFIX_PATH "$ENV{QTPATH}/lib/cmake")
endif()
list(APPEND CMAKE_PREFIX_PATH "${CMAKE_BINARY_DIR}/generators")
set(CMAKE_FIND_PACKAGE_PREFER_CONFIG TRUE)

# Charts and PrintSupport: QtAddons links them publicly; finding them here declares them for every consumer.
find_package(Qt6 REQUIRED COMPONENTS Core Widgets Charts PrintSupport)
# Set by conanfile.py (option qt_version): the package records the Qt version it was built with
if(NIGUILIB_QT_VERSION AND NOT Qt6_VERSION VERSION_EQUAL NIGUILIB_QT_VERSION)
  message(FATAL_ERROR "Qt ${NIGUILIB_QT_VERSION} expected (Conan option qt_version), found Qt ${Qt6_VERSION} (${Qt6_DIR})")
endif()
if(BUILD_TESTS)
  find_package(Qt6 REQUIRED COMPONENTS Test)
endif()
# No Qt foreach/Q_FOREACH: use range-based for (with std::as_const on non-const Qt containers).
add_compile_definitions(QT_NO_FOREACH)

# Core libraries from the NICoreLib package. The libraries link the plain names, as in imagingsuite.
# Their headers are ordinary include directories (-I), as in imagingsuite's NICoreLib mode: imported ones would be
# system directories, searched after every -I directory.
find_package(NICoreLib REQUIRED)
message(STATUS "Core libraries from the NICoreLib package (${NICoreLib_DIR})")
foreach(lib IN ITEMS kipl ImagingAlgorithms ModuleConfig ReaderConfig)
  set_target_properties(nicorelib::${lib} PROPERTIES SYSTEM FALSE)
  add_library(${lib} ALIAS nicorelib::${lib})
endforeach()

if(WIN32)
  set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin/Release)
  set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib/Release)
  set(CMAKE_LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin/Release)
else()
  set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)
  set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)
  set(CMAKE_LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)
endif()

if(WIN32)
  add_compile_options(/O2)
else()
  # The warning flags of imagingsuite and NICoreLib
  add_compile_options(
    -fno-omit-frame-pointer
    -Wall -Wextra -Wpedantic -Wunused -Wshadow -Winit-self -Wpointer-arith -Woverloaded-virtual
    -Wold-style-cast -Wcast-qual -Wcast-align -fno-operator-names
  )
endif()

# Runpaths: the test programs (bin/) find the libraries in ../lib, where conanfile.py also copies the shared
# libraries of the dependencies; Qt is found through its link path.
set(CMAKE_INSTALL_RPATH_USE_LINK_PATH TRUE)
set(CMAKE_SKIP_BUILD_RPATH FALSE)
set(CMAKE_BUILD_WITH_INSTALL_RPATH TRUE)
set(CMAKE_BUILD_RPATH_USE_ORIGIN TRUE)
if(APPLE)
  set(CMAKE_INSTALL_RPATH @loader_path/../lib @loader_path)
else()
  set(CMAKE_INSTALL_RPATH $ORIGIN/../lib $ORIGIN)
endif()

enable_testing()

add_subdirectory(QtAddons)
add_subdirectory(QtImaging)
add_subdirectory(QtModuleConfigure)
add_subdirectory(ReaderGUI)

if(BUILD_TESTS)
  add_subdirectory(UnitTests/testQtAddons)
endif()

if(BUILD_DEMOS)
  add_subdirectory(demos)
endif()
