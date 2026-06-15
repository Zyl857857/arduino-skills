# Pin Conflict Matrix — Cross-Architecture Pin Usage Rules

> **Purpose**: Pin conflict detection engine for `scripts/pin_checker.py` — Module 1 & 2.
> **Format**: Architecture → Pin → Function conflicts.

---

## AVR (ATmega328P) — Arduino Uno / Nano

| Pin | Functions | Conflicts / Notes |
|-----|-----------|-------------------|
| 0 | RX (UART) | ⚠️ Used for USB-Serial. Free if not using Serial. |
| 1 | TX (UART) | ⚠️ Used for USB-Serial. Free if not using Serial. |
| 2 | GPIO, INT0 | ✅ Safe. External interrupt capable. |
| 3 | GPIO, INT1, PWM (Timer2) | ✅ Safe. PWM and interrupt. ⚠️ Servo library doesn't use this PWM. |
| 4 | GPIO | ✅ Safe |
| 5 | GPIO, PWM (Timer0) | ⚠️ Timer0 PWM. Safe but millis()/delay() also use Timer0. |
| 6 | GPIO, PWM (Timer0) | ⚠️ Timer0 PWM. Safe but millis()/delay() also use Timer0. |
| 7 | GPIO | ✅ Safe |
| 8 | GPIO | ✅ Safe |
| 9 | GPIO, PWM (Timer1) | ⚠️ PWM disabled when Servo library is used (Timer1 stolen by Servo) |
| 10 | GPIO, PWM (Timer1), SS (SPI) | ⚠️ Must be OUTPUT for SPI master. ⚠️ PWM disabled when Servo library is used. |
| 11 | GPIO, PWM (Timer2), MOSI (SPI) | ⚠️ Used by SPI. ⚠️ PWM OK if not using SPI. |
| 12 | GPIO, MISO (SPI) | ⚠️ Used by SPI. |
| 13 | GPIO, SCK (SPI), Built-in LED | ⚠️ Built-in LED has pullup resistor (~1k) — may cause issues with some sensors. |
| A0 | Analog in, GPIO (14) | ✅ Safe as digital or analog |
| A1 | Analog in, GPIO (15) | ✅ Safe |
| A2 | Analog in, GPIO (16) | ✅ Safe |
| A3 | Analog in, GPIO (17) | ✅ Safe |
| A4 | Analog in, SDA (I2C), GPIO (18) | ⚠️ Used by I2C when Wire.begin() called. Free otherwise. |
| A5 | Analog in, SCL (I2C), GPIO (19) | ⚠️ Used by I2C when Wire.begin() called. Free otherwise. |

**AVR Timer Conflicts:**
| Timer | Used By | Effect of Conflict |
|-------|---------|--------------------|
| Timer0 | millis(), delay(), PWM 5, 6 | Changing Timer0 prescaler breaks millis() timing |
| Timer1 | Servo.h, PWM 9, 10 | Servo.attach() disables PWM on pins 9 & 10 |
| Timer2 | Tone(), PWM 3, 11 | tone() steals Timer2; PWM on 3,11 may be affected |

---

## AVR (ATmega2560) — Arduino Mega

| Pin Block | Function | Conflicts / Notes |
|-----------|----------|-------------------|
| 0–1 | Serial0 (USB) | ⚠️ Connected to USB chip. Free if not using Serial. |
| 14–15 | Serial3 | ✅ Safe if not using Serial3 |
| 16–17 | Serial2 | ✅ Safe if not using Serial2 |
| 18–19 | Serial1, TX1/RX1 | ✅ Safe if not using Serial1 |
| 20–21 | SDA/SCL (I2C) | ⚠️ Used by Wire when active |
| 22–49 | GPIO | ✅ Mostly safe. Some have PWM. |
| 44–46 | PWM (Timer5) | ⚠️ Servo library impact — check specific timer |
| 50–53 | MISO/MOSI/SCK/SS (SPI) | ⚠️ Used by SPI. Pin 53 MUST be OUTPUT for SPI master. |
| A0–A15 | Analog in | ✅ Safe |

