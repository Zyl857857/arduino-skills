# Arduino Compile & Runtime Error Patterns Library

> **Purpose**: Error diagnosis knowledge for Module 4 (Knowledge Graph) — maps cryptic Arduino errors to human-readable explanations and fixes.

---

## Compilation Errors

### E1: Undefined Reference to `setup` / `loop`
```
Pattern: undefined reference to `setup` / `loop`
Error message: "undefined reference to `setup'" or "undefined reference to `loop'"
Cause: Sketch is missing setup() or loop() function
Fix:
  1. Ensure both void setup() and void loop() are defined (even if empty)
  2. Check for typos: "Setup" vs "setup", "Loop" vs "loop"
  3. In multi-file projects: the main .ino must contain setup() and loop()
  4. C++ files (.cpp): setup()/loop() must be in the .ino file, not in .cpp
```

### E2: `expected ';' before ...` / Missing Semicolon
```
Pattern: expected ';' / expected ',' / expected '}' before <token>
Cause: Missing semicolon, comma, or closing brace
Fix: Check the line before the reported line. The error is often on the previous line.
Common_culprits:
  - Forgot semicolon after class/struct definition
  - Forgot semicolon after function prototype in header
  - String not terminated with "
```

### E3: `'xyz' was not declared in this scope`
```
Pattern: 'XYZ' was not declared in this scope
Cause: Variable or function used before declaration
Checks:
  1. Typo in variable name
  2. Forgot to #include the library header
  3. Variable declared in setup() but used in loop() — move to global scope
  4. Library installed but header name wrong (case-sensitive on Linux/Mac)
  5. Function defined below usage — add forward declaration at top
  6. Using Arduino functions before Arduino.h is included (rare)
```

### E4: `No such file or directory` (Missing Library)
```
Pattern: fatal error: XYZ.h: No such file or directory
Cause: Library not installed or header not found
Fix:
  1. arduino-cli lib install "Library Name"
  2. Check library name in Library Manager ≠ include name
     Example: #include <DHT.h> but library is "DHT sensor library"
  3. Case sensitivity: #include <Adafruit_Sensor.h> vs <Adafruit_sensor.h>
  4. Library installed but in wrong location (sketchbook/libraries)
```

### E5: `multiple definition of` / Duplicate Symbol
```
Pattern: multiple definition of `xyz'
Cause: Same function/variable defined in multiple places
Common_scenarios:
  1. Function defined in .h file without `inline` keyword
  2. Two .ino files with same global variable name (Arduino concatenates .ino files)
  3. Library conflict: two libraries define the same symbol
Fix:
  1. Use `inline` or move definition to .cpp file
  2. Rename conflicting globals
  3. Only include one of the conflicting libraries
```

### E6: `error: 'class XYZ' has no member named 'ABC'`
```
Pattern: has no member named
Cause: Method/property doesn't exist on that object type
Checks:
  1. Wrong library version — method added/removed in newer version
  2. Wrong object type passed to function
  3. Typo in method name (case-sensitive)
  4. Using old API on new library (check library examples for correct API)
Example: sensor.getTemperature() vs sensor.readTemperature() (depends on library version)
```

### E7: `error: no matching function for call to`
```
Pattern: no matching function for call to
Cause: Wrong arguments to function
Checks:
  1. Wrong number of arguments
  2. Wrong argument types (passing int where String expected or vice versa)
  3. Constructor signature changed in library update
  4. Connecting with old pin arguments on newer library versions
Example: display.begin(SSD1306_SWITCHCAPVCC, 0x3C) — some library versions don't accept 2 args
```

### E8: `Low memory available, stability problems may occur`
```
Pattern: "Low memory available, stability problems may occur"
Cause: Sketch uses too much global RAM (>75% of SRAM)
Meaning:
  - Arduino Uno/Nano: SRAM = 2048 bytes. Warning at ~1536 bytes used.
  - Global variables, strings, and library buffers ALL count toward this
Fix:
  1. Move strings to PROGMEM: Serial.println(F("Use F() macro for string literals!"))
  2. Reduce library buffer sizes
  3. Move large arrays from global to local (stack) scope
  4. Use smaller data types: int→int8_t, long→int16_t where possible
```

