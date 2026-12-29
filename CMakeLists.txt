cmake_minimum_required(VERSION 3.10)
project(xgc_chassis_hold VERSION 0.2.0 LANGUAGES CXX)
include(GNUInstallDirs)
include(CMakePackageConfigHelpers)
include(CTest)

option(XGC_CHASSIS_HOLD_WERROR "Treat compiler warnings as errors" OFF)
option(XGC_CHASSIS_HOLD_BUILD_UDP "Build component udp: the udp.v1 endpoint and the xgc-hold tool (needs xgc_xrpc udp)" ON)
option(XGC_CHASSIS_HOLD_BUILD_HTTP "Build component http: the http.v1 adapter for an xrpc http host (needs xgc_xrpc http, so Boost >= 1.70: not on bionic)" ON)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
list(APPEND CMAKE_MODULE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/cmake")
find_package(Threads REQUIRED)
find_package(XgcNlohmannJson REQUIRED)
find_package(xgc_state_machine 0.2.0 CONFIG REQUIRED)

# Component core: the domain (a state machine per robot), the transport-neutral JSON service and the facade a host
# instantiates. Needs the xgc-state-machine library and, at build time only, nlohmann-json; no header exposes either.
add_library(xgc_chassis_hold SHARED src/domain.cpp src/hold_machine.cpp src/service.cpp src/chassis_hold.cpp)
add_library(xgc_chassis_hold::core ALIAS xgc_chassis_hold)
set_target_properties(xgc_chassis_hold PROPERTIES EXPORT_NAME core VERSION ${PROJECT_VERSION} SOVERSION 2)
target_include_directories(xgc_chassis_hold PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include> $<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>)
target_link_libraries(xgc_chassis_hold PRIVATE xgc_state_machine::state_machine nlohmann_json::nlohmann_json Threads::Threads)
target_compile_options(xgc_chassis_hold PRIVATE -Wall -Wextra -Wpedantic)
if(XGC_CHASSIS_HOLD_WERROR)
  target_compile_options(xgc_chassis_hold PRIVATE -Werror)
endif()
install(TARGETS xgc_chassis_hold EXPORT xgc_chassis_holdCoreTargets
  LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR} ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR})
install(EXPORT xgc_chassis_holdCoreTargets NAMESPACE xgc_chassis_hold:: FILE xgc_chassis_holdCoreTargets.cmake
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/xgc_chassis_hold)

# Component udp: the udp.v1 endpoint for drivers and the xgc-hold command line tool. Needs the XRPC udp component
# (OpenSSL libcrypto and POSIX sockets only, GNU 7.5 and newer); no xrpc header is part of ours.
if(XGC_CHASSIS_HOLD_BUILD_UDP)
  find_package(xgc_xrpc 0.2.1 CONFIG REQUIRED COMPONENTS udp)
  add_library(xgc_chassis_hold_udp SHARED src/udp_endpoint.cpp)
  add_library(xgc_chassis_hold::udp ALIAS xgc_chassis_hold_udp)
  set_target_properties(xgc_chassis_hold_udp PROPERTIES EXPORT_NAME udp VERSION ${PROJECT_VERSION} SOVERSION 2
    INSTALL_RPATH "$ORIGIN")
  target_link_libraries(xgc_chassis_hold_udp PUBLIC xgc_chassis_hold PRIVATE xgc_xrpc::udp Threads::Threads)
  target_compile_options(xgc_chassis_hold_udp PRIVATE -Wall -Wextra -Wpedantic)
  add_executable(xgc-hold tools/xgc_hold.cpp)
  set_target_properties(xgc-hold PROPERTIES INSTALL_RPATH "$ORIGIN/../${CMAKE_INSTALL_LIBDIR}")
  target_link_libraries(xgc-hold PRIVATE xgc_chassis_hold xgc_xrpc::udp nlohmann_json::nlohmann_json)
  target_compile_options(xgc-hold PRIVATE -Wall -Wextra -Wpedantic)
  if(XGC_CHASSIS_HOLD_WERROR)
    target_compile_options(xgc_chassis_hold_udp PRIVATE -Werror)
    target_compile_options(xgc-hold PRIVATE -Werror)
  endif()
  install(TARGETS xgc_chassis_hold_udp EXPORT xgc_chassis_holdUdpTargets
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR} ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR})
  install(EXPORT xgc_chassis_holdUdpTargets NAMESPACE xgc_chassis_hold:: FILE xgc_chassis_holdUdpTargets.cmake
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/xgc_chassis_hold)
  install(TARGETS xgc-hold RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
endif()

# Component http: the adapter that serves the capability on an existing xrpc http.v1 host (world hosts). Its header
# names xrpc types, so xgc_xrpc::http is part of its interface.
if(XGC_CHASSIS_HOLD_BUILD_HTTP)
  find_package(xgc_xrpc 0.2.1 CONFIG REQUIRED COMPONENTS http)
  add_library(xgc_chassis_hold_http SHARED src/http_adapter.cpp)
  add_library(xgc_chassis_hold::http ALIAS xgc_chassis_hold_http)
  set_target_properties(xgc_chassis_hold_http PROPERTIES EXPORT_NAME http VERSION ${PROJECT_VERSION} SOVERSION 2
    INSTALL_RPATH "$ORIGIN")
  target_link_libraries(xgc_chassis_hold_http PUBLIC xgc_chassis_hold xgc_xrpc::http
    PRIVATE nlohmann_json::nlohmann_json Threads::Threads)
  target_compile_options(xgc_chassis_hold_http PRIVATE -Wall -Wextra -Wpedantic)
  if(XGC_CHASSIS_HOLD_WERROR)
    target_compile_options(xgc_chassis_hold_http PRIVATE -Werror)
  endif()
  install(TARGETS xgc_chassis_hold_http EXPORT xgc_chassis_holdHttpTargets
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR} ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR})
  install(EXPORT xgc_chassis_holdHttpTargets NAMESPACE xgc_chassis_hold:: FILE xgc_chassis_holdHttpTargets.cmake
    DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/xgc_chassis_hold)
endif()

# Headers of the components that were built.
install(DIRECTORY include/ DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
  PATTERN "udp_endpoint.hpp" EXCLUDE PATTERN "http_adapter.hpp" EXCLUDE)
if(XGC_CHASSIS_HOLD_BUILD_UDP)
  install(FILES include/xgc/chassis_hold/udp_endpoint.hpp DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/xgc/chassis_hold)
endif()
if(XGC_CHASSIS_HOLD_BUILD_HTTP)
  install(FILES include/xgc/chassis_hold/http_adapter.hpp DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/xgc/chassis_hold)
endif()
install(FILES contracts/chassis-hold.md contracts/index.json
  DESTINATION ${CMAKE_INSTALL_DATADIR}/xgc-chassis-hold/contracts)
configure_package_config_file(cmake/xgc_chassis_holdConfig.cmake.in
  ${CMAKE_CURRENT_BINARY_DIR}/xgc_chassis_holdConfig.cmake
  INSTALL_DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/xgc_chassis_hold)
write_basic_package_version_file(${CMAKE_CURRENT_BINARY_DIR}/xgc_chassis_holdConfigVersion.cmake
  VERSION ${PROJECT_VERSION} COMPATIBILITY SameMajorVersion)
install(FILES ${CMAKE_CURRENT_BINARY_DIR}/xgc_chassis_holdConfig.cmake
  ${CMAKE_CURRENT_BINARY_DIR}/xgc_chassis_holdConfigVersion.cmake
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/xgc_chassis_hold)

if(BUILD_TESTING)
  add_subdirectory(test)
endif()
