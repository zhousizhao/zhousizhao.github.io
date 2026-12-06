---
name: ESP32 Portable Multifunction Tool
title: ESP32 Portable Multifunction Tool
stack: ESP32-S3 / TP4056 / INA226 / MPU6050 / CH343P / ESP-NOW / TCP / PWM
icon: cpu
image: /assets/images/project/esp32-tool/esp32-tool.jpg
link: https://oshwhub.com/zhousizhao666/esp32-portable-multifunction-too
alt_url: /projects/esp32-tool/
source_hash: 667e94c941550dc2
---
This project uses an **ESP32-S3** as the main MCU paired with a compact 1.69-inch LCD display. Power management is handled by a **TP4056** charger, alongside an **INA226** for 0–36V voltage/current measurement and an **MPU6050** IMU (reserved for shake-to-switch-screen gestures).

Main features:

**1. Voltage & Current Measurement**: Reads external voltage (0–36V) and current via header pins using the INA226.

**2. Wireless Screen Mirroring**: Streams the PC screen over TCP to the ESP32 display using a desktop screen-casting tool.

**3. PWM Generator**: Outputs configurable PWM signals from 0 to 80 kHz with adjustable duty cycle.

**4. Wireless Remote (ESP-NOW)**: Pairs with an ESP-01S receiver via ESP-NOW for low-latency wireless control.

**5. Servo Tester**: Drives standard 5V hobby servos via the exposed 5V, GND, and signal header.

## Key Circuits

### USB-UART Download Circuit

Uses a **CH343P** USB-to-UART bridge for flashing and serial debugging with the ESP32-S3.
![USB-UART Download Circuit](/assets/images/project/esp32-tool/uart_download.webp)

### Battery Charging Circuit

Uses a **TP4056** linear Li-ion charger for external battery charging.
![Battery Charging Circuit](/assets/images/project/esp32-tool/battery_connect.webp)

### INA226 Power Monitor Circuit

Uses an **INA226** to turn the tool into a compact pocket voltmeter/ammeter.
![INA226 Circuit](/assets/images/project/esp32-tool/ina226_connect.webp)

These three blocks are the core of the hardware. The CH343P package was especially tricky to hand-solder and proved to be the most failure-prone part during bring-up.

### PCB Layout
![PCB Top](/assets/images/project/esp32-tool/pcb_design_top.webp)
![PCB Bottom](/assets/images/project/esp32-tool/pcb_design_bottom.webp)

### Schematic
![Schematic](/assets/images/project/esp32-tool/schematic_diagram.webp)

### Hardware Photos
![Hardware Photo 1](/assets/images/project/esp32-tool/entity1.webp)
![Hardware Photo 2](/assets/images/project/esp32-tool/entity2.webp)

### More Details

**Reference:** [ESP32 Portable Multifunction Tool on OSHWHub](https://oshwhub.com/zhousizhao666/esp32-portable-multifunction-too)

## Retrospective

This was a milestone project—the first time I designed everything from scratch (schematic, PCB, firmware, and enclosure). Along the way I hit plenty of bugs. On rev1, for example, I picked an undersized 3.3V LDO, causing the ESP32-S3 to brown-out and reboot continuously until I swapped in a higher-current LDO.

Building it intermittently took over three months, and both the firmware and PCB still have room for improvement. Designing a full project solo is the fastest way to discover how much more there is to learn.