### E9: `Sketch too big` / Flash Overflow
```
Pattern: "Sketch uses XXXX bytes (XXX%) of program storage space. Maximum is XXXXX bytes."
         or "text section exceeds available space"
Cause: Compiled binary exceeds MCU flash size
Common_on: Uno (32KB), Nano (32KB), ATtiny85 (8KB)
Fix:
  1. Remove unused libraries (#include but not used → still compiled in!)
  2. Disable debug Serial prints (Serial.print adds ~1-2KB)
  3. Remove unused functions (linker might not strip them)
  4. Select a board with more flash (Mega 256K, ESP32 4MB)
```

### E10: `BODS` / `BOD` / Fuse Error (ESP8266/ESP32)
```
Pattern: "Brownout detector was triggered" or reset at WiFi.begin()
Cause: Power supply can't deliver enough current during WiFi TX burst
ESP32_wifi_current: ~300-500mA peak during TX
ESP8266_wifi_current: ~300mA peak during TX
Fix:
  1. Use a better USB cable (thin cables have voltage drop)
  2. Use a power supply rated at 1A+
  3. Add a large capacitor (100-470μF) across VCC and GND
  4. On breadboard: power rails have high resistance — use external supply directly to ESP
```

---

## Upload Errors

### U1: `avrdude: stk500_getsync()`
```
Pattern: "avrdude: stk500_getsync(): not in sync"
Error: avrdude: stk500_getsync() attempt X of 10: not in sync: resp=0x00
Cause: Board not responding to programmer
Checks (in order):
  1. Wrong board selected (Tools → Board)
  2. Wrong COM port selected
  3. Board not in reset mode (press reset button just before upload)
  4. Something else using the COM port (Serial Monitor open!)
  5. ATMega328P with old bootloader — try "Arduino Uno" vs "Arduino Uno (Old Bootloader)"
  6. Clone Arduino with CH340G: need CH340 driver installed
  7. Board fried: check for shorts, visible damage
```

### U2: `avrdude: ser_open()` — Port Access Denied
```
Pattern: "avrdude: ser_open(): can't open device" / "Access is denied" (Windows)
Cause: Another program has the serial port open
Fix:
  1. Close Serial Monitor / Serial Plotter
  2. Close any other terminal program (PuTTY, screen, minicom, CuteCom)
  3. On Windows: check Device Manager for other processes using COM port
  4. Reboot if port is stuck (Windows sometimes holds ports after crash)
```

### U3: `avrdude: ser_open()` — Port Not Found
```
Pattern: "avrdude: ser_open(): can't open device" / "The system cannot find the file specified"
Cause: Wrong port or board not connected
Fix:
  1. Run `arduino-cli board list` to find correct port
  2. Check USB cable (some are power-only, no data lines!)
  3. Re-plug the board and check Device Manager (Windows) or `ls /dev/tty*` (Linux/Mac)
```

### U4: `avrdude: verification error`
```
Pattern: "avrdude: verification error, first mismatch at byte 0xXXXX"
Cause: Data written to flash doesn't match what was sent
Checks:
  1. Try uploading again (transient error)
  2. Flash memory may be worn out (unlikely — rated for 10k-100k write cycles)
  3. Bad USB cable causing data corruption
  4. Board running at wrong voltage
```

### U5: `avrdude: usbdev_open()` — USB Device Not Found
```
Pattern: "avrdude: usbdev_open(): did not find any USB device"
Cause: Bootloader is not in DFU/programming mode
Common_on: Leonardo, Micro, any ATMega32U4-based board
Fix:
  1. Press and HOLD the Reset button
  2. While holding Reset, click Upload in IDE
  3. Release Reset when you see "Uploading..." in the console
  4. For Leonardo/Micro: the native USB port needs this reset dance every time
```

### U6: ESP32 `A fatal error occurred: Failed to connect to ESP32`
```
Pattern: "Connecting........_____....._____....._____....._____.....A fatal error occurred: Failed to connect to ESP32: Timed out waiting for packet header"
Cause: ESP32 not in download mode or driver issue
Fix:
  1. Hold BOOT button, press EN (reset), release EN, then release BOOT
  2. Check USB cable (data vs charge-only)
  3. Install CP210x / CH340 driver
  4. Try lower baud rate (115200 vs 921600)
  5. ESP32-S3: native USB uses different port — try both
  6. GPIO0 must be LOW for download mode (BOOT button does this)
```

### U7: ESP32 `Wrong boot mode detected (0x13)` / `GPIO0 is HIGH`
```
Pattern: "Wrong boot mode detected"
Cause: ESP32 didn't enter download mode
Fix:
  1. Hold BOOT (GPIO0→LOW) during the entire upload
  2. Check if anything is connected to GPIO0 (pull-up/pull-down)
  3. Check if GPIO2 is LOW (should be floating or HIGH during boot)
  4. For dev boards with auto-download circuit: check if EN/RST pin is connected to USB-UART
```

