# make test              runs every program against simulated hardware on this computer
# make chips            builds the three programs for the chips. Needs arm-none-eabi-gcc and the CMSIS headers: make headers
CMSIS ?= .cmsis
CC_ARM = arm-none-eabi-gcc
ARM = $(CC_ARM) -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard -Ofast -fno-finite-math-only -ffunction-sections -fdata-sections -Wl,--gc-sections -specs=nano.specs -specs=nosys.specs -nostartfiles -Wall -Wno-misleading-indentation -DSTM32G431xx -I$(CMSIS)/g4/Include -I$(CMSIS)/cmsis5/CMSIS/Core/Include
START = $(CMSIS)/g4/Source/Templates/gcc/startup_stm32g431xx.s
W = -O2 -Wall -Wno-misleading-indentation
test:
	@mkdir -p build
	$(CC) $(W) -o build/t1 joint_drive/test_drive.c joint_drive/drive.c -lm && build/t1
	$(CC) $(W) -o build/t2 joint_drive/test_node.c joint_drive/node.c joint_drive/drive.c -lm && build/t2
	$(CC) $(W) -o build/t3 power_box/test_watch.c power_box/watch.c power_box/battery.c -lm && build/t3
	$(CC) $(W) -o build/t4 hand/test_hand.c hand/hand.c -lm && build/t4
chips: build/joint_drive.bin build/power_box.bin build/hand.bin
build/joint_drive.elf: joint_drive/target/main.c joint_drive/node.c joint_drive/drive.c $(START)
	@mkdir -p build
	$(ARM) -T joint_drive/target/link.ld -o $@ $^ -lm
build/power_box.elf: power_box/target/main.c power_box/box.c power_box/watch.c power_box/battery.c $(START)
	@mkdir -p build
	$(ARM) -T common/link_cbu.ld -o $@ $^ -lm
build/hand.elf: hand/target/main.c hand/hand.c $(START)
	@mkdir -p build
	$(ARM) -T common/link_cbu.ld -o $@ $^ -lm
%.bin: %.elf
	arm-none-eabi-objcopy -O binary $< $@ && arm-none-eabi-size $<
headers:
	git clone --depth 1 https://github.com/STMicroelectronics/cmsis_device_g4 $(CMSIS)/g4 && git clone --depth 1 -b 5.9.0 https://github.com/ARM-software/CMSIS_5 $(CMSIS)/cmsis5
clean:
	rm -rf build
.PHONY: test chips headers clean
