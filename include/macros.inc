@ Common assembler macros for the Itadaki Street DS disassembly
	.syntax unified

	.macro arm_func_start name
	.global \name
	.arm
	.type \name, %function
	.endm

	.macro thumb_func_start name
	.global \name
	.thumb
	.thumb_func
	.type \name, %function
	.endm
