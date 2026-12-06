	.file	"crt0.S"
	.gas
	.assume	adl=1

	.section .text.startup,"ax",@progbits
	.globl	_start
	.type	_start, @function
_start:
	ld	sp, __stack_top

	; Zero-initialize .bss (__bss_start .. __bss_end)
	ld	hl, __bss_start
	ld	de, __bss_end
.Lbss_loop:
	or	a, a
	sbc	hl, de
	jr	nc, .Lbss_done
	add	hl, de
	ld	(hl), 0
	inc	hl
	jr	.Lbss_loop
.Lbss_done:
	call	_main
.Lhalt:
	halt
	jr	.Lhalt
	.size	_start, .-_start
