# The project that "pd export" fills in (plan/DECISIONS.md D-004, D-008): an iPlug2 effect whose audio path is pd_plugin_dsp.hpp
# over the generated engine in src/Engine.cpp. It is not buildable as it stands, since the engine is generated.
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

# The engine must give the same numbers as pd render (D-003): no fused multiply-add, and no -march or /arch option.
if(MSVC)
  add_compile_options(/fp:precise)
else()
  add_compile_options(-ffp-contract=off)
endif()

iplug_add_plugin(${PROJECT_NAME}
  SOURCES
    src/Plugin.cpp
    src/Plugin.hpp
    src/Engine.cpp
    src/Engine.hpp
    src/pd_runtime.hpp
    src/pd_plugin_dsp.hpp
  RESOURCES
    "${PD_FONT_DIR}/Roboto-Regular.ttf"
  FORMATS VST3
  RC_INCLUDE_DIRS "${PD_FONT_DIR}"
)
