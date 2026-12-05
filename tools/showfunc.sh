#!/bin/sh
# usage: tools/showfunc.sh <module> <ADDR> [maxlines]   - print a function's asm
mod=$1; addr=$2; n=${3:-60}
f=$(grep -l "@ 0x$addr\$" asm/$mod/*.s | head -1)
awk -v a="@ 0x$addr" -v n="$n" 'index($0,a){p=1} p{print; c++} p&&c>1&&/_func_start/{exit} c>=n{exit}' "$f" | grep -v '_func_start' 
