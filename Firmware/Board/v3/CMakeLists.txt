# ODrive v3.x - CMake + arm-none-eabi-gcc + Ninja
# Usage: python project.py clean | build

cmake_minimum_required(VERSION 3.16)

set(CMAKE_SYSTEM_NAME Generic)
set(CMAKE_SYSTEM_PROCESSOR arm)
set(CMAKE_TRY_COMPILE_TARGET_TYPE STATIC_LIBRARY)

project(ODriveFirmware LANGUAGES C CXX ASM)

set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)

set(BOARD_DIR ${CMAKE_CURRENT_SOURCE_DIR})
set(FIRMWARE_DIR ${BOARD_DIR}/../..)

if(NOT DEFINED BOARD_VERSION)
    set(BOARD_VERSION "v3.6-24V")
endif()

string(REGEX MATCH "v3\.([0-9]+)" BOARD_MINOR ${BOARD_VERSION})
set(HW_VERSION_MAJOR 3)
set(HW_VERSION_MINOR ${CMAKE_MATCH_1})

if(BOARD_VERSION MATCHES "24V")
    set(HW_VERSION_VOLTAGE 24)
elseif(BOARD_VERSION MATCHES "48V")
    set(HW_VERSION_VOLTAGE 48)
elseif(BOARD_VERSION MATCHES "56V")
    set(HW_VERSION_VOLTAGE 56)
else()
    set(HW_VERSION_VOLTAGE 24)
endif()

message(STATUS "Board Version: ${BOARD_VERSION}")
message(STATUS "HW_VERSION_MAJOR=${HW_VERSION_MAJOR}, HW_VERSION_MINOR=${HW_VERSION_MINOR}, VOLTAGE=${HW_VERSION_VOLTAGE}")

add_compile_options(
  -Wall
  -Wextra
  -Wdouble-promotion
  -Wfloat-conversion
  -Wno-psabi
  -Wno-nonnull
  -fdata-sections
  -ffunction-sections
)

add_compile_definitions(
  USE_HAL_DRIVER
  STM32F405xx
  ARM_MATH_CM4
  __FPU_PRESENT=1
  HW_VERSION_MAJOR=${HW_VERSION_MAJOR}
  HW_VERSION_MINOR=${HW_VERSION_MINOR}
  HW_VERSION_VOLTAGE=${HW_VERSION_VOLTAGE}
  FIBRE_ENABLE_SERVER
  "__weak=__attribute__((weak))"
  "__packed=__attribute__((__packed__))"
)

set(INC
  ${BOARD_DIR}/Inc
  ${FIRMWARE_DIR}
  ${FIRMWARE_DIR}/autogen
  ${FIRMWARE_DIR}/MotorControl
  ${FIRMWARE_DIR}/fibre-cpp/include
  ${FIRMWARE_DIR}/fibre-cpp/include/fibre
  ${FIRMWARE_DIR}/ThirdParty/CMSIS/Include
  ${FIRMWARE_DIR}/ThirdParty/CMSIS/Device/ST/STM32F4xx/Include
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Inc
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Inc/Legacy
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/include
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/CMSIS_RTOS
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/portable/GCC/ARM_CM4F
  ${FIRMWARE_DIR}/ThirdParty/STM32_USB_Device_Library/Core/Inc
  ${FIRMWARE_DIR}/ThirdParty/STM32_USB_Device_Library/Class/CDC/Inc
  ${FIRMWARE_DIR}/Drivers/DRV8301
  ${FIRMWARE_DIR}/Drivers/STM32
  ${FIRMWARE_DIR}/communication
  ${FIRMWARE_DIR}/communication/can
)

set(STARTUP_ASM ${BOARD_DIR}/startup_stm32f405xx.s)

