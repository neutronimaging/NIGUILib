cmake_minimum_required(VERSION 3.16)
project(test_package LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Also finds Qt and links it to the niguilib targets
find_package(NIGUILib REQUIRED CONFIG)

add_executable(test_package test_package.cpp)
target_link_libraries(test_package PRIVATE
    niguilib::QtAddons
    niguilib::QtImaging
    niguilib::QtModuleConfigure
    niguilib::ReaderGUI)