**Key advantage**: More hardware serials = no conflict with SoftwareSerial.

---

## SAMD21 — Arduino MKR Family / Nano 33 IoT / Zero

| Pin | Function | Conflicts / Notes |
|-----|----------|-------------------|
| 0 | RX (Serial1) | Default Serial |
| 1 | TX (Serial1) | Default Serial |
| 2–10 | GPIO, PWM | ✅ Most can PWM. Safe. |
| 11 | SDA (I2C) | ⚠️ Used by Wire. On MKR: shared with on-board peripherals. |
| 12 | SCL (I2C) | ⚠️ Used by Wire. |
| 13 | Built-in LED | ⚠️ Active LOW on some MKR boards. |
| A0–A6 | Analog in | ✅ 12-bit ADC. A0 = DAC output on some boards. |
| 5V pin | Power output | ⚠️ MKR runs at 3.3V — 5V pin only available when USB-powered |

**SAMD21 Special Notes:**
- 3.3V logic ONLY. 5V on any GPIO will damage the board.
- All digital pins are interrupt-capable.
- PWM: All digital pins support PWM (via TCC timers).
- No Servo.h timer conflict — uses TCC instead of 8-bit timers.

---

## nRF52840 — Nano 33 BLE / Adafruit Feather nRF52

| Constraint | Details |
|------------|---------|
| Voltage | 3.3V logic ONLY. Some pins are 5V tolerant (check datasheet). |
| GPIO Count | 21 GPIO available (Nano 33 BLE: fewer broken out) |
| Interrupts | All GPIO pins support interrupts |
| PWM | All GPIO pins support PWM |
| ADC | 8 channels, 12-bit (but only certain pins have ADC — check board pinout) |
| NFC | P0.09/P0.10 used by NFC antenna. Disabled by default. |
| Flash Memory | External QSPI flash (code runs from external flash via cache) |

**Nano 33 BLE Special Notes:**
- P0.13 = Built-in LED (active HIGH)
- P1.03 = Battery read enable
- Some pins reserved for on-board sensors (BLE Sense: IMU, mic, etc.)

---

## ESP32 (Standard) — DevKitC / NodeMCU-32S

| Pin | Function | Conflicts / Notes |
|-----|----------|-------------------|
| 0 | GPIO, Boot button | ⚠️ MUST be HIGH at boot (has pull-up). LOW = download mode. |
| 1 | TX0 (debug UART) | ⚠️ Used for USB-Serial output. Okay as GPIO after boot. |
| 2 | GPIO, On-board LED | ⚠️ MUST be floating or LOW at boot. Built-in LED on many boards. |
| 3 | RX0 (debug UART) | ⚠️ Used for USB-Serial input. Okay as GPIO after boot. |
| 4 | GPIO | ✅ Safe |
| 5 | GPIO | ⚠️ Must be HIGH at boot (flash voltage config). Safe with external pull-up. |
| 6–11 | Flash (SPI) | ❌ DO NOT USE. Connected to internal SPI flash. |
| 12 | GPIO | ⚠️ Boot fails if pulled HIGH (MTDI strapping). Must be LOW at boot. |
| 13 | GPIO, ADC2 | ⚠️ ADC2 not usable when WiFi active. |
| 14 | GPIO, ADC2 | ⚠️ ADC2 not usable when WiFi active. Also: outputs PWM at boot. |
| 15 | GPIO, ADC2 | ⚠️ Must be HIGH at boot (MTDO strapping). ADC2 not usable when WiFi active. |
| 16 | RX2 | ✅ Safe (or use as UART2 RX) |
| 17 | TX2 | ✅ Safe (or use as UART2 TX) |
| 18 | SCK (SPI) | ⚠️ Used by default SPI |
| 19 | MISO (SPI) | ⚠️ Used by default SPI |
| 21 | SDA (I2C) | ⚠️ Default I2C SDA |
| 22 | SCL (I2C) | ⚠️ Default I2C SCL |
| 23 | MOSI (SPI) | ⚠️ Used by default SPI |
| 25 | GPIO, DAC1 | ✅ Safe. 8-bit DAC available. |
| 26 | GPIO, DAC2 | ✅ Safe. 8-bit DAC available. |
| 27 | GPIO, ADC2 | ⚠️ ADC2 not usable when WiFi active. |
| 32 | GPIO, ADC1 | ✅ Safe. ADC1 works even when WiFi active. |
| 33 | GPIO, ADC1 | ✅ Safe. ADC1 works even when WiFi active. |
| 34 | GPIO, ADC1 | ⚠️ INPUT ONLY. No internal pull-up/pull-down. ADC1 OK. |
| 35 | GPIO, ADC1 | ⚠️ INPUT ONLY. No internal pull-up/pull-down. ADC1 OK. |
| 36 | GPIO, ADC1 | ⚠️ INPUT ONLY (ESP32 DevKit: internally connected). |
| 39 | GPIO, ADC1 | ⚠️ INPUT ONLY. |

