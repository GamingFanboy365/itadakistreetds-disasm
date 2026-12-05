SECTIONS
{
	.main 0x02380000 : AT(0x02380000) { *(.main) }
	.wram 0x037F8000 : AT(0x023801B0) { *(.wram) }
	.mainram 0x027E0000 : AT(0x02390554) { *(.mainram) }
	.autoload_list 0x023A89A8 : AT(0x023A89A8) { *(.autoload_list) }
}
