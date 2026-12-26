# SPDX-License-Identifier: GPL-3.0-or-later
# test_InkscapeTypographyPlugin: tests of the Inkscape extension "presentaciones-tipografia" (unittest, 17 tests).
# The extension lives in a SIBLING repository (src_InkscapeTypographyPlugin); the documentation in doc_InkscapeTypographyPlugin.
# Nothing is nested; override the paths with the cache variables below.
#
#   cmake -S test_InkscapeTypographyPlugin -B build && ctest --test-dir build --output-on-failure
cmake_minimum_required(VERSION 3.22)
project(inkcape_pulgin_tests NONE)

set(INK_SRC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../src_InkscapeTypographyPlugin" CACHE PATH
    "Path of the extension repository (src_InkscapeTypographyPlugin)")
set(INK_DOC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../doc_InkscapeTypographyPlugin" CACHE PATH
    "Path of the documentation repository (doc_InkscapeTypographyPlugin)")
set(INK_INKEX_DIR "/usr/share/inkscape/extensions" CACHE PATH
    "Folder of Inkscape's extensions that contains the module inkex (test_apply is skipped without it)")
get_filename_component(INK_SRC_DIR "${INK_SRC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
get_filename_component(INK_DOC_DIR "${INK_DOC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
if(NOT EXISTS "${INK_SRC_DIR}/tipografia.py" OR NOT EXISTS "${INK_SRC_DIR}/presentacion/__init__.py")
  message(FATAL_ERROR
    "test_InkscapeTypographyPlugin: the extension (src_InkscapeTypographyPlugin) was not found at '${INK_SRC_DIR}'.\n"
    "Clone/place src_InkscapeTypographyPlugin next to test_InkscapeTypographyPlugin, or pass -DINK_SRC_DIR=/path/to/src_InkscapeTypographyPlugin.")
endif()
if(NOT EXISTS "${INK_DOC_DIR}/docs")
  message(STATUS "test_InkscapeTypographyPlugin: doc_InkscapeTypographyPlugin not found at '${INK_DOC_DIR}' (no test needs it).")
endif()

enable_testing()
find_package(Python3 REQUIRED COMPONENTS Interpreter)

# The original command, run by hand from the repository root:
#   PYTHONPATH=/usr/share/inkscape/extensions:. python3 -m unittest discover -s tests -v
# The tests insert their own parent folder in sys.path; the extension is found through PYTHONPATH instead.
add_test(NAME inkcape_unittest
         COMMAND ${Python3_EXECUTABLE} -B -m unittest discover -s ${CMAKE_CURRENT_SOURCE_DIR}/tests -v)
set_tests_properties(inkcape_unittest PROPERTIES
    ENVIRONMENT "PYTHONPATH=${INK_INKEX_DIR}:${INK_SRC_DIR};PYTHONDONTWRITEBYTECODE=1"
    WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}")
