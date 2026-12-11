# The project that "pd export" fills in (plan/DECISIONS.md D-004, D-008). As it stands it is a minimal iPlug2 effect,
# PdTemplate: one knob, which scales the audio. CI builds it as it is, as the spike that shows that iPlug2's VST3
# build works on both runners.
cmake_minimum_required(VERSION 3.20)
project(PdTemplate VERSION 1.0.0)

# The iPlug2 folder comes from the command line: -DIPLUG2_DIR=<path to the iPlug2 checkout with the VST3 SDK in place>.
if(NOT DEFINED IPLUG2_DIR OR NOT EXISTS "${IPLUG2_DIR}/iPlug2.cmake")
  message(FATAL_ERROR "Pass -DIPLUG2_DIR=<the iPlug2 folder>; it holds iPlug2.cmake.")
endif()
include(${IPLUG2_DIR}/iPlug2.cmake)
find_package(iPlug2 REQUIRED)

# The knob's labels use Roboto, which iPlug2 ships in its examples; it is used from there and not copied here.
set(PD_FONT_DIR "${IPLUG2_DIR}/Examples/IPlugEffect/resources/fonts")
if(NOT EXISTS "${PD_FONT_DIR}/Roboto-Regular.ttf")
  message(FATAL_ERROR "${PD_FONT_DIR}/Roboto-Regular.ttf is missing.")
endif()

iplug_add_plugin(${PROJECT_NAME}
  SOURCES
    src/Plugin.cpp
    src/Plugin.hpp
  RESOURCES
    "${PD_FONT_DIR}/Roboto-Regular.ttf"
  FORMATS VST3
  RC_INCLUDE_DIRS "${PD_FONT_DIR}"
)
