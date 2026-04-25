# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ODrive is a high-performance brushless motor controller firmware. This repository contains firmware for ODrive v3.x (NRND - Not Recommended for New Designs). The firmware runs on STM32 microcontrollers (STM32F4 for v3.x, STM32F7 for v4.x) using FreeRTOS.

## Build Commands

### Prerequisites
- ARM GNU Toolchain (`arm-none-eabi-gcc`)
- Python 3 with PyYAML, Jinja2, jsonschema
- For Tup build: Tup build system
- For CMake build: CMake 3.16+ and Ninja

### Building Firmware (CMake - Recommended)

```bash
cd Firmware/Board/v3
python project.py build          # Build with default board version (v3.6-24V)
BOARD_VERSION=v3.6-56V python project.py build  # Build specific board version
python project.py clean          # Clean build artifacts
```

### Building Firmware (Tup - Legacy)

```bash
cd Firmware
cp tup.config.default tup.config
# Edit tup.config to set CONFIG_BOARD_VERSION (e.g., v3.6-56V)
make                              # Build firmware
make flash                        # Flash via STLink
make dfu                          # Flash via DFU
```

### Generating Autogen Files

Before building, interface files must be generated from YAML definitions:

```bash
cd Firmware
python generate_autogen.py
```

This generates:
- `autogen/version.c` - Version information from git
- `autogen/interfaces.hpp` - C++ interface definitions
- `autogen/function_stubs.hpp` - Function stubs
- `autogen/endpoints.hpp` - Endpoint definitions
- `autogen/type_info.hpp` - Type information

### Running Python Tests

```bash
cd tools
./run_tests.py --test-rig-yaml test-rig-parallel.yaml
```

### Running Firmware Unit Tests

```bash
cd Firmware
# Set CONFIG_DOCTEST=true in tup.config, then:
make
./Tests/test_runner.exe
```

## Architecture

### Directory Structure

- **Firmware/**: Embedded firmware source
  - **MotorControl/**: Core motor control (FOC, encoder, controller, axis, motor)
  - **communication/**: USB, UART, I2C, CAN interfaces and ASCII protocol
  - **Drivers/**: STM32 HAL wrappers and gate driver code (DRV8301)
  - **Board/v3/**: Board-specific startup code, linker scripts, peripheral init
  - **fibre-cpp/**: Communication protocol implementation
  - **ThirdParty/**: FreeRTOS, CMSIS, STM32 HAL, USB Device Library
  - **autogen/**: Generated interface files (not in source control)

- **tools/**: Python library and utilities
  - **odrive/**: Main Python package for device interaction
  - **odrivetool**: CLI tool for configuring and controlling ODrive

- **GUI/**: Vue.js/Electron GUI application

- **docs/**: Sphinx documentation

### Key Components

**MotorControl System**:
- `Axis`: Top-level container for one motor axis, manages state machine
- `Motor`: Motor physics and calibration
- `Encoder`: Position feedback (incremental, absolute, hall sensors)
- `Controller`: Position/velocity/current control loops
- `FOC`: Field-oriented control implementation
- `TrapezoidalTrajectory`: Motion planning

**Communication**:
- Native USB protocol via `fibre` library
- ASCII protocol for simple serial commands
- CAN simple protocol for CAN bus communication

**Interface Generation**:
- `odrive-interface.yaml` defines all properties, functions, and objects
- Jinja2 templates generate C++ headers and Python enums
- Changes to the interface require regenerating autogen files

### Board Versions

Supported v3.x variants: v3.2, v3.3, v3.4-24V, v3.4-48V, v3.5-24V, v3.5-48V, v3.6-24V, v3.6-56V

Board version is set via `CONFIG_BOARD_VERSION` (Tup) or `BOARD_VERSION` env var (CMake).

### FreeRTOS Tasks

- Axis task: Motor control loop (highest priority)
- USB task: Handle USB communication
- UART task: Serial communication
- CAN task: CAN bus handling

## Important Patterns

### Don't use `std::isnan`
Use `is_nan()` from `utils.hpp` instead. `std::isnan` is incompatible with `-ffast-math`.

### Interface Changes
When modifying `odrive-interface.yaml`:
1. Regenerate autogen files: `python generate_autogen.py`
2. Update Python enums: They are auto-generated from the YAML

### Configuration Storage
Configuration is stored in STM32 flash. Use `config_manager` for reading/writing. The `BoardConfig_t` and axis-specific configs are persisted.

### Error Handling
Errors are tracked as flags on each component. Use `Error` enum from generated interfaces. Check `odrv.any_error()` for system-wide error state.

## Documentation

Developer guide: `docs/developer-guide.rst`
User documentation: https://docs.odriverobotics.com/
