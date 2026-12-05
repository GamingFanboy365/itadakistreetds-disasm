# Itadaki Street DS (AEEJ) disassembly
#   make            build itadaki.nds from asm/ and check it matches baserom.nds
#   make extract    split baserom.nds into build/extract (needed once)
#   make disasm     regenerate asm/ from the ROM (overwrites asm/)

BASEROM := baserom.nds
BUILD   := build
EXTRACT := $(BUILD)/extract
TARGET  := $(BUILD)/itadaki.nds
PYTHON  ?= python3

ASM_FILES := $(shell find asm -name '*.s' -o -name '*.inc' -o -name '*.ld' -o -name files.txt 2>/dev/null)

.PHONY: all extract disasm compare clean progress
all: compare

$(EXTRACT)/layout.json: $(BASEROM)
	$(PYTHON) tools/ndsextract.py $< $(EXTRACT)

extract: $(EXTRACT)/layout.json

$(TARGET): $(EXTRACT)/layout.json $(ASM_FILES) include/macros.inc
	$(PYTHON) tools/build.py $(EXTRACT) asm $(BUILD)/obj $@

compare: $(TARGET)
	sha1sum -c itadaki.sha1

disasm: $(EXTRACT)/layout.json
	$(PYTHON) tools/disasm.py $(EXTRACT) asm --report $(BUILD)/disasm_report.json

progress: $(EXTRACT)/layout.json
	$(PYTHON) tools/progress.py $(EXTRACT) asm --readme README.md

clean:
	rm -rf $(BUILD)/obj $(TARGET)
