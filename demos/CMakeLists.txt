# Demo programs of the GUI libraries, to try the widgets by hand (not unit tests; not installed)

include_directories(
    ${PROJECT_SOURCE_DIR}/QtAddons
    ${PROJECT_SOURCE_DIR}/QtImaging
    ${PROJECT_SOURCE_DIR}/QtModuleConfigure
    ${PROJECT_SOURCE_DIR}/ReaderGUI
    )

if(APPLE)
  # The demos are application bundles: from bin/<demo>.app/Contents/MacOS to lib/
  set(CMAKE_INSTALL_RPATH @loader_path/../../../../lib)
endif()

add_subdirectory(WidgetTests)
add_subdirectory(ImagingTests)
add_subdirectory(PlotTests)
