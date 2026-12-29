ENTRY(Reset_Handler)
MEMORY { FLASH (rx): ORIGIN = 0x08000000, LENGTH = 123K   NODE (r): ORIGIN = 0x0801EFF8, LENGTH = 8   PARAM (r): ORIGIN = 0x0801F000, LENGTH = 4K   RAM (xrw): ORIGIN = 0x20000000, LENGTH = 32K }
_estack = ORIGIN(RAM)+LENGTH(RAM);
NODE_NUMBER = 0x0801EFF8;
NODE_NUMBER = 0x0801EFF8;
SECTIONS {
  .isr_vector : { KEEP(*(.isr_vector)) } >FLASH
  .text : { *(.text*) *(.rodata*) KEEP(*(.init)) KEEP(*(.fini)) . = ALIGN(4); _etext = .; } >FLASH
  .ARM.exidx : { *(.ARM.exidx*) } >FLASH
  .init_array : { __preinit_array_start = .; KEEP(*(.preinit_array*)) __preinit_array_end = .; __init_array_start = .; KEEP(*(.init_array*)) __init_array_end = .; } >FLASH
  _sidata = LOADADDR(.data);
  .data : { _sdata = .; *(.ramfunc*) *(.data*) . = ALIGN(4); _edata = .; } >RAM AT>FLASH
  .bss (NOLOAD) : { _sbss = .; *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; end = .; } >RAM
}
