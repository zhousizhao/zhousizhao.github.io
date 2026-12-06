---
name: STM32 USB Mini Keyboard
title: STM32 USB Mini Keyboard
stack: STM32F103C8T6 / USB / OLED
icon: cpu
image: /assets/images/project/stm32-usb-keyboard/stm32-usb-keyboard.webp
link: https://oshwhub.com/article/laboratory-stm32usb-keypad-hubei-university-of-arts-and-science-institute-of-technology
alt_url: /projects/stm32-usb-keyboard/
source_hash: bd371a43548cc18a
---
A custom USB macro keypad built around the **STM32F103C8T6**, featuring 7 mechanical keys, 1 rotary encoder, a 1.3-inch (or 0.96-inch) OLED display, and per-key RGB underglow.

## Key Circuits

### Rotary Encoder Circuit

A straightforward debounce and pull-up circuit for the rotary encoder—checking the datasheet carefully makes schematic capture easy.
![Rotary Encoder Circuit](/assets/images/project/stm32-usb-keyboard/encoder_connect.webp)

### MCU Decoupling & Filtering

Proper power-rail decoupling is essential for stable MCU and USB operation.
![MCU Filter Circuit](/assets/images/project/stm32-usb-keyboard/filter_connect.webp)

## PCB Layout
![PCB Top](/assets/images/project/stm32-usb-keyboard/pcb_top.webp)
![PCB Bottom](/assets/images/project/stm32-usb-keyboard/pcb_bottom.webp)

## Schematic
![Schematic](/assets/images/project/stm32-usb-keyboard/schematic_diagram.webp)

## Hardware Photos
![Hardware Photo 1](/assets/images/project/stm32-usb-keyboard/entity1.webp)
![Hardware Photo 2](/assets/images/project/stm32-usb-keyboard/entity2.webp)
![Hardware Photo 3](/assets/images/project/stm32-usb-keyboard/entity3.webp)

## Retrospective

**Hardware:** In rev1, I focused on package size when picking the RGB LED footprint and missed a pinout mismatch against the parts I had on hand. The LEDs refused to light up, and I wasted hours debugging firmware before realizing it was a footprint issue. Double-checking pinouts and BOM parts before ordering PCBs is a habit worth keeping.

**Firmware:** Addressable RGB LEDs require microsecond-level timing, so my initial idea of driving them over I2C wasn't feasible; I switched to **SPI** instead. For USB HID, I started with STM32CubeMX's built-in USB HID library, then customized the HID report descriptor to support media keys like volume up/down. Hands-on debugging beats reading specs on paper every time.
