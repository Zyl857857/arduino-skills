# Arduino Board Database — Top 30 Most Used Boards

> **Purpose**: Hardware selection knowledge base for Module 1 (Intent→Prototype) & Module 4 (Knowledge Graph).
> **Format**: Each entry covers MCU, memory, pins, voltage, features, and best-use scenarios.

---

## AVR-Based Boards (8-bit)

### Arduino Uno R3
```yaml
fqbn: arduino:avr:uno
mcu: ATmega328P
flash: 32 KB (0.5 KB bootloader)
sram: 2 KB
eeprom: 1 KB
speed: 16 MHz
voltage: 5V logic / 7-12V input
digital_pins: 14 (6 PWM: 3,5,6,9,10,11)
analog_pins: 6 (A0-A5, 10-bit ADC)
interfaces: UART×1, I2C×1, SPI×1
usb: USB-B (ATmega16U2)
builtin_led: 13
cost: ~$25
best_for: Education, prototyping, simple sensor projects
limits: No WiFi/BT, limited memory, no hardware debugger, no DAC
notes: Most widely supported board. All libraries work. DIP package socketed for MCU replacement.
```

### Arduino Uno R4 WiFi
```yaml
fqbn: arduino:renesas_uno:unor4wifi
mcu: Renesas RA4M1 (ARM Cortex-M4 @ 48 MHz)
flash: 256 KB
sram: 32 KB
eeprom: 8 KB (DataFlash)
speed: 48 MHz
voltage: 5V logic / 6-24V input
digital_pins: 14 (6 PWM)
analog_pins: 6 (14-bit ADC)
dac: 1 (12-bit)
interfaces: UART×1, I2C×1, SPI×1, CAN×1
wireless: ESP32-S3 co-processor (WiFi 802.11 b/g/n + BLE 5.0)
usb: USB-C (native)
builtin_led: 13 + LED matrix (12×8)
cost: ~$30
best_for: IoT projects, LED matrix projects, upgrade from Uno R3
limits: ESP32-S3 runs AT firmware (not direct Arduino), CAN bus shared pin
notes: 2024 release. ESP32-S3 is a co-processor, NOT directly programmable via Arduino IDE.
```

### Arduino Nano
```yaml
fqbn: arduino:avr:nano
mcu: ATmega328P (old bootloader: ATmega328P)
flash: 32 KB (2 KB bootloader)
sram: 2 KB
eeprom: 1 KB
speed: 16 MHz
voltage: 5V logic / 7-12V input
digital_pins: 14 (6 PWM: 3,5,6,9,10,11)
analog_pins: 8 (A0-A7, 10-bit ADC)
interfaces: UART×1, I2C×1, SPI×1
usb: Mini-B (FTDI CH340G on clones)
builtin_led: 13
cost: ~$5-25 (clone ~$2)
best_for: Breadboard prototyping, space-constrained projects
limits: Same memory limits as Uno. Clones often use old bootloader.
notes: Most cloned board. Use fqbn `arduino:avr:nano:cpu=atmega328old` for clones.
```

### Arduino Mega 2560
```yaml
fqbn: arduino:avr:mega
mcu: ATmega2560
flash: 256 KB (8 KB bootloader)
sram: 8 KB
eeprom: 4 KB
speed: 16 MHz
voltage: 5V logic / 7-12V input
digital_pins: 54 (15 PWM: 2-13, 44-46)
analog_pins: 16 (10-bit ADC)
interfaces: UART×4, I2C×1, SPI×1
usb: USB-B (ATmega16U2)
cost: ~$45
best_for: Pin-hungry projects, 3D printer controllers, multiple sensor arrays
limits: Large form factor. No WiFi/BT onboard.
notes: 4 hardware serials make it great for multi-serial-device projects.
```