set(BOARD_SRC
  ${BOARD_DIR}/board.cpp
  ${BOARD_DIR}/Src/main.c
  ${BOARD_DIR}/Src/adc.c
  ${BOARD_DIR}/Src/can.c
  ${BOARD_DIR}/Src/dma.c
  ${BOARD_DIR}/Src/freertos.c
  ${BOARD_DIR}/Src/gpio.c
  ${BOARD_DIR}/Src/i2c.c
  ${BOARD_DIR}/Src/spi.c
  ${BOARD_DIR}/Src/tim.c
  ${BOARD_DIR}/Src/usart.c
  ${BOARD_DIR}/Src/usb_device.c
  ${BOARD_DIR}/Src/usbd_cdc_if.c
  ${BOARD_DIR}/Src/usbd_conf.c
  ${BOARD_DIR}/Src/usbd_desc.c
  ${BOARD_DIR}/Src/stm32f4xx_hal_msp.c
  ${BOARD_DIR}/Src/stm32f4xx_hal_timebase_TIM.c
  ${BOARD_DIR}/Src/stm32f4xx_it.c
  ${BOARD_DIR}/Src/system_stm32f4xx.c
)

set(FREERTOS_SRC
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/croutine.c
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/event_groups.c
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/list.c
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/queue.c
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/stream_buffer.c
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/tasks.c
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/timers.c
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/CMSIS_RTOS/cmsis_os.c
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/portable/MemMang/heap_4.c
  ${FIRMWARE_DIR}/ThirdParty/FreeRTOS/Source/portable/GCC/ARM_CM4F/port.c
)

set(HAL_SRC
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_adc.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_adc_ex.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_can.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_cortex.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_dma.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_dma_ex.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_flash.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_flash_ex.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_flash_ramfunc.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_gpio.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_i2c.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_i2c_ex.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_pcd.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_pcd_ex.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_pwr.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_pwr_ex.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_rcc.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_rcc_ex.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_spi.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_tim.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_tim_ex.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_hal_uart.c
  ${FIRMWARE_DIR}/ThirdParty/STM32F4xx_HAL_Driver/Src/stm32f4xx_ll_usb.c
)

set(USB_SRC
  ${FIRMWARE_DIR}/ThirdParty/STM32_USB_Device_Library/Core/Src/usbd_core.c
  ${FIRMWARE_DIR}/ThirdParty/STM32_USB_Device_Library/Core/Src/usbd_ctlreq.c
  ${FIRMWARE_DIR}/ThirdParty/STM32_USB_Device_Library/Core/Src/usbd_ioreq.c
  ${FIRMWARE_DIR}/ThirdParty/STM32_USB_Device_Library/Class/CDC/Src/usbd_cdc.c
)

set(FIBRE_SRC
  ${FIRMWARE_DIR}/fibre-cpp/fibre.cpp
  ${FIRMWARE_DIR}/fibre-cpp/legacy_protocol.cpp
)

set(MOTORCTRL_SRC
  ${FIRMWARE_DIR}/MotorControl/utils.cpp
  ${FIRMWARE_DIR}/MotorControl/arm_sin_f32.c
  ${FIRMWARE_DIR}/MotorControl/arm_cos_f32.c
  ${FIRMWARE_DIR}/MotorControl/low_level.cpp
  ${FIRMWARE_DIR}/MotorControl/axis.cpp
  ${FIRMWARE_DIR}/MotorControl/motor.cpp
  ${FIRMWARE_DIR}/MotorControl/thermistor.cpp
  ${FIRMWARE_DIR}/MotorControl/encoder.cpp
  ${FIRMWARE_DIR}/MotorControl/endstop.cpp
  ${FIRMWARE_DIR}/MotorControl/acim_estimator.cpp
  ${FIRMWARE_DIR}/MotorControl/mechanical_brake.cpp
  ${FIRMWARE_DIR}/MotorControl/controller.cpp
  ${FIRMWARE_DIR}/MotorControl/foc.cpp
  ${FIRMWARE_DIR}/MotorControl/open_loop_controller.cpp
  ${FIRMWARE_DIR}/MotorControl/oscilloscope.cpp
  ${FIRMWARE_DIR}/MotorControl/sensorless_estimator.cpp
  ${FIRMWARE_DIR}/MotorControl/trapTraj.cpp
  ${FIRMWARE_DIR}/MotorControl/pwm_input.cpp
  ${FIRMWARE_DIR}/MotorControl/main.cpp
)

