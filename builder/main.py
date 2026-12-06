"""SCons build script for the Zilog eZ80 PlatformIO platform.

Supports both:
- Pure-assembly projects (``.s`` / ``.S`` via ``ez80-elf-as`` + ``ez80-elf-ld``),
  recommended while ``gcc-ez80`` is under active development.
- Bare-metal C projects (``ez80-elf-gcc`` with ``-ffreestanding -nostdlib``).

Produces ``program.elf``, ``program.hex`` (Intel HEX), and ``program.bin``,
and wires ``upload`` to ``builder/upload.py`` (``zilog-smartcable``).
"""

import os
import subprocess
from SCons.Script import (
    COMMAND_LINE_TARGETS,
    AlwaysBuild,
    Builder,
    Default,
    DefaultEnvironment,
)

env = DefaultEnvironment()
platform = env.PioPlatform()
board = env.BoardConfig()

# Ensure ~/.local/bin (where ez80-elf-* toolchain is installed) is on PATH
local_bin = os.path.expanduser("~/.local/bin")
if os.path.isdir(local_bin):
    env.PrependENVPath("PATH", local_bin)

mcu = board.get("build.mcu", "ez80l92")
mode = board.get("build.mode", "adl")
# -madl selects 24-bit ADL mode (default on eZ80); -mz80 selects 16-bit Z80 mode.
mode_flag = "-madl" if mode == "adl" else "-mz80"

ldscript_name = board.get("build.ldscript", f"{mcu}_sram.ld")
ldscript_path = (
    ldscript_name
    if os.path.isabs(ldscript_name)
    else os.path.join(platform.get_dir(), "ldscripts", ldscript_name)
)

env.Replace(
    AR="ez80-elf-ar",
    AS="ez80-elf-as",
    CC="ez80-elf-gcc",
    CXX="ez80-elf-gcc",
    GDB="ez80-elf-gdb",
    OBJCOPY="ez80-elf-objcopy",
    RANLIB="ez80-elf-ranlib",
    SIZETOOL="ez80-elf-size",
    ARFLAGS=["rc"],
    ASCOM="$AS $ASFLAGS -o $TARGET $SOURCE",
    ASPPCOM="$AS $ASFLAGS -o $TARGET $SOURCE",
    PROGSUFFIX=".elf",
    SIZEPROGREGEXP=r"^(?:\.text|\.data|\.rodata)\s+(\d+).*",
    SIZEDATAREGEXP=r"^(?:\.data|\.bss)\s+(\d+).*",
    SIZECHECKCMD=["$SIZETOOL", "-B", "-d", "$SOURCES"],
    SIZEPRINTCMD="$SIZETOOL -B -d $SOURCES",
)

env.Append(
    ASFLAGS=["-ez80"],
    CCFLAGS=[
        "-ffreestanding",
        "-Os",
        "-Wall",
        f"-mcpu={mcu}",
        mode_flag,
    ],
    CPPDEFINES=[
        ("F_CPU", board.get("build.f_cpu", "50000000L")),
    ],
    LINKFLAGS=[
        "-nostdlib",
        "-nostartfiles",
        f"-mcpu={mcu}",
        mode_flag,
        f"-Wl,-T,{ldscript_path}",
    ],
)

# Optionally include default crt0.S startup; set board_build.crt0 = false
# for standalone assembly projects that define their own _start.
if str(board.get("build.crt0", "true")).lower() != "false":
    crt0_src = os.path.join(platform.get_dir(), "startup", "crt0.S")
    crt0_obj = env.Command(
        os.path.join("$BUILD_DIR", "crt0.o"),
        crt0_src,
        "$AS $ASFLAGS -o $TARGET $SOURCE",
    )
    env.Append(PIOBUILDFILES=[crt0_obj])

env.Append(
    BUILDERS=dict(
        ElfToHex=Builder(
            action=env.VerboseAction(
                "$OBJCOPY -O ihex $SOURCE $TARGET",
                "Building $TARGET",
            ),
            suffix=".hex",
        ),
        ElfToBin=Builder(
            action=env.VerboseAction(
                "$OBJCOPY -O binary $SOURCE $TARGET",
                "Building $TARGET",
            ),
            suffix=".bin",
        ),
    )
)

target_elf = None
if "nobuild" in COMMAND_LINE_TARGETS:
    target_elf = os.path.join("$BUILD_DIR", "${PROGNAME}.elf")
    target_hex = os.path.join("$BUILD_DIR", "${PROGNAME}.hex")
    target_bin = os.path.join("$BUILD_DIR", "${PROGNAME}.bin")
else:
    target_elf = env.BuildProgram()
    target_hex = env.ElfToHex(os.path.join("$BUILD_DIR", "${PROGNAME}"), target_elf)
    target_bin = env.ElfToBin(os.path.join("$BUILD_DIR", "${PROGNAME}"), target_elf)
    env.Depends(target_hex, "checkprogsize")

AlwaysBuild(env.Alias("nobuild", target_hex))
target_buildprog = env.Alias("buildprog", target_hex, target_hex)

target_size = env.Alias(
    "size",
    target_elf,
    env.VerboseAction("$SIZEPRINTCMD", "Calculating size $SOURCE"),
)
AlwaysBuild(target_size)

upload_script = os.path.join(platform.get_dir(), "builder", "upload.py")
upload_protocol = env.subst("$UPLOAD_PROTOCOL") or board.get(
    "upload.protocol", "smartcable"
)

if upload_protocol == "smartcable":
    upload_actions = [
        env.VerboseAction(
            lambda target, source, env: subprocess.call(
                [
                    "python3",
                    upload_script,
                    str(source[0]),
                    env.subst("$UPLOAD_PORT"),
                    str(board.get("upload.reset", "false")),
                ]
            ),
            "Uploading $SOURCE via Zilog USB Smart Cable",
        )
    ]
else:
    upload_actions = [env.VerboseAction("$UPLOADCMD", "Uploading $SOURCE")]

target_upload = env.Alias("upload", target_hex, upload_actions)
AlwaysBuild(target_upload)

Default([target_buildprog, target_size])