### Arduino Leonardo
```yaml
fqbn: arduino:avr:leonardo
mcu: ATmega32U4
flash: 32 KB (4 KB bootloader)
sram: 2.5 KB
eeprom: 1 KB
speed: 16 MHz
voltage: 5V logic / 7-12V input
digital_pins: 20 (7 PWM)
analog_pins: 12 (10-bit ADC)
interfaces: UART×1, I2C×1, SPI×1
usb: Micro-B (native USB — MCU itself)
cost: ~$22
best_for: USB HID projects (keyboard/mouse/gamepad emulation)
limits: No built-in WiFi/BT. Limited flash.
notes: Native USB means it can act as keyboard, mouse, MIDI device without extra hardware.
```

### Arduino Micro
```yaml
fqbn: arduino:avr:micro
mcu: ATmega32U4
flash: 32 KB (4 KB bootloader)
sram: 2.5 KB
speed: 16 MHz
voltage: 5V logic / 7-12V input
digital_pins: 20 (7 PWM)
analog_pins: 12 (10-bit ADC)
interfaces: UART×1, I2C×1, SPI×1
usb: Micro-B (native USB)
cost: ~$22
best_for: Compact HID projects, wearables
notes: Same as Leonardo in smaller form factor.
```

### Arduino Nano Every
```yaml
fqbn: arduino:megaavr:nanoevery
mcu: ATmega4809
flash: 48 KB
sram: 6 KB
eeprom: 256 bytes
speed: 20 MHz
voltage: 5V logic / 7-18V input
digital_pins: 14 (5 PWM)
analog_pins: 8 (10-bit ADC)
interfaces: UART×1, I2C×1, SPI×1
usb: Micro-B (ATSAMD11D14A)
cost: ~$13
best_for: Budget Nano upgrade, more SRAM needed
limits: No WiFi. ATmega4809 peripherals differ from ATmega328P.
notes: Cheaper than original Nano, more memory, faster CPU.
```

---

## ARM-Based Boards (32-bit)

### Arduino MKR WiFi 1010
```yaml
fqbn: arduino:samd:mkrwifi1010
mcu: SAMD21 Cortex-M0+ @ 48 MHz
flash: 256 KB
sram: 32 KB
speed: 48 MHz
voltage: 3.3V logic / 5V USB input
digital_pins: 8 (all PWM-capable)
analog_pins: 7 (12-bit ADC)
dac: 1 (10-bit)
interfaces: UART×1, I2C×1, SPI×1
wireless: WiFiNINA (u-blox NINA-W102, 802.11 b/g/n + BLE 4.2)
usb: Micro-B (native)
builtin_led: 6
cost: ~$35
best_for: Battery-powered IoT, MKR shield ecosystem
limits: 3.3V only — 5V sensors need level shifting. 8 digital pins.
notes: Built-in LiPo charger. MKR form factor (compact). Excellent for low-power IoT.
```

### Arduino MKR Zero
```yaml
fqbn: arduino:samd:mkrzero
mcu: SAMD21 Cortex-M0+ @ 48 MHz
flash: 256 KB
sram: 32 KB
speed: 48 MHz
voltage: 3.3V logic
digital_pins: 8 (12-bit ADC on some)
analog_pins: 7 (12-bit ADC)
dac: 1 (10-bit)
interfaces: UART×1, I2C×1, SPI×1
special: Built-in microSD slot (SPI mode)
usb: Micro-B (native)
cost: ~$25
best_for: Data logging projects, audio projects (I2S)
limits: No wireless connectivity
notes: Built-in SD slot is the key differentiator — perfect for data loggers.
```

### Arduino Nano 33 IoT
```yaml
fqbn: arduino:samd:nano_33_iot
mcu: SAMD21 Cortex-M0+ @ 48 MHz
flash: 256 KB
sram: 32 KB
speed: 48 MHz
voltage: 3.3V logic
digital_pins: 14
analog_pins: 8 (12-bit ADC)
dac: 1 (10-bit)
interfaces: UART×1, I2C×1, SPI×1
wireless: WiFiNINA (802.11 b/g/n + BLE 4.2)
sensors: IMU (LSM6DS3 accelerometer + gyroscope)
usb: Micro-B (native)
cost: ~$22
best_for: Compact IoT with motion sensing
limits: 3.3V logic
notes: Built-in 6-axis IMU. Same Nano form factor. Use NINA-pin headers for WiFi firmware updates.
```