**ESP32 Critical Rules:**
1. Pins 34, 35, 36, 39: **INPUT ONLY** — no digitalWrite, no internal pull-up/pull-down
2. Pins 6–11: **DO NOT USE** — connected to SPI flash
3. ADC2 (many pins): **UNAVAILABLE when WiFi is active**
4. Boot strapping pins (0, 2, 5, 12, 15): MUST be at correct level at power-up
5. 3.3V logic only. Some pins are 5V tolerant... but don't rely on it.

---

## ESP32-S3

| Difference from ESP32 | Details |
|---|---|
| Flash pins | GPIO 26-32 used for Octal PSRAM on some modules — check board |
| Native USB | GPIO 19 (USB D-), GPIO 20 (USB D+) — freed when using UART |
| ADC1 pins | GPIO 1-10 |
| ADC2 pins | GPIO 11-20 |
| Strapping pins | GPIO 0, 3, 45, 46 |
| Safe pins | GPIO 4-9, 15-18, 21, 33-44, 47, 48 |

---

## ESP8266 — NodeMCU / Wemos D1 Mini

| GPIO (NodeMCU D#) | Function | Notes |
|-------------------|----------|-------|
| D0 (GPIO16) | GPIO, WAKE (deep sleep) | ⚠️ No internal pull-up. Must connect to RST for deep sleep wake. |
| D1 (GPIO5) | GPIO, SCL (I2C) | Default SCL |
| D2 (GPIO4) | GPIO, SDA (I2C) | Default SDA |
| D3 (GPIO0) | GPIO, Flash button | ⚠️ LOW at boot = flash mode. Has external pull-up. |
| D4 (GPIO2) | GPIO, Built-in LED | ⚠️ Must be HIGH at boot. Built-in LED (active LOW on most boards). |
| D5 (GPIO14) | GPIO, SCK (SPI) | |
| D6 (GPIO12) | GPIO, MISO (SPI) | |
| D7 (GPIO13) | GPIO, MOSI (SPI) | |
| D8 (GPIO15) | GPIO, SS (SPI) | ⚠️ Must be LOW at boot (has pull-down). |
| RX (GPIO3) | RX | ⚠️ Used for USB-Serial. |
| TX (GPIO1) | TX | ⚠️ Used for USB-Serial. Debug output ONLY at boot. |
| A0 (ADC) | Analog input | ⚠️ 0–1V only! (voltage divider needed for 3.3V signals) |

**ESP8266 Critical Rules:**
1. ADC: 0–1V ONLY. Connect 3.3V signal through 3:1 voltage divider (e.g., 220k + 100k).
2. D8 (GPIO15) MUST be LOW at boot or board won't start.
3. D4 (GPIO2) MUST be HIGH (or floating, internal pull-up present) at boot.
4. D3 (GPIO0) LOW at boot = Flash mode. Has 10k pull-up.

---

## RP2040 — Raspberry Pi Pico / Pico W

| Pin | Function | Conflicts / Notes |
|-----|----------|-------------------|
| GP0–GP22 | GPIO | ✅ All safe, all PWM, all interrupt-capable. |
| GP23 | GPIO, SMPS | ⚠️ Controls SMPS mode (Pico: connected to onboard regulator). |
| GP24 | GPIO | ✅ Safe |
| GP25 | GPIO, Built-in LED | ⚠️ On-board LED (Pico). Safe to use. |
| GP26 | GPIO, ADC0 | ✅ |
| GP27 | GPIO, ADC1 | ✅ |
| GP28 | GPIO, ADC2 | ✅ |
| GP29 | GPIO, ADC3 (VSYS/3) | ⚠️ Reads VSYS/3 on Pico (measures input voltage). |

**RP2040 Special Notes:**
- All GPIO can be any function — no hard pin assignments for UART/I2C/SPI
- PIO can simulate any protocol on any pin
- ADC: only GP26–GP29 have ADC. No built-in reference (use external).
- 3.3V logic only. NOT 5V tolerant.
- No EEPROM. Store persistent data in flash (LittleFS, etc.).

---

## Pin Conflict Detection Rules (for pin_checker.py)

### Input: List of {pin, function, architecture}
### Output: List of warnings/errors

```
RULES:

# Physical damage rules (CRITICAL)
IF voltage == 3.3V AND any_pin_connected_to_5V_source THEN "CRITICAL: 3.3V board — 5V will cause permanent damage"
IF 5V_sensor_ECHO_on_3.3V_board THEN "CRITICAL: Use voltage divider (1k+2k) on ECHO pin"

# Unavailable pin rules (ERROR)
IF pin in [6,7,8,9,10,11] AND arch == "esp32" THEN "ERROR: Pin connected to internal SPI flash"
IF pin in [34,35,36,39] AND arch == "esp32" AND function == "digital_output" THEN "ERROR: Pin is INPUT ONLY"
IF pin in [34,35,36,39] AND arch == "esp32" AND function == "input_pullup" THEN "ERROR: Pin has no internal pull-up"

# ADC rules (WARNING)
IF function == "analog_input" AND pin_is_adc2 AND arch == "esp32" AND wifi_used THEN "WARNING: ADC2 unavailable when WiFi active"
IF function == "analog_input" AND arch == "esp8266" THEN "WARNING: ADC is 0-1V only — needs voltage divider"

# Shared resource rules (WARNING)
IF function == "servo_attach" AND arch == "avr" AND (pin == 9 OR pin == 10) THEN "INFO: Servo uses Timer1 — PWM on pins 9 & 10 disabled"
IF Wire.begin() AND (pin == "A4" OR pin == "A5") AND arch == "avr" THEN "WARNING: I2C is using these pins"
IF SPI.begin() AND pin in [11,12,13] AND arch == "avr" THEN "WARNING: SPI is using these pins"
IF pin == 13 AND arch == "avr" AND function == "digital_input" THEN "INFO: Pin 13 has built-in LED with 1k resistor — may affect sensor readings"

# Boot strapping rules (WARNING)
IF pin == 0 AND arch == "esp32" AND function in ["digital_output", "output_low_at_boot"] THEN "WARNING: GPIO0 LOW at boot enters download mode"
IF pin == 12 AND arch == "esp32" AND bootstrap_pull == "high" THEN "WARNING: GPIO12 HIGH at boot may prevent flash voltage config"
IF pin == 15 AND arch == "esp8266" AND function != "digital_output_low" THEN "WARNING: GPIO15 must be LOW at boot"
```
