cmake_minimum_required(VERSION 3.10)
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
  # Installed mode: build the tests against the installed packages (CI runs this after dpkg -i).
  project(InstalledChassisHoldTests LANGUAGES CXX)
  include(CTest)
  option(XGC_CHASSIS_HOLD_WERROR "Treat compiler warnings as errors" OFF)
  set(CMAKE_CXX_STANDARD 17)
  set(CMAKE_CXX_STANDARD_REQUIRED ON)
  set(CMAKE_CXX_EXTENSIONS OFF)
  list(APPEND CMAKE_MODULE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/../cmake")
  find_package(Threads REQUIRED)
  find_package(XgcNlohmannJson REQUIRED)
  find_package(xgc_chassis_hold 0.2.0 CONFIG REQUIRED COMPONENTS core udp OPTIONAL_COMPONENTS http)
  find_package(xgc_xrpc 0.2.1 CONFIG REQUIRED COMPONENTS udp)
  find_program(XGC_HOLD_CLI xgc-hold)
  if(NOT XGC_HOLD_CLI)
    message(FATAL_ERROR "xgc-hold was not found: install libxgc-chassis-hold2")
  endif()
  add_test(NAME chassis_hold_installed_contract_document COMMAND ${CMAKE_COMMAND} -E compare_files
    ${CMAKE_CURRENT_SOURCE_DIR}/../contracts/chassis-hold.md
    /usr/share/xgc-chassis-hold/contracts/chassis-hold.md)
  add_test(NAME chassis_hold_installed_contract_index COMMAND ${CMAKE_COMMAND} -E compare_files
    ${CMAKE_CURRENT_SOURCE_DIR}/../contracts/index.json
    /usr/share/xgc-chassis-hold/contracts/index.json)
endif()

function(chassis_hold_test name)
  add_executable(chassis_hold_${name} ${name}.cpp)
  target_link_libraries(chassis_hold_${name} PRIVATE xgc_chassis_hold::core nlohmann_json::nlohmann_json Threads::Threads)
  target_compile_options(chassis_hold_${name} PRIVATE -Wall -Wextra -Wpedantic)
  if(XGC_CHASSIS_HOLD_WERROR)
    target_compile_options(chassis_hold_${name} PRIVATE -Werror)
  endif()
  add_test(NAME chassis_hold_${name} COMMAND chassis_hold_${name})
  set_tests_properties(chassis_hold_${name} PROPERTIES TIMEOUT 120)
endfunction()

chassis_hold_test(domain_test)
chassis_hold_test(service_test)
chassis_hold_test(facade_test)
chassis_hold_test(concurrency_test)
chassis_hold_test(tick_test)

add_executable(chassis_hold_trace_test hold_trace_test.cpp)
target_link_libraries(chassis_hold_trace_test PRIVATE xgc_chassis_hold::core)
add_test(NAME chassis_hold_trace_test COMMAND chassis_hold_trace_test
  ${CMAKE_CURRENT_SOURCE_DIR}/golden/hold_trace.golden)

option(XGC_CHASSIS_HOLD_BUILD_BENCHMARKS "Build opt-in public API cost measurements" OFF)
if(XGC_CHASSIS_HOLD_BUILD_BENCHMARKS)
  add_executable(chassis_hold_cost_bench hold_cost_bench.cpp)
  target_link_libraries(chassis_hold_cost_bench PRIVATE xgc_chassis_hold::core)
  add_executable(chassis_hold_handoff_bench hold_handoff_bench.cpp)
  target_link_libraries(chassis_hold_handoff_bench PRIVATE xgc_chassis_hold::core Threads::Threads)
endif()

# In a full product checkout, lexically inventory reviewed driver call sites.
# This source check is repeated in installed mode; native driver runtime tests
# establish execution. Standalone consumers need no robotics checkout.
set(XGC_CHASSIS_HOLD_ROBOTICS_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../../../robotics"
  CACHE PATH "Native robotics sources for the HOLD lexical callsite inventory")
if(EXISTS "${XGC_CHASSIS_HOLD_ROBOTICS_ROOT}/wheeltec/onboard/ros1/chassis/src/turn_on_wheeltec_robot/src/wheeltec_robot.cpp"
    AND EXISTS "${XGC_CHASSIS_HOLD_ROBOTICS_ROOT}/agilex/onboard/ros1/chassis/src/scout_base/src/scout_messenger.cpp")
  find_package(PythonInterp 3 REQUIRED)
  add_test(NAME chassis_hold_native_driver_contract_test COMMAND ${PYTHON_EXECUTABLE}
    ${CMAKE_CURRENT_SOURCE_DIR}/native_driver_contract_test.py
    --robotics-root ${XGC_CHASSIS_HOLD_ROBOTICS_ROOT})
  set_tests_properties(chassis_hold_native_driver_contract_test PROPERTIES TIMEOUT 10)
endif()

# The udp.v1 endpoint with the xrpc client, and the xgc-hold tool; $TMPDIR holds the key files of the tests.
if(TARGET xgc_chassis_hold::udp)
  add_executable(chassis_hold_udp_endpoint_test udp_endpoint_test.cpp)
  target_link_libraries(chassis_hold_udp_endpoint_test PRIVATE xgc_chassis_hold::udp xgc_xrpc::udp
    nlohmann_json::nlohmann_json Threads::Threads)
  target_compile_options(chassis_hold_udp_endpoint_test PRIVATE -Wall -Wextra -Wpedantic)
  if(XGC_CHASSIS_HOLD_WERROR)
    target_compile_options(chassis_hold_udp_endpoint_test PRIVATE -Werror)
  endif()
  add_test(NAME chassis_hold_udp_endpoint_test COMMAND chassis_hold_udp_endpoint_test)
  set_tests_properties(chassis_hold_udp_endpoint_test PROPERTIES TIMEOUT 180
    ENVIRONMENT "TMPDIR=${CMAKE_CURRENT_BINARY_DIR}")

  if(TARGET xgc-hold)
    set(_xgc_hold_cli $<TARGET_FILE:xgc-hold>)
  else()
    set(_xgc_hold_cli ${XGC_HOLD_CLI})
  endif()
  add_executable(chassis_hold_cli_test hold_cli_test.cpp)
  target_link_libraries(chassis_hold_cli_test PRIVATE xgc_chassis_hold::udp xgc_xrpc::udp
    nlohmann_json::nlohmann_json Threads::Threads)
  target_compile_options(chassis_hold_cli_test PRIVATE -Wall -Wextra -Wpedantic)
  if(XGC_CHASSIS_HOLD_WERROR)
    target_compile_options(chassis_hold_cli_test PRIVATE -Werror)
  endif()
  add_test(NAME chassis_hold_cli_test COMMAND chassis_hold_cli_test ${_xgc_hold_cli})
  set_tests_properties(chassis_hold_cli_test PROPERTIES TIMEOUT 180
    ENVIRONMENT "TMPDIR=${CMAKE_CURRENT_BINARY_DIR}")

  # The driver shapes of the README (Wheeltec, Scout) with stand-ins for their devices, called over udp.v1.
  add_executable(chassis_hold_host_shapes_udp_test host_shapes_udp_test.cpp)
  target_link_libraries(chassis_hold_host_shapes_udp_test PRIVATE xgc_chassis_hold::udp xgc_xrpc::udp
    nlohmann_json::nlohmann_json Threads::Threads)
  target_compile_options(chassis_hold_host_shapes_udp_test PRIVATE -Wall -Wextra -Wpedantic)
  if(XGC_CHASSIS_HOLD_WERROR)
    target_compile_options(chassis_hold_host_shapes_udp_test PRIVATE -Werror)
  endif()
  add_test(NAME chassis_hold_host_shapes_udp_test COMMAND chassis_hold_host_shapes_udp_test)
  set_tests_properties(chassis_hold_host_shapes_udp_test PROPERTIES TIMEOUT 180
    ENVIRONMENT "TMPDIR=${CMAKE_CURRENT_BINARY_DIR}")
endif()

# The http.v1 adapter on a real xrpc http host over a Unix socket; $TMPDIR holds the socket directories of the tests.
if(TARGET xgc_chassis_hold::http)
  add_executable(chassis_hold_http_adapter_test http_adapter_test.cpp)
  target_link_libraries(chassis_hold_http_adapter_test PRIVATE xgc_chassis_hold::http nlohmann_json::nlohmann_json
    Threads::Threads)
  target_compile_options(chassis_hold_http_adapter_test PRIVATE -Wall -Wextra -Wpedantic)
  if(XGC_CHASSIS_HOLD_WERROR)
    target_compile_options(chassis_hold_http_adapter_test PRIVATE -Werror)
  endif()
  add_test(NAME chassis_hold_http_adapter_test COMMAND chassis_hold_http_adapter_test)
  set_tests_properties(chassis_hold_http_adapter_test PROPERTIES TIMEOUT 180
    ENVIRONMENT "TMPDIR=${CMAKE_CURRENT_BINARY_DIR}")
endif()

if(TARGET xgc_chassis_hold::http)
  # The world-host shapes of the README (Gazebo, XSIM) with stand-ins for their worlds, on a real xrpc http host.
  add_executable(chassis_hold_host_shapes_http_test host_shapes_http_test.cpp)
  target_link_libraries(chassis_hold_host_shapes_http_test PRIVATE xgc_chassis_hold::http nlohmann_json::nlohmann_json
    Threads::Threads)
  target_compile_options(chassis_hold_host_shapes_http_test PRIVATE -Wall -Wextra -Wpedantic)
  if(XGC_CHASSIS_HOLD_WERROR)
    target_compile_options(chassis_hold_host_shapes_http_test PRIVATE -Werror)
  endif()
  add_test(NAME chassis_hold_host_shapes_http_test COMMAND chassis_hold_host_shapes_http_test)
  set_tests_properties(chassis_hold_host_shapes_http_test PROPERTIES TIMEOUT 180
    ENVIRONMENT "TMPDIR=${CMAKE_CURRENT_BINARY_DIR}")
endif()