### Arduino Nano 33 BLE / BLE Sense
```yaml
fqbn: arduino:mbed_nano:nano33ble
mcu: nRF52840 Cortex-M4F @ 64 MHz
flash: 1 MB
sram: 256 KB
speed: 64 MHz
voltage: 3.3V logic
digital_pins: 14
analog_pins: 8 (12-bit ADC)
interfaces: UART×1, I2C×1, SPI×1, QSPI
wireless: BLE 5.2 + NFC-A (native nRF52840)
sensors (Sense only): APDS9960 (gesture/color/proximity), LPS22HB (barometer), HTS221 (temp/humidity), MP34DT05 (microphone)
usb: Micro-B (native)
cost: ~$28 (BLE) / ~$40 (BLE Sense)
best_for: BLE peripherals, edge AI (TinyML on Sense), wearable sensors
limits: No WiFi. nRF52840 flash is external — programming is slower.
notes: BLE Sense version is one of the most sensor-dense Arduino boards. Good for TinyML.
```

### Arduino Portenta H7
```yaml
fqbn: arduino:mbed_portenta:portenta_h7_m7  # M7 core
mcu: STM32H747XI (dual-core: Cortex-M7 @ 480 MHz + Cortex-M4 @ 240 MHz)
flash: 2 MB (internal) + 16 MB (external QSPI)
sram: 1 MB (shared)
speed: 480 MHz (M7) / 240 MHz (M4)
voltage: 3.3V logic
digital_pins: 22 (10 PWM)
analog_pins: 8 (16-bit ADC)
dac: 2 (12-bit)
interfaces: UART×4, I2C×3, SPI×2, CAN×1, Ethernet, USB OTG, MIPI DSI, SDMMC, SAI
wireless: WiFi 802.11 b/g/n + BLE 5.1 (Murata 1DX)
special: GPU (Chrom-ART), JPEG codec, crypto engine
usb: USB-C (native + display out via DisplayPort Alt Mode)
cost: ~$100
best_for: Industrial IoT, edge AI/ML, computer vision, real-time control
limits: Expensive. Complex — dual-core programming is advanced.
notes: Arduino's flagship industrial board. Supports MicroPython, TensorFlow Lite, and Vision Shield.
```

### Arduino GIGA R1 WiFi
```yaml
fqbn: arduino:mbed_giga:giga
mcu: STM32H747XI (dual-core: Cortex-M7 @ 480 MHz + Cortex-M4 @ 240 MHz)
flash: 2 MB + 16 MB QSPI
sram: 1 MB
speed: 480 MHz / 240 MHz
voltage: 3.3V / 5V tolerant I/O
digital_pins: 54
analog_pins: 12 (12-bit ADC)
dac: 2 (12-bit)
interfaces: UART×4, I2C×3, SPI×2, CAN×1, USB Host+OTG
wireless: WiFi + BLE (Murata 1DX)
special: 20× pin headers vs Mega, camera & display connectors, 3.5mm audio jack (DAC)
usb: USB-C
cost: ~$70
best_for: Display/camera projects, audio output, Mega-replacement with wireless
limits: Not all Mega shields are 3.3V compatible
notes: Same MCU as Portenta H7 but in Mega-compatible form factor. Built-in DAC & audio jack.
```

---

## ESP32 Family (Xtensa LX6 / RISC-V)

