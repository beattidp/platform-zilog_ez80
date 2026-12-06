OUTPUT_FORMAT("elf32-ez80")
OUTPUT_ARCH(ez80)
ENTRY(_start)

MEMORY
{
  RAM (rwx) : ORIGIN = 0x040000, LENGTH = 0x040000
}

__stack_top = ORIGIN(RAM) + LENGTH(RAM);

SECTIONS
{
  .text :
  {
    *(.text.startup*)
    *(.text*)
  } > RAM

  .rodata :
  {
    *(.rodata*)
  } > RAM

  .data :
  {
    *(.data*)
  } > RAM

  .bss :
  {
    __bss_start = .;
    *(.bss*)
    *(COMMON)
    __bss_end = .;
  } > RAM
}
