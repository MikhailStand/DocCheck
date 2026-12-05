cmake_minimum_required(VERSION 3.20)
project(DocCheck VERSION 0.1.0 LANGUAGES CXX)

find_package(OpenCV 4 REQUIRED COMPONENTS core imgcodecs)

add_library(doccheck_sharpness src/sharpness.cpp)
target_compile_features(doccheck_sharpness PUBLIC cxx_std_17)
target_include_directories(doccheck_sharpness PUBLIC src)
add_executable(doccheck src/main.cpp)
target_link_libraries(doccheck PRIVATE doccheck_sharpness opencv_imgcodecs)

include(CTest)
if(BUILD_TESTING)
    add_executable(sharpness_tests tests/sharpness_tests.cpp)
    target_link_libraries(sharpness_tests PRIVATE doccheck_sharpness)
    add_test(NAME sharpness COMMAND sharpness_tests)
    add_test(
        NAME cli
        COMMAND ${CMAKE_COMMAND}
            "-DDOCCHECK=$<TARGET_FILE:doccheck>"
            "-DSAMPLES=${CMAKE_CURRENT_SOURCE_DIR}/experiments/samples"
            -P "${CMAKE_CURRENT_SOURCE_DIR}/tests/cli_tests.cmake"
    )
endif()