### ESP32 DevKitC (ESP32-WROOM-32E)
```yaml
fqbn: esp32:esp32:esp32
mcu: ESP32-D0WDQ6 (Xtensa LX6 dual-core @ 240 MHz)
flash: 4-16 MB (external)
sram: 520 KB SRAM + 4 MB PSRAM (option)
speed: 240 MHz
voltage: 3.3V logic / 5V USB input
digital_pins: 34 (16 PWM, all can be remapped)
analog_pins: 18 (12-bit ADC, ADC2 unusable when WiFi active)
dac: 2 (8-bit)
interfaces: UART×3, I2C×2, SPI×3, I2S×2, CAN, Ethernet MAC
wireless: WiFi 802.11 b/g/n (STA+AP simultaneous) + BLE 4.2 + BT Classic
special: Hall sensor, capacitive touch×10, RTC
usb: Micro-B (CP2102/CH9102 UART bridge)
cost: ~$5-10
best_for: WiFi IoT, BLE peripherals, cost-sensitive wireless projects
limits: ADC is noisy (non-linear), ADC2 conflicts with WiFi. 3.3V only. Breadboard-unfriendly (wide).
notes: Most popular non-Arduino board. Huge community. Install via Board Manager URL.
```

### ESP32-S3-DevKitC
```yaml
fqbn: esp32:esp32:esp32s3
mcu: ESP32-S3 (Xtensa LX7 dual-core @ 240 MHz)
flash: 8-16 MB (external)
sram: 512 KB SRAM + 2-8 MB PSRAM (Octal SPI)
speed: 240 MHz
voltage: 3.3V logic
digital_pins: 45 (all remappable)
analog_pins: 20 (12-bit ADC)
interfaces: UART×3, I2C×2, SPI×4, I2S×2, USB OTG, LCD, Camera
wireless: WiFi 802.11 b/g/n + BLE 5.0 (no BT Classic)
special: Vector instructions (AI acceleration), native USB Serial/JTAG
usb: USB-C (native USB + UART bridge)
cost: ~$8-15
best_for: AIoT projects, display+camera, USB device projects
limits: No BT Classic (unlike ESP32). ADC still has linearity issues.
notes: Newer generation. Native USB means no CP210x needed. Better AI performance.
```

### ESP32-C3-DevKitM-1
```yaml
fqbn: esp32:esp32:esp32c3
mcu: ESP32-C3 (RISC-V single-core @ 160 MHz)
flash: 4 MB
sram: 400 KB
speed: 160 MHz
voltage: 3.3V logic
digital_pins: 22
analog_pins: 6 (12-bit ADC)
interfaces: UART×2, I2C×1, SPI×1, I2S×1, USB Serial/JTAG
wireless: WiFi 802.11 b/g/n + BLE 5.0
usb: USB-C (native USB)
cost: ~$4-6
best_for: Low-cost WiFi IoT, USB gadgets, RISC-V exploration
limits: Single-core, less GPIO, limited PSRAM support
notes: RISC-V architecture. Very low cost. Good for simple WiFi sensors.
```

### ESP8266 (NodeMCU v3 / Wemos D1 Mini)
```yaml
fqbn: esp8266:esp8266:nodemcuv2  (or d1_mini)
mcu: ESP8266 (Tensilica L106 single-core @ 80/160 MHz)
flash: 4 MB
sram: 80 KB (user ~50 KB)
speed: 80 MHz (default) / 160 MHz
voltage: 3.3V logic / 5V USB input
digital_pins: 11 (all PWM-capable)
analog_pins: 1 (10-bit ADC, 0-1V only)
interfaces: UART×2 (1.5 usable), I2C×1 (SW), SPI×1
wireless: WiFi 802.11 b/g/n (STA+AP)
usb: Micro-B (CH340G / CP2102)
cost: ~$3-5
best_for: Ultra-low-cost WiFi sensors, simple IoT
limits: Only 1 ADC. Limited GPIO. SRAM tight. 3.3V only. No BLE.
notes: Legacy but still widely used. Wemos D1 Mini is the most breadboard-friendly ESP8266 board.
```

---

## Raspberry Pi Pico Family (RP2040 / RP2350)

