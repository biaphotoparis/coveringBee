/* coveringBee: the variant's code, embedded as bytes and never read as source (build.sh copies the one file of the
   task to <output>/code.txt and assembles this file from <output>). cb_code to cb_code_end: those bytes, unchanged. */
    .section .rodata
    .globl cb_code
    .globl cb_code_end
    .balign 16
cb_code:
    .incbin "code.txt"
cb_code_end:
    .byte 0
    .section .note.GNU-stack,"",@progbits
