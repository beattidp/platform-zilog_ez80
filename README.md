# platform-zilog_ez80

PlatformIO custom development platform for the **Zilog eZ80** family, using:
- `ez80-elf-as` / `ez80-elf-ld` / `ez80-elf-objcopy` / `ez80-elf-gcc` (from [binutils-ez80](https://github.com/beattidp/binutils-ez80) and [gcc-ez80](https://github.com/beattidp/gcc-ez80), expected on `PATH` or `~/.local/bin`)
- [zilog-smartcable](https://github.com/beattidp/zilog-smartcable) (`zilog-tools`) for ZDI upload and GDB RSP debugging

> **Note on C compiler maturity:** [gcc-ez80](https://github.com/beattidp/gcc-ez80) is under active development and does not yet include `libgcc`/`libc`. Pure-assembly projects (`src/*.s` with `board_build.crt0 = false`) are the primary path for functional eZ80L92 binaries today.

## Quick Start (`platformio.ini`)

### Assembly-First (eZ80L92, recommended)

```ini
[env:ez80l92]
platform = symlink:///home/<username>/Documents/antigravity/eZ80-PlatformIO/platform-zilog_ez80
board = ez80l92_dev
board_build.crt0 = false
```

### Bare-Metal C (experimental)

```ini
[env:ez80l92]
platform = symlink:///home/<username>/Documents/antigravity/eZ80-PlatformIO/platform-zilog_ez80
board = ez80l92_dev
```

## Supported Boards

| Board ID | MCU | Default Mode | Linker Script |
| :--- | :--- | :--- | :--- |
| `ez80l92_dev` | `ez80l92` | ADL (24-bit) | `ez80l92_sram.ld` |
| `ez80f91_dev` | `ez80f91` | ADL (24-bit) | `ez80f91_sram.ld` |

## Commands

- Build: `pio run`
- Upload via Zilog USB Smart Cable: `pio run -t upload`
- Debug via GDB RSP (`zilog-smartcable gdbserver`): `pio debug`