### Raspberry Pi Pico
```yaml
fqbn: rp2040:rp2040:rpipico
mcu: RP2040 (dual-core Cortex-M0+ @ 133 MHz)
flash: 2 MB (external QSPI)
sram: 264 KB
speed: 133 MHz (default) / 270 MHz (overclock)
voltage: 3.3V logic / 5V USB input
digital_pins: 26 (16 PWM)
analog_pins: 3 (12-bit ADC, 4 channels via mux)
interfaces: UART×2, I2C×2, SPI×2
special: PIO (programmable I/O) × 8 state machines
usb: Micro-B (native USB 1.1)
cost: ~$4
best_for: PIO-based custom protocols, dual-core projects, low-cost
limits: No WiFi/BT. No EEPROM. No DAC. ADC lacks internal reference.
notes: PIO is the killer feature — bit-bang any protocol. Strong community. C/C++ SDK + MicroPython.
```

### Raspberry Pi Pico W
```yaml
fqbn: rp2040:rp2040:rpipicow
mcu: RP2040 + CYW43439 (WiFi/BLE co-processor)
flash: 2 MB
sram: 264 KB
speed: 133 MHz
wireless: WiFi 802.11 b/g/n + BLE 5.2 (via Infineon CYW43439)
# Other specs same as Pico
cost: ~$6
best_for: WiFi IoT, BLE peripherals with PIO capability
limits: WiFi/Bluetooth share the SPI bus with GPIO pins. No BT Classic.
notes: Killer combo of PIO + WiFi at ultra-low cost. The current best value IoT board.
```

### Raspberry Pi Pico 2
```yaml
fqbn: rp2040:rp2040:rpipico2
mcu: RP2350 (dual-core: Cortex-M33 @ 150 MHz + RISC-V Hazard3 @ 150 MHz)
flash: 4 MB (QSPI)
sram: 520 KB
speed: 150 MHz
voltage: 3.3V logic
digital_pins: 26 (24 PWM)
analog_pins: 4 (12-bit ADC)
interfaces: UART×2, I2C×2, SPI×2, PIO×12 state machines
special: Hardware floating point (single-precision), OTP for secure boot, RISC-V + ARM on same die
usb: Micro-B (native USB)
cost: ~$5
best_for: Secure IoT, FP-heavy DSP, dual-architecture projects
limits: No wireless. New ecosystem.
notes: 2024 release. Can switch between ARM and RISC-V cores at boot. OTP for key storage.
```

---

## Adafruit Speciality Boards

### Adafruit Feather M4 Express
```yaml
fqbn: adafruit:samd:adafruit_feather_m4
mcu: SAMD51 Cortex-M4F @ 120 MHz
flash: 512 KB + 2 MB external QSPI
sram: 192 KB
speed: 120 MHz
voltage: 3.3V logic / LiPo battery
digital_pins: 21 (all PWM via TCC)
analog_pins: 6 (12-bit ADC)
dac: 2 (12-bit)
interfaces: UART×2, I2C×2, SPI×2, I2S
special: Hardware FPU, built-in LiPo charger
usb: Micro-B (native)
cost: ~$23
best_for: DSP projects, floating-point heavy apps
limits: No wireless. Feather form factor needs FeatherWing accessories.
notes: One of the fastest M4 boards for DSP with hardware float.
```

### Adafruit Feather nRF52840 Express
```yaml
fqbn: adafruit:nrf52:feather52840
mcu: nRF52840 Cortex-M4F @ 64 MHz
flash: 1 MB + 2 MB QSPI
sram: 256 KB
speed: 64 MHz
voltage: 3.3V logic / LiPo battery
digital_pins: 21
analog_pins: 6 (12-bit ADC)
wireless: BLE 5.0 + BT5 + Thread/Zigbee + NFC-A
usb: Micro-B (native, also acts as BLE dongle)
cost: ~$25
best_for: BLE peripherals, Thread/Zigbee mesh, USB-BLE bridge
limits: No WiFi. nRF52840 SDK complexity.
notes: The most versatile BLE board. Can be a BLE sniffer with Wireshark.
```

---

## Teensy Family

