# Prototype-to-Production Checklist

> Reference for Module 5. Check these items when moving from breadboard to production.

## Code Quality
- [ ] All magic numbers extracted to named constants (`#define` or `const`)
- [ ] No blocking `delay()` calls — replaced with millis-based state machines
- [ ] All `Serial.print()` strings use `F()` macro (AVR boards)
- [ ] String class replaced with `char[]` buffers (AVR boards)
- [ ] Lookup tables stored in `PROGMEM` (AVR boards)
- [ ] `setup()` and `loop()` are clean entry points; logic in named functions
- [ ] Configuration separated (config.h or constants header)

## Reliability
- [ ] Watchdog timer enabled and configured
- [ ] Brownout detection (BOD) configured for expected voltage
- [ ] Sensor initialization has timeout (not infinite while loop)
- [ ] WiFi connection has timeout with retry backoff
- [ ] MQTT/Socket reconnection with exponential backoff
- [ ] Error recovery for all external peripherals
- [ ] `millis()` rollover-safe time comparisons
- [ ] File operations have `close()` in all code paths
- [ ] EEPROM/Flash writes are rate-limited (wear leveling)
- [ ] No infinite loops without yield() or watchdog reset

## Power
- [ ] Sleep mode implemented for battery-powered devices
- [ ] WiFi/BT modem powered down during sleep
- [ ] Sensors powered off during sleep (GPIO-controlled VCC or enable pin)
- [ ] Unused peripherals disabled (ADC, WiFi, BLE when not needed)
- [ ] Power budget calculated: peak draw < PSU rating
- [ ] Servos/motors on separate power supply from logic
- [ ] Decoupling capacitors on all sensor VCC pins (100nF)
- [ ] Bulk capacitor on power rails (100-470μF electrolytic)

## Memory Budget (esp. AVR)
- [ ] Flash usage <80% of capacity
- [ ] RAM usage <70% of capacity (leave room for stack)
- [ ] No dynamic allocation in loop() (malloc/new at runtime = fragmentation)
- [ ] Library buffer sizes reviewed and reduced where safe

## Hardware
- [ ] All 5V sensors level-shifted for 3.3V boards
- [ ] Pull-up resistors on I2C bus (4.7kΩ typical)
- [ ] Pull-up/pull-down on all button/switch inputs
- [ ] Current-limiting resistors on all LEDs
- [ ] ESD protection on externally connected pins
- [ ] Reverse polarity protection on power input
- [ ] Fuse on main power input
- [ ] Boot pin strapping respected (ESP32/ESP8266)

## PCB Layout
- [ ] Decoupling capacitors placed close to MCU VCC pins
- [ ] Antenna area clear of copper (ESP32/Pico W)
- [ ] Crystal/oscillator traces short and symmetric
- [ ] Analog section separated from digital/noisy section
- [ ] Thermal relief on pads connected to ground planes
- [ ] Test points for critical signals (I2C, UART)

## Documentation
- [ ] Pin mapping table complete
- [ ] Power requirements documented
- [ ] Dependencies listed (libraries + versions)
- [ ] Wiring diagram or schematic reference
- [ ] Known limitations documented
- [ ] Firmware update procedure documented
