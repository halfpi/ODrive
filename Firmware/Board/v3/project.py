#!/usr/bin/env python3
"""
ODrive Firmware Build Script: clean and build commands.
Usage: python project.py clean | build [BOARD_VERSION]
"""
import os
import sys
import shutil
import subprocess
import platform
import multiprocessing


def find_msys2_bash():
    """Find MSYS2 bash path on Windows."""
    candidates = [
        os.environ.get("MSYS2_PATH", ""),
        r"C:\msys64",
        r"D:\msys64",
        os.path.expanduser(r"~\msys64"),
    ]
    for base in candidates:
        if not base or not os.path.isdir(base):
            continue
        bash_exe = os.path.join(base, "usr", "bin", "bash.exe")
        if os.path.isfile(bash_exe):
            return bash_exe
    return None


def win_to_msys2_path(p):
    """Convert Windows path to MSYS2 Unix-style path."""
    drive, tail = os.path.splitdrive(os.path.abspath(p))
    if drive:
        return "/" + drive[0].lower() + tail.replace("\\", "/")
    return p.replace("\\", "/")


def cmd_clean(board_dir):
    """Clean build directory."""
    build_dir = os.path.join(board_dir, "build")
    if os.path.isdir(build_dir):
        shutil.rmtree(build_dir)
        print(f"Cleaned: {build_dir}")
    else:
        print(f"Nothing to clean (not exists): {build_dir}")


def cmd_build(board_dir, board_version=None):
    """Configure and build."""
    toolchain = os.path.join(board_dir, "cmake", "arm-none-eabi-gcc.cmake")
    if not os.path.isfile(toolchain):
        print(f"Error: Toolchain not found: {toolchain}", file=sys.stderr)
        sys.exit(1)

    build_dir = os.path.join(board_dir, "build")
    os.makedirs(build_dir, exist_ok=True)

    toolchain_arg = "../cmake/arm-none-eabi-gcc.cmake"
    jobs = multiprocessing.cpu_count() or 2

    print(f"Board directory: {board_dir}")
    if board_version:
        print(f"Board version: {board_version}")

    cmake_cmd = ["cmake", "-G", "Ninja", f"-DCMAKE_TOOLCHAIN_FILE={toolchain_arg}"]
    if board_version:
        cmake_cmd.append(f"-DBOARD_VERSION={board_version}")
    cmake_cmd.append("..")

    if platform.system() == "Windows":
        bash = find_msys2_bash()
        if not bash:
            print("Error: MSYS2 not found. Please install MSYS2 or set MSYS2_PATH environment variable.", file=sys.stderr)
            sys.exit(1)
        msys2_build = win_to_msys2_path(build_dir)
        
        cmake_cmd_str = " ".join(cmake_cmd)
        script = (
            f"cd '{msys2_build}' && "
            f"{cmake_cmd_str} && "
            f"cmake --build . -j{jobs}"
        )
        ret = subprocess.run([bash, "-c", script], cwd=board_dir)
    else:
        ret = subprocess.run(cmake_cmd, cwd=build_dir, check=False)
        if ret.returncode == 0:
            ret = subprocess.run(["cmake", "--build", ".", f"-j{jobs}"], cwd=build_dir, check=False)

    if ret.returncode != 0:
        sys.exit(ret.returncode)
    print(f"Build complete: {build_dir}/*.elf .bin .hex")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("clean", "build"):
        print("Usage: python project.py clean | build [BOARD_VERSION]")
        print("  BOARD_VERSION: v3.6-24V (default), v3.6-56V, v3.5-24V, etc.")
        sys.exit(1)

    cmd = sys.argv[1]
    board_dir = os.path.dirname(os.path.abspath(__file__))
    board_version = sys.argv[2] if len(sys.argv) > 2 else None

    if cmd == "clean":
        cmd_clean(board_dir)
    else:
        cmd_build(board_dir, board_version)


if __name__ == "__main__":
    main()