### Teensy 4.0
```yaml
fqbn: teensy:avr:teensy40
mcu: NXP i.MX RT1062 (Cortex-M7 @ 600 MHz)
flash: 1.98 MB (via Teensy Loader)
sram: 1 MB (512 KB tightly coupled)
speed: 600 MHz (overclock to 1 GHz)
voltage: 3.3V logic
digital_pins: 24 (all PWM)
analog_pins: 14 (10-bit ADC on chip, 2× 12-bit via ADC chip)
interfaces: UART×7, I2C×3, SPI×3, CAN×3, I2S×2, USB Host+Device
special: Hardware FP (double precision), DSP instructions, FlexIO, Ethernet 10/100
usb: Micro-B (native, 480 Mbps)
cost: ~$25
best_for: Audio DSP, real-time control, high-speed data acquisition
limits: No wireless. Requires Teensyduino add-on. 3.3V only. Small form factor (no built-in pins).
notes: By far the fastest MCU board here. PJRC's audio library is excellent. USB audio/MIDI class.
```

### Teensy 4.1
```yaml
fqbn: teensy:avr:teensy41
# Same MCU as Teensy 4.0 but:
flash: 1.98 MB + microSD + optional 8 MB PSRAM/16 MB Flash add-on
digital_pins: 42 (all PWM)
ethernet: 10/100 Ethernet (onboard PHY, needs magjack)
# Other specs same as 4.0
cost: ~$32
best_for: Ethernet projects, data logging, RAM-hungry apps
limits: Same as 4.0 + larger form factor
notes: Ethernet + SD + optional PSRAM makes it a powerful networked logger.
```

---

## Selection Decision Tree

```
START: What do you need?
├── WiFi?
│   ├── Yes + Low cost → ESP32 / ESP32-S3 / ESP32-C3
│   ├── Yes + BLE + Low cost → ESP32 / Pico W
│   ├── Yes + Arduino ecosystem → MKR WiFi 1010 / Uno R4 WiFi / Nano 33 IoT
│   └── Yes + Industrial → Portenta H7
├── BLE only?
│   ├── Yes + TinyML / sensors → Nano 33 BLE Sense
│   ├── Yes + Mesh (Thread/Zigbee) → nRF52840 Feather
│   └── Yes + Low cost → ESP32 / Pico W
├── Small + breadboard-friendly?
│   ├── 5V → Nano / Nano Every
│   ├── 3.3V + WiFi/BLE → Nano 33 IoT / Pico W
│   ├── 3.3V + BLE + sensors → Nano 33 BLE Sense
│   └── Lowest cost → Pico / ESP32-C3 DevKit
├── Many pins needed?
│   ├── 5V → Mega 2560
│   ├── 3.3V + WiFi + Mega form factor → GIGA R1 WiFi
│   └── Fast + many pins → Teensy 4.1
├── High performance?
│   ├── Need WiFi → ESP32-S3
│   ├── No WiFi + extreme speed → Teensy 4.0/4.1
│   ├── No WiFi + DSP → Feather M4 Express
│   └── No WiFi + dual-core → Pico/Pico 2
├── USB HID (keyboard/mouse/MIDI)?
│   ├── Simple HID → Leonardo / Micro (ATmega32U4)
│   ├── USB MIDI → Teensy 4.0 (best audio library)
│   └── USB gadget + WiFi → ESP32-S3
├── Audio processing?
│   ├── Professional DSP → Teensy 4.0 (PJRC audio library)
│   └── Simple audio → MKR Zero (I2S + SD)
└── Education / beginner?
    ├── Classic → Uno R3
    ├── IoT learning → Uno R4 WiFi
    └── Budget → Pico / ESP32
```

---

## Common Add-on Board Manager URLs

```
ESP32 (official):
  https://espressif.github.io/arduino-esp32/package_esp32_index.json

ESP8266:
  https://arduino.esp8266.com/stable/package_esp8266com_index.json

Raspberry Pi Pico (Earle Philhower):
  https://github.com/earlephilhower/arduino-pico/releases/download/global/package_rp2040_index.json

Teensy (Teensyduino):
  https://www.pjrc.com/teensy/package_teensy_index.json

Adafruit:
  https://adafruit.github.io/arduino-board-index/package_adafruit_index.json

Seeed Studio:
  https://files.seeedstudio.com/arduino/package_seeeduino_boards_index.json
```
