SECTIONS { . = 0x803E9000; .all : { *(.text.0) *(.text*) *(.rodata*) *(.sdata2*) *(.data*) *(.sdata*) *(.bss*) *(.sbss*) } /DISCARD/ : { *(.comment) *(.eh_frame*) *(.ARM*) *(.gnu*) *(.PPC.EMB*) } }
