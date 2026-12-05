function(check_cli expected_status expected_output expected_error)
    execute_process(
        COMMAND "${DOCCHECK}" ${ARGN}
        RESULT_VARIABLE status
        OUTPUT_VARIABLE output
        ERROR_VARIABLE error
    )
    if(NOT status STREQUAL expected_status
       OR NOT output MATCHES "${expected_output}"
       OR NOT error MATCHES "${expected_error}")
        message(FATAL_ERROR
            "Arguments: ${ARGN}\nExpected status ${expected_status}, got ${status}\n"
            "Output: ${output}\nError: ${error}")
    endif()
endfunction()

check_cli(0 "doccheck" "" --help)
check_cli(2 "" "порог" "${SAMPLES}/calibration/01_sharp.png")
check_cli(2 "" "порог" "${SAMPLES}/calibration/01_sharp.png" --threshold NaN)
check_cli(2 "" "порог" "${SAMPLES}/calibration/01_sharp.png" --threshold inf)
check_cli(2 "" "порог" "${SAMPLES}/calibration/01_sharp.png" --threshold -1)
check_cli(2 "" "порог" "${SAMPLES}/calibration/01_sharp.png" --threshold 42pixels)
check_cli(1 "" "Не удалось открыть" "${SAMPLES}/unknown.png" --threshold 100)
check_cli(0 "снимок достаточно резкий" "" "${SAMPLES}/calibration/01_sharp.png" --threshold 0)
check_cli(0 "лучше переснять" "" "${SAMPLES}/test/06_motion.jpg" --threshold 1040400)