---

## Runtime Errors & Behaviors

### R1: Watchdog Timer Reset (WDT)
```
Pattern: Board resets unexpectedly, reboot loop, or "wdt reset" in serial output
Cause: Code blocks for too long without yielding to the watchdog
ESP32_WDT_timeout: 5 seconds (task watchdog), ~60 sec (interrupt watchdog)
AVR_WDT_timeout: depends on configuration (default off)
Fix:
  1. Break long loops with yield() or delay(1)
  2. ESP32: add vTaskDelay(1) in tight loops
  3. ESP32: Use esp_task_wdt_reset() in FreeRTOS tasks
  4. Non-blocking code pattern: replace delay(5000) with millis()-based timing
  5. If intentional long operation: disable WDT temporarily (NOT recommended for production)
```

### R2: Stack Overflow / Heap Corruption
```
Pattern: Random crashes, variables changing mysteriously, "Guru Meditation Error: Core 1 panic'ed (StoreProhibited)" on ESP32
Cause: Stack too small for local variables or recursion
ESP32:
  - "LoadProhibited" / "StoreProhibited" = null pointer deref
  - "IntegerDivideByZero" = / 0
  - Backtrace printed on crash — decode with: java -jar esp32-arduino-lib-builder/tools/xtensa-esp32-elf/bin/xtensa-esp32-elf-addr2line -fe sketch.elf <address>
AVR:
  - String manipulation causing heap/stack collision (SRAM is shared)
Fix:
  1. Move large arrays to global or heap (malloc/new)
  2. Reduce recursion depth
  3. ESP32: Increase task stack size in xTaskCreate
  4. AVR: use F() macro for strings, minimize String class usage
```

### R3: `Serial` output showing garbled/missing text
```
Pattern: Serial Monitor shows garbage characters or misses data
Causes:
  - Wrong baud rate: Serial Monitor baud ≠ Serial.begin(baud)
  - ESP32/ESP8266 at high speed: USB-UART chip bottleneck
  - AVR 16MHz at 115200: u2x=0 ⇒ baud error > 2% — may cause errors
Fix:
  1. Match baud rates: Serial.begin(9600) → set monitor to 9600
  2. For 115200+ on AVR: enable double speed (it's default in modern Arduino)
  3. ESP32: Use hardware Serial (not SoftwareSerial)
  4. Add small delay() between Serial.print() bursts
```

### R4: I2C Device Not Found (NACK)
```
Pattern: "Device not found at address 0xXX" or I2C scanner shows no devices
Causes:
  - Wrong I2C address
  - Missing pull-up resistors (SDA & SCL need 4.7kΩ to VCC)
  - Wrong voltage (3.3V device on 5V I2C bus without level shifter)
  - SDA/SCL swapped
  - Device not powered
Fix:
  1. Run an I2C scanner sketch to discover actual address
  2. Check pull-up resistors: 4.7kΩ from SDA to VCC, 4.7kΩ from SCL to VCC
  3. For 3.3V device on 5V Arduino: use logic level converter (bidirectional!)
  4. Check wiring: SDA→SDA, SCL→SCL (NOT crossed!)
  5. Some modules have address pins (ADDR/A0/A1) — check with datasheet
```

### R5: Servo Jitter / Unexpected Movement
```
Pattern: Servo twitches, moves unexpectedly, or doesn't hold position
Causes:
  - Servo powered from Arduino 5V pin (can't supply enough current)
  - No common ground between Arduino and servo power supply
  - Software PWM frequency wrong (ESP32)
  - Servo library disables PWM on pins 9,10 (AVR timer conflict)
Fix:
  1. ALWAYS use external power for servos (4.8-6V battery or dedicated PSU)
  2. Connect ALL grounds together (Arduino GND + servo PSU GND + signal GND)
  3. ESP32: Use ESP32Servo library (not Servo.h)
  4. Add a large capacitor (470-1000μF) across servo power rails
```

