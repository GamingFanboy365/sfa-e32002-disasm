SECTIONS { . = 0x803E4000; .all : { *(.head) *(.text*) *(.rodata*) *(.sdata2*) *(.data*) *(.sdata*) *(.bss*) *(.sbss*) } /DISCARD/ : { *(.comment) *(.eh_frame*) *(.ARM*) *(.gnu*) *(.PPC.EMB*) } }