set(COMM_SRC
  ${FIRMWARE_DIR}/communication/communication.cpp
  ${FIRMWARE_DIR}/communication/ascii_protocol.cpp
  ${FIRMWARE_DIR}/communication/interface_uart.cpp
  ${FIRMWARE_DIR}/communication/interface_usb.cpp
  ${FIRMWARE_DIR}/communication/interface_i2c.cpp
  ${FIRMWARE_DIR}/communication/can/can_simple.cpp
  ${FIRMWARE_DIR}/communication/can/odrive_can.cpp
)

set(DRIVER_SRC
  ${FIRMWARE_DIR}/Drivers/DRV8301/drv8301.cpp
  ${FIRMWARE_DIR}/Drivers/STM32/stm32_system.cpp
  ${FIRMWARE_DIR}/Drivers/STM32/stm32_gpio.cpp
  ${FIRMWARE_DIR}/Drivers/STM32/stm32_nvm.c
  ${FIRMWARE_DIR}/Drivers/STM32/stm32_spi_arbiter.cpp
)

set(SYS_SRC
  ${FIRMWARE_DIR}/syscalls.c
  ${FIRMWARE_DIR}/FreeRTOS-openocd.c
)

# Autogen files - generated before build
set(AUTOGEN_SRC
  ${FIRMWARE_DIR}/autogen/version.c
)

# Check if autogen files exist, warn if not
if(NOT EXISTS ${FIRMWARE_DIR}/autogen/interfaces.hpp)
    message(WARNING "autogen files not found. Run: python generate_autogen.py")
endif()

if(EXISTS ${FIRMWARE_DIR}/autogen/version.c)
  list(APPEND SYS_SRC ${FIRMWARE_DIR}/autogen/version.c)
endif()

add_executable(${PROJECT_NAME}.elf
  ${BOARD_SRC}
  ${FREERTOS_SRC}
  ${HAL_SRC}
  ${USB_SRC}
  ${FIBRE_SRC}
  ${MOTORCTRL_SRC}
  ${COMM_SRC}
  ${DRIVER_SRC}
  ${SYS_SRC}
)

target_sources(${PROJECT_NAME}.elf PRIVATE ${STARTUP_ASM})
set_source_files_properties(${STARTUP_ASM} PROPERTIES LANGUAGE ASM)
set_target_properties(${PROJECT_NAME}.elf PROPERTIES LINKER_LANGUAGE CXX)

target_compile_options(${PROJECT_NAME}.elf PRIVATE
  $<$<COMPILE_LANGUAGE:CXX>:-fno-exceptions -Wno-register>
)

target_include_directories(${PROJECT_NAME}.elf PRIVATE ${INC})

set(LINKER_SCRIPT ${BOARD_DIR}/STM32F405RGTx_FLASH.ld)
target_link_options(${PROJECT_NAME}.elf PRIVATE
  -T${LINKER_SCRIPT}
  -u_printf_float
  -u_scanf_float
  -Wl,--undefined=uxTopUsedPriority
  -Wl,--cref
  -lm
  -lc
  -lnosys
)
target_link_directories(${PROJECT_NAME}.elf PRIVATE ${FIRMWARE_DIR}/ThirdParty/CMSIS/Lib/GCC)
target_link_libraries(${PROJECT_NAME}.elf PRIVATE arm_cortexM4lf_math)

add_custom_command(TARGET ${PROJECT_NAME}.elf POST_BUILD
  COMMAND arm-none-eabi-objcopy -O binary $<TARGET_FILE:${PROJECT_NAME}.elf> ${PROJECT_NAME}.bin
  COMMAND arm-none-eabi-objcopy -O ihex $<TARGET_FILE:${PROJECT_NAME}.elf> ${PROJECT_NAME}.hex
  COMMAND arm-none-eabi-size $<TARGET_FILE:${PROJECT_NAME}.elf>
  BYPRODUCTS ${PROJECT_NAME}.bin ${PROJECT_NAME}.hex
  COMMENT "Generating bin and hex files"
)

message(STATUS "Build Type: ${CMAKE_BUILD_TYPE}")
message(STATUS "Linker Script: ${LINKER_SCRIPT}")