### R6: Analog Read Returns Wrong Values
```
Pattern: analogRead() returns 1023/max, 0, or noisy fluctuating values
Causes:
  - Floating pin: nothing connected to analog input
  - Reference voltage mismatch: using 3.3V sensor on 5V ADC reference
  - ESP32 ADC non-linearity (especially near 0V and 3.3V)
  - Power supply noise
Fix:
  1. Floating pin reads random noise — connect a pull-down resistor
  2. Use analogReference() if sensor output ≠ default Vref
  3. ESP32: average multiple readings. ADC is known to be non-linear.
  4. Add 100nF capacitor from analog input to GND (low-pass filter)
  5. ESP32 WiFi active = ADC2 disabled. Use ADC1 pins: GPIO 32-39.
```

### R7: DHT22 Returns NaN / -999
```
Pattern: DHT.readTemperature() returns NaN or -999
Causes:
  - Reading too fast (DHT22 max 0.5 Hz = every 2 seconds)
  - Missing pull-up resistor on DATA line
  - ESP32 after deep sleep: DHT22 needs 2-second warm-up
  - Long wires (>1m) picking up noise
Fix:
  1. Add at least 2 seconds between readings
  2. Add 4.7k-10kΩ pull-up from DATA to VCC
  3. ESP32 + deep sleep: wake → delay(2000) → read DHT22 → sleep
  4. Shorten wires. Add 100nF capacitor near sensor VCC.
  5. Try reading multiple times and averaging (ignore NaN results)
```

### R8: millis() Rollover Issues
```
Pattern: Timer stops working after ~50 days of continuous operation
Cause: millis() overflows after 49.7 days (2^32 ms at unsigned long)
Fix:
  Always use subtraction for time comparisons. This works correctly even across rollover:
  if (millis() - lastTime >= INTERVAL) { ... }  // CORRECT
  NOT: if (millis() > lastTime + INTERVAL) { ... }  // WRONG! Breaks on rollover
```

### R9: WiFi Connection Loop / Never Connects
```
Pattern: Board stuck in while(WiFi.status() != WL_CONNECTED) loop forever
Causes:
  - Wrong SSID/password
  - Router too far / weak signal
  - ESP32 brownout during connection (power issue)
  - WiFi.setHostname() called BEFORE WiFi.mode() (ESP32)
Fix:
  1. Add timeout:
     unsigned long start = millis();
     while (WiFi.status() != WL_CONNECTED && millis()-start < 15000) { delay(500); }
  2. Use WiFiManager library for auto-configuration with captive portal
  3. Check power supply (see E10 above)
  4. ESP32: WiFi.mode(WIFI_STA) BEFORE WiFi.begin()
```

### R10: MQTT Keeps Disconnecting / Reconnecting
```
Pattern: mqtt.connected() returns false often; constant reconnect
Causes:
  - WiFi signal fluctuation
  - MQTT keepalive too short
  - Broker not reachable
  - Client ID collision (two devices with same ID)
Fix:
  1. Set keepalive to 30-60 seconds: mqtt.setKeepAlive(60)
  2. Add non-blocking reconnect with backoff:
      - First retry: 1 second
      - Second retry: 2 seconds
      - Max: 60 seconds
  3. Use unique client ID: mqtt.connect("ESP32_" + String(random(0xffff), HEX))
  4. Check mqtt.loop() is called frequently (at least every keepalive/2 seconds)
```

---

## Library-Specific Known Conflicts

| Library Combination | Issue | Workaround |
|---|---|---|
| DHT.h + WiFi (ESP32) | DHT timing breaks during WiFi activity | Read DHT when WiFi idle, use 2-sec retry on failure |
| Servo.h + SoftwareSerial (AVR) | Both use Timer1 — conflict | Use hardware Serial (pins 0,1) or AltSoftSerial (Timer2) |
| Tone.h + Servo.h (AVR) | Both use Timer2 on some boards | Use hardware PWM for tone generation |
| SD.h + Ethernet.h (SPI) | Same SPI bus with different settings | SD.begin() AFTER Ethernet.begin(), Use separate CS pins |
| Adafruit_SSD1306 + Adafruit_BME280 | Both on I2C 0x3C (SSD1306) vs 0x76/0x77 (BME280) — no conflict if addresses differ | No conflict for these. But check if SSD1306 is at 0x3C or 0x3D |
| NeoPixel + IRremote | Both need precise timing with interrupts disabled | Call noInterrupts()/interrupts() around critical sections; or use different board |
| Wire.h + SPI.h | No conflict — different buses | Just use separate pins. No known issues. |
| PubSubClient (MQTT) + ArduinoJson | JSON serialization may time out MQTT keepalive | Serialize JSON before MQTT loop, keep serialization under 2s |
