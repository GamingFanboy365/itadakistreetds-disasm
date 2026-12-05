SECTIONS
{
	.main 0x02000000 : AT(0x02000000) { *(.main) }
	.itcm 0x01FF8000 : AT(0x020CE3E0) { *(.itcm) }
	.dtcm 0x027E0000 : AT(0x020CEAA0) { *(.dtcm) }
	.autoload_list 0x020CEB00 : AT(0x020CEB00) { *(.autoload_list) }
}
