# Sensor & Actuator Knowledge Base — Top 50 Devices

> **Purpose**: Hardware matching for Module 1 (Intent→Prototype) and Module 2 (Code→Circuit reverse engineering).
> **Format**: Device specs, typical library, pinout, and known issues.

---

## 🌡️ Temperature & Humidity

### DHT11 — Basic Temp & Humidity
```yaml
type: sensor
measures: temperature, humidity
protocol: one-wire (proprietary)
voltage: 3.3V–5V
pins: VCC, DATA, NC, GND
library: DHT.h (Adafruit) or DHT sensor library
accuracy: ±2°C, ±5% RH
range: 0–50°C, 20–80% RH
sample_rate: 1 Hz max
pull_resistor: 4.7k–10kΩ on DATA pin
cost: ~$1
known_issues:
  - Sampling faster than 1 Hz returns stale data
  - Needs pull-up resistor on DATA line
  - DHT11 vs DHT22: Different library initialization
wiring: "VCC→5V/3.3V, DATA→any digital pin (with 4.7k pull-up to VCC), GND→GND"
```

### DHT22 / AM2302 — Precision Temp & Humidity
```yaml
type: sensor
measures: temperature, humidity
protocol: one-wire (proprietary)
voltage: 3.3V–5V
pins: VCC, DATA, NC, GND (4-pin); VCC, SDA, GND (3-pin AM2302)
library: DHT.h (Adafruit), DHT sensor library (adafruit/DHT-sensor-library)
accuracy: ±0.5°C, ±2% RH
range: -40–80°C, 0–100% RH
sample_rate: 0.5 Hz (2 sec between reads)
cost: ~$3
known_issues:
  - Same name conflict: DHT.h vs DHT_U.h vs DHT sensor library
  - ESP32 + deep sleep: DHT22 timing breaks on wake (need 2 sec warm-up)
  - ESP8266: Software interrupt timing issues
  - Do NOT call read() faster than every 2 seconds
```

### DS18B20 — Waterproof 1-Wire Temp Sensor
```yaml
type: sensor
measures: temperature
protocol: 1-Wire (Dallas/Maxim)
voltage: 3.3V–5V
pins: VCC(red), DATA(yellow), GND(black) — 3-wire; or parasitic power (2-wire)
library: OneWire.h + DallasTemperature.h
accuracy: ±0.5°C (-10 to +85°C)
range: -55–125°C
resolution: 9–12 bit configurable
cost: ~$2-5 (waterproof probe version)
known_issues:
  - Parasitic power mode unreliable for long cables
  - Multiple sensors: Need to discover ROM addresses first
  - AVR: DallasTemperature library is RAM-heavy (~150 bytes/instance)
```

### BME280 — Temp, Humidity, Pressure
```yaml
type: sensor
measures: temperature, humidity, barometric pressure, altitude (calculated)
protocol: I2C (0x76 or 0x77) or SPI
voltage: 1.7–3.6V (module versions have regulator for 5V)
library: Adafruit BME280, SparkFun BME280, BME280 (BlueDot), BME280 (Seeed)
accuracy: ±1°C, ±3% RH, ±1 hPa
i2c_addr: 0x76 (SDO→GND) or 0x77 (SDO→VCC)
cost: ~$3-8
known_issues:
  - Multiple incompatible libraries — Adafruit_BME280 vs SparkFunBME280 vs Seeed
  - I2C address conflict with BMP280 on same bus
  - BMP280 vs BME280: BMP280 lacks humidity. Same I2C addresses.
  - ESP32 I2C at 100 kHz: works; 400 kHz: may need pull-up adjustment
```

### BMP280 — Temp, Pressure (no humidity)
```yaml
type: sensor
measures: temperature, barometric pressure
protocol: I2C (0x76/0x77) or SPI
library: Adafruit BMP280
accuracy: ±1°C, ±1 hPa
same_as_bme: "BME280 minus humidity sensor"
known_issues:
  - Often sold as BME280 on AliExpress — verify humidity actually works
```

### SHT31 — High-Accuracy Temp & Humidity (I2C)
```yaml
type: sensor
measures: temperature, humidity
protocol: I2C (0x44 or 0x45)
voltage: 2.4–5.5V
library: Adafruit SHT31, Sensirion SHT3x
accuracy: ±0.3°C, ±2% RH
i2c_addr: 0x44 (ADDR→GND), 0x45 (ADDR→VCC)
cost: ~$5-10
notes: More accurate than DHT22. Faster sampling. Industrial-grade option.
```

### AHT10 / AHT20 — Modern Low-Cost I2C Temp/Humidity
```yaml
type: sensor
measures: temperature, humidity
protocol: I2C (0x38)
voltage: 1.8–3.6V
library: Adafruit AHTx0, AHT10
accuracy: ±0.3°C, ±2% RH
cost: ~$1-2
known_issues:
  - Needs initialization command after power-up
  - 3.3V only on raw chip; modules have LDO
  - Never comes in 5V version natively
```

---

## 💡 Light & Optical

### BH1750 — Ambient Light Sensor (Lux)
```yaml
type: sensor
measures: illuminance (lux)
protocol: I2C (0x23 or 0x5C)
voltage: 2.4–3.6V (module: up to 5V via LDO)
library: BH1750 (Claws), BH1750FVI
range: 1–65535 lux
resolution: 1 lux (High Res Mode), 0.5 lux (High Res Mode 2)
i2c_addr: 0x23 (ADDR→LOW), 0x5C (ADDR→HIGH)
cost: ~$2
known_issues:
  - I2C address depends on ADDR pin connection
  - Measurement mode must be set before reading
```

### TCS34725 — RGB Color Sensor
```yaml
type: sensor
measures: color (RGB + Clear channels), color temperature
protocol: I2C (0x29)
voltage: 2.7–3.6V
library: Adafruit TCS34725
features: IR blocking filter, LED flash driver
integration_time: 2.4ms – 700ms
cost: ~$5
notes: Much better than TCS3200. True color measurement with IR filter.
```

### VEML7700 — High-Accuracy Ambient Light
```yaml
type: sensor
measures: illuminance (lux)
protocol: I2C (0x10)
voltage: 2.5–3.6V
library: Adafruit VEML7700
range: 0.0036 – 167,000 lux (±10% accuracy)
cost: ~$7
notes: Near-human-eye spectral response. Better than BH1750 at low light.
```

### TSL2561 — Dual Light-to-Digital
```yaml
type: sensor
measures: IR + full spectrum → lux calculation
protocol: I2C (0x29, 0x39, 0x49)
library: Adafruit TSL2561
cost: ~$5 (discontinued, clones common)
notes: Obsolete Adafruit product. BH1750 or VEML7700 preferred for new designs.
```

---

## 📏 Distance & Motion

### HC-SR04 — Ultrasonic Distance Sensor
```yaml
type: sensor
measures: distance (2–400 cm)
protocol: GPIO (TRIG output, ECHO input — pulse width)
voltage: 5V (ECHO is 5V output — level shift needed on 3.3V boards!)
pins: VCC, TRIG, ECHO, GND
library: NewPing, HCSR04, or manual pulseIn()
working_principle: Trigger 10μs HIGH → measure ECHO HIGH duration → distance = (duration/2) / 29.1 (cm)
accuracy: ±3 mm
cost: ~$1
known_issues:
  - ECHO is 5V — WILL DAMAGE 3.3V boards (ESP32/MKR/Pico) without voltage divider!
  - pulseIn() blocks for up to 25ms (NewPing is non-blocking alternative)
  - Min range ~2cm (blind zone). Max reliable ~3m indoors.
  - Out-of-range returns 0 (NewPing) or timeout (pulseIn)
wiring: "VCC→5V, TRIG→pin (OUTPUT), ECHO→pin (INPUT, with 1k/2k divider for 3.3V), GND→GND"
```

### JSN-SR04T — Waterproof Ultrasonic Distance
```yaml
type: sensor
measures: distance (20–600 cm)
protocol: GPIO (same as HC-SR04)
voltage: 5V
library: NewPing (same as HC-SR04)
cost: ~$5
notes: Waterproof version. Larger minimum range (20cm). Same interface as HC-SR04.
```

### VL53L0X — ToF Laser Distance (I2C)
```yaml
type: sensor
measures: distance (30–2000 mm, ST ToF)
protocol: I2C (0x29 default)
voltage: 2.6–3.5V
library: Adafruit VL53L0X, VL53L0X (Pololu)
accuracy: ±3% (up to 1m); ±5% (beyond)
cost: ~$8
known_issues:
  - Fixed I2C address 0x29 — must use XSHUT+multiplexing for multiple sensors
  - Enclosure/glass over the sensor adds offset error
  - Sunlight interference at long range
```

### VL53L1X — ToF Laser Distance (Long Range)
```yaml
type: sensor
measures: distance (40–4000 mm, 50 Hz)
protocol: I2C (0x29 default, programmable address)
library: SparkFun VL53L1X, Adafruit VL53L1X
range: 4m (indoor, dark), ~1.3m (outdoor, bright sun)
cost: ~$11
notes: Programmable I2C address. Better outdoor performance. ROIs for multi-zone.
```

### MPU6050 — 6-Axis IMU (Accel + Gyro)
```yaml
type: sensor
measures: 3-axis acceleration, 3-axis angular velocity, temperature
protocol: I2C (0x68 or 0x69)
voltage: 2.4–3.6V (module: GY-521 has LDO for 5V)
library: Adafruit MPU6050, MPU6050 (Electronic Cats), MPU6050_light
features: Digital Motion Processor (DMP)
cost: ~$3 (GY-521 module)
known_issues:
  - Multiple incompatible libraries (Adafruit, ElectronicCats, jrowberg/i2cdevlib)
  - DMP chip needs special firmware upload (jrowberg library does this)
  - GY-521 module: often bad clones. VLOGIC pin needs 3.3V.
  - GY-521 SDA/SCL have no on-board pull-ups; add external 4.7k pull-ups
```

### ADXL345 — 3-Axis Accelerometer
```yaml
type: sensor
measures: acceleration (±2/4/8/16g)
protocol: I2C (0x53 or 0x1D) or SPI
library: Adafruit ADXL345, SparkFun ADXL345
cost: ~$5
notes: Simple, reliable accelerometer. No gyroscope.
```

---

## 🌿 Environmental & Air Quality

### MQ-2 — Smoke / Combustible Gas (LPG, Propane, H2, CH4)
```yaml
type: sensor
measures: combustible gas concentration
protocol: analog (A0 output) + digital threshold (D0, comparator with pot)
voltage: 5V (heater), 5V (measurement)
library: MQUnifiedsensor
preheat_time: 24–48 hours (first use) / 2 minutes (routine)
cost: ~$2
known_issues:
  - Needs LONG preheat (24h+ for accurate calibration)
  - Analog output is non-linear; needs calibration curve
  - Heater draws ~150mA at 5V — do NOT power from Arduino 5V pin
  - Not selective — responds to many gases
```

### MQ-135 — Air Quality (NH3, NOx, Alcohol, Benzene, Smoke, CO2)
```yaml
type: sensor
measures: air quality (broad spectrum gas sensor)
protocol: analog (A0)
voltage: 5V heater
library: MQUnifiedsensor
preheat_time: 24h+
cost: ~$2
notes: Most commonly used for "air quality index" DIY projects. Not a true CO2 sensor.
```

### CCS811 — VOC & eCO2 (I2C)
```yaml
type: sensor
measures: eCO2 (equivalent CO2), TVOC (total volatile organic compounds)
protocol: I2C (0x5A or 0x5B)
voltage: 1.8–3.6V
library: Adafruit CCS811, SparkFun CCS811
warmup: 20 min for stable readings (48 hours for full accuracy)
cost: ~$10
known_issues:
  - ADDR pin LOW = 0x5A, HIGH = 0x5B
  - Needs baseline calibration in fresh air
  - Interrupt pin can indicate data ready / threshold exceeded
  - 20 min warm-up required; readings drift during this period
```

### SGP30 — VOC & eCO2 (I2C)
```yaml
type: sensor
measures: TVOC, eCO2, H2, ethanol
protocol: I2C (0x58)
library: Adafruit SGP30, Sensirion SGP30
cost: ~$15
notes: Better than CCS811. Built-in humidity compensation (feed it RH% for best accuracy).
```

### PMS5003 — PM1.0/PM2.5/PM10 Particulate Matter
```yaml
type: sensor
measures: PM1.0, PM2.5, PM10 (μg/m³)
protocol: UART (9600 baud, 8N1) — active mode pushes data every ~1 sec
voltage: 5V
library: PMS, Adafruit PM25AQI
cost: ~$15
known_issues:
  - Active mode: constantly pushes data on serial; can't share UART with debug output
  - Needs 5V power; fan inside wears out (rated for ~8000 hours)
  - SoftwareSerial at 9600 on AVR: may drop bytes
  - Alternative: PMS7003 (smaller, cheaper, same protocol)
```

### SCD30 — True CO2, Temp, Humidity (NDIR)
```yaml
type: sensor
measures: CO2 (NDIR), temperature, humidity
protocol: I2C (0x61)
voltage: 3.3–5.5V
library: Adafruit SCD30, SparkFun SCD30
accuracy: ±30 ppm + 3%
range: 400–10,000 ppm
cost: ~$40-50
notes: True NDIR CO2 sensor — much more accurate than eCO2 from CCS811/SGP30.
```

### MH-Z19B — True CO2 (NDIR, UART)
```yaml
type: sensor
measures: CO2 (NDIR)
protocol: UART (9600 baud) + PWM output
voltage: 4.5–5.5V
library: MH-Z19, MHZ19
cost: ~$20
notes: Popular in DIY air quality. Less accurate than SCD30 but half the price. Auto-calibration.
```

---

## 🖥️ Displays

### SSD1306 OLED — 128×64 / 128×32 (I2C)
```yaml
type: actuator (display)
protocol: I2C (0x3C or 0x3D)
voltage: 3.3V–5V
library: Adafruit SSD1306 + Adafruit GFX
resolution: 128×64 or 128×32 monochrome
cost: ~$3-5
known_issues:
  - I2C address 0x3C is default. Some use 0x3D (check board marking)
  - Needs Adafruit_GFX.h companion library
  - refresh too fast → flickering
  - 32-line version: display.println() may overflow off-screen silently
```

### SH1106 OLED — 128×64 (I2C, different controller)
```yaml
type: actuator (display)
protocol: I2C (0x3C + special init) or SPI
library: U8g2lib (U8G2_SH1106_128X64_NONAME_1_HW_I2C)
notes: Often sold as SSD1306 on AliExpress. Different init sequence. Use U8g2 for compatibility.
```

### ILI9341 TFT — 320×240 Color (SPI)
```yaml
type: actuator (display)
protocol: SPI (4-wire)
pins: VCC, GND, CS, RESET, DC/RS, MOSI(SDI), SCK, LED, MISO(optional), T_* (touch, optional)
library: Adafruit ILI9341, TFT_eSPI (Bodmer — much faster)
voltage: 3.3V or 5V
cost: ~$5-10
known_issues:
  - TFT_eSPI needs user configuration: edit User_Setup.h for pin mapping
  - 5V version with level shifters may cause signal integrity issues
  - Touch controller is usually XPT2046 (separate SPI, different CS)
  - Can draw >200mA with full backlight
```

### ST7735 TFT — 128×160 Color (SPI)
```yaml
type: actuator (display)
protocol: SPI
library: Adafruit ST7735, TFT_eSPI
cost: ~$3
notes: Smaller, cheaper ILI9341. Same libraries.
```

### HD44780 LCD — 16×2 / 20×4 Character
```yaml
type: actuator (display)
protocol: 4-bit or 8-bit parallel, or I2C via PCF8574 backpack
pins_parallel: RS, EN, D4, D5, D6, D7 (4-bit mode)
pins_i2c: GND, VCC, SDA, SCL (with PCF8574 backpack)
library: LiquidCrystal (parallel), LiquidCrystal_I2C (I2C backpack)
voltage: 5V (parallel), 3.3–5V (I2C backpack)
cost: ~$3 + $1 (I2C backpack)
known_issues:
  - No backlight: need to connect backlight pin + transistor
  - I2C backpack: address is usually 0x27 or 0x3F (use I2C scanner)
  - LiquidCrystal_I2C library conflicts: multiple forks with different constructors
  - Parallel mode uses 6+ pins (I2C uses only 2 pins!)
```

---

## 🔊 Audio & Sound

### MAX9814 — Electret Mic Amplifier with AGC
```yaml
type: sensor
measures: audio amplitude
protocol: analog output
voltage: 2.7–5.5V
features: Automatic Gain Control (AGC), adjustable gain (40/50/60 dB)
pins: VCC, GND, OUT, GAIN (optional)
cost: ~$5
known_issues:
  - AGC attacks fast, releases slow — not good for precise SPL measurement
  - 3.3V output max. Works with 3.3V or 5V ADC.
```

### I2S MEMS Microphone (INMP441 / ICS-43434)
```yaml
type: sensor
measures: digital audio (I2S)
protocol: I2S (BCLK, WS, DATA)
library: ESP8266Audio or built-in I2S driver (ESP32)
cost: ~$3
notes: Digital audio — vastly superior to analog mics. ESP32 has native I2S peripheral.
```

### DFPlayer Mini — MP3 Player
```yaml
type: actuator
protocol: UART (9600 bps default) + DAC to speaker
pins: VCC, GND, RX, TX, SPK1, SPK2, DAC_R, DAC_L
library: DFRobotDFPlayerMini, DFPlayer
voltage: 4.2–5V
storage: microSD card (FAT16/FAT32, max 32 GB)
cost: ~$3
known_issues:
  - 3.3V logic (RX/TX are 3.3V — safe for ESP32, needs level shifting for 5V Arduino)
  - Power: speakers need separate amplifier; DAC outputs are line-level
  - SoftwareSerial on AVR at 9600 can work (hardware serial preferred)
  - File naming: /01/001xxx.mp3 format
```

---

## 🏃 Motion & Position

### SG90 — Micro Servo (9g)
```yaml
type: actuator
motion: 0–180° (typical)
protocol: PWM (500–2500 μs pulse, 20ms period = 50 Hz)
voltage: 4.8–6V (recommend separate power, NOT Arduino 5V pin)
torque: 1.2 kg·cm @ 4.8V
library: Servo.h (built-in), ESP32Servo (ESP32)
cost: ~$2
known_issues:
  - Multiple servos MUST use external power supply
  - Arduino Servo library disables PWM on pins 9 & 10 (Timer1) for AVR
  - ESP32: Servo.h does NOT work — use ESP32Servo library instead
  - During stall/start: each servo can draw >750mA
  - MG90S is metal-gear version (stronger, ~$4)
```

### MG996R — Metal Gear Servo (High Torque)
```yaml
type: actuator
torque: 10 kg·cm @ 4.8V, 12 kg·cm @ 6V
protocol: PWM (same as SG90)
cost: ~$5-8
notes: Heavy servo. Absolutely needs external power. Can draw 2A+ stall current.
```

### 28BYJ-48 — 5V Stepper Motor + ULN2003 Driver
```yaml
type: actuator
steps_per_rev: 2048 (full-step) / 4096 (half-step)
protocol: 4 GPIO pins → ULN2003 driver → motor coils
voltage: 5V (motor), 5–12V (driver logic)
library: Stepper.h (built-in), AccelStepper (better — supports acceleration)
cost: ~$3 (motor + driver)
known_issues:
  - Stepper.h: blocks during movement. Use AccelStepper for non-blocking.
  - ULN2003 output is inverted — LED indicators on driver board are misleading
  - Sequence: IN1→IN2→IN3→IN4 (full-step), IN1→IN1+IN2→IN2→... (half-step)
```

### NEMA17 — 12V Stepper Motor + A4988 / DRV8825 Driver
```yaml
type: actuator
steps_per_rev: 200 (full-step), up to 3200 with microstepping
protocol: STEP + DIR pins to driver
library: AccelStepper
driver_pins: STEP, DIR, (ENABLE optional), (MS1/MS2/MS3 for microstep config)
cost: ~$10 motor + $3 driver
known_issues:
  - A4988: 1A max without heatsink. DRV8825: 1.5A.
  - DRV8825: Smooth motion but audible whine. A4988: Less noise.
  - Current limit MUST be set via potentiometer on driver (Vref)
  - Motor power is separate (12V/24V) — do NOT use Arduino VIN
```

---

## 📡 Wireless & Communication

### nRF24L01+ — 2.4GHz Radio Transceiver
```yaml
type: communication
protocol: SPI (CE, CSN pins configurable)
range: ~100m (PA+LNA version with antenna: ~1000m)
voltage: 1.9–3.6V (3.3V logic; NEVER connect to 5V!)
library: RF24 (TMRh20), RadioHead nRF24
freq: 2.4 GHz ISM
data_rate: 250 kbps / 1 Mbps / 2 Mbps
cost: ~$1 (bare), ~$3 (PA+LNA with antenna)
known_issues:
  - 3.3V ONLY — 5V kills the chip instantly
  - Bare module needs 100μF capacitor across VCC/GND for stable operation
  - PA+LNA version draws 115mA during TX — needs dedicated 3.3V regulator
  - Same 2.4 GHz band as WiFi — interference in dense environments
```

### HC-05 — Bluetooth 2.0 Classic (Master/Slave)
```yaml
type: communication
protocol: UART (9600 baud default, configurable via AT commands)
voltage: 3.3V logic (many modules have 5V-tolerant RX pin)
range: ~10m
library: SoftwareSerial (built-in)
cost: ~$4
known_issues:
  - AT mode: enter by holding button during power-up (baud changes to 38400)
  - Master mode needs complex pairing sequence
  - BLE (HC-08/HM-10) not the same as Bluetooth Classic (HC-05/HC-06)
  - HC-06 is slave-only; HC-05 can be master or slave
  - Android/iOS BLE apps will NOT find HC-05 — it's BT Classic, not BLE
```

### HC-08 / HM-10 — BLE 4.0 Module
```yaml
type: communication
protocol: UART (AT commands for config)
service_uuid: FFE0 (notify: FFE1)
voltage: 3.3V
cost: ~$4
notes: True BLE module. Works with phone apps (LightBlue, nRF Connect). NOT compatible with HC-05.
```

---

## 💾 Storage & RTC

### DS3231 — High-Precision RTC
```yaml
type: component
measures: real-time clock + temperature
protocol: I2C (0x68)
accuracy: ±2 ppm (±1 min/year)
backup: CR2032 battery (keeps time when powered off)
library: RTClib (Adafruit), uRTCLib, DS3231
cost: ~$2 (ZS-042 module)
known_issues:
  - ZS-042 module includes 24C32 EEPROM at I2C 0x57 — same bus, no conflict
  - Module may ship with battery holder shorting VCC to GND (remove plastic film)
  - First-time time setting required
```

### DS1307 — Basic RTC (I2C)
```yaml
type: component
protocol: I2C (0x68)
library: RTClib (Adafruit)
accuracy: ±2 sec/day (poorer than DS3231)
cost: ~$1
notes: Less accurate than DS3231. No temperature compensation. DS3231 is preferred.
```

### MicroSD Card Module (SPI)
```yaml
type: storage
protocol: SPI (CS, MOSI, MISO, SCK)
voltage: 3.3V (most modules have 3.3V regulator + 5V level shifters)
library: SD.h (built-in), SdFat (faster, more features)
format: FAT16 or FAT32
cost: ~$2
known_issues:
  - Some modules have faulty level shifters — only work at 3.3V
  - Must call SD.begin(cs_pin) before use
  - File.close() is REQUIRED after writing or data is lost
  - AVR: SD library alone uses ~1KB SRAM. Use SdFat for better performance.
```

---

## ⚡ Power & Motor Control

### L298N — Dual H-Bridge Motor Driver
```yaml
type: actuator driver
channels: 2 (2 DC motors or 1 stepper motor)
voltage: 5V logic, 7–12V motor power
current: 2A per channel (peak 3A) — needs heatsink
pins: ENA, IN1, IN2, IN3, IN4, ENB
cost: ~$3
known_issues:
  - Voltage drop: ~2V lost across bridge → 12V supply = 10V to motor
  - Inefficient — generates significant heat. MOSFET drivers (L9110S, TB6612) are better.
  - ENA/ENB jumpers must be installed if you don't use PWM speed control
```

### TB6612FNG — MOSFET Dual Motor Driver (better than L298N)
```yaml
type: actuator driver
channels: 2
voltage: 2.5–13.5V motor, 2.7–5.5V logic
current: 1.2A per channel (peak 3.2A)
efficiency: Much better than L298N (MOSFET-based, ~0.5V drop)
cost: ~$4
notes: Recommended over L298N for battery-powered projects. Breakout from SparkFun/Pololu.
```

### L9110S — Single-Channel Motor Driver
```yaml
type: actuator driver
channels: 1 (DC motor or fan)
voltage: 2.5–12V motor, 2.5–12V logic
current: 800mA continuous
pins: IA, IB (PWM+dir or 2-PWM)
cost: ~$0.5
best_for: Small DC motors, fans, pumps
```

### INA219 — I2C Current/Power Monitor
```yaml
type: sensor
measures: bus voltage (0–26V), shunt voltage, current (via shunt resistor), power
protocol: I2C (0x40–0x4F)
library: Adafruit INA219
accuracy: ±1% (0.1Ω shunt)
cost: ~$5
known_issues:
  - I2C address range: 0x40 (A0=GND,A1=GND) to 0x4F (A0=VCC,A1=VCC)
  - Default shunt 0.1Ω limits current to 3.2A (32V max at ADC saturation)
  - For larger currents: replace shunt resistor with smaller value
```

---

## 🎮 Input & Control

### Rotary Encoder (KY-040)
```yaml
type: sensor
protocol: 2 GPIO (CLK + DT) + optional SW (push button)
library: Encoder (PJRC, interrupt-based), RotaryEncoder, AiEsp32RotaryEncoder
resolution: 20 pulses/revolution (typical)
known_issues:
  - Without interrupt-based library: misses steps at fast rotation
  - Pull-up resistors needed (many modules have them onboard)
  - Debouncing: hardware capacitor on module or software debounce (5ms)
```

### Membrane Matrix Keypad (4×4 / 4×3)
```yaml
type: sensor
protocol: 8 GPIO (4 row outputs, 4 column inputs) or I2C via PCF8574
library: Keypad.h
known_issues:
  - 8 GPIO pins is a lot — use I2C PCF8574 version if pin-constrained
  - Ghosting: pressing 3 keys in an L-shape can phantom-detect a 4th key
```

---

## 🔌 I/O Expanders & ADC/DAC

### PCF8574 / PCF8574T — I2C 8-bit GPIO Expander
```yaml
type: component
channels: 8 GPIO (quasi-bidirectional)
protocol: I2C (0x20–0x27 for PCF8574; 0x38–0x3F for PCF8574A)
cost: ~$1
library: PCF8574.h, LiquidCrystal_I2C (on the same chip!)
notes: Common on I2C LCD backpacks. Quasi-bidirectional means no true OUTPUT vs INPUT distinction.
```

### MCP23017 — I2C 16-bit GPIO Expander
```yaml
type: component
channels: 16 GPIO (2 banks of 8, fully configurable with pull-ups)
protocol: I2C (0x20–0x27)
library: Adafruit MCP23017
cost: ~$3
notes: Much better than PCF8574! True input/output, interrupts per pin, 25mA per pin drive.
```

### ADS1115 — 16-bit ADC (4-ch, I2C)
```yaml
type: component
channels: 4 single-ended or 2 differential
protocol: I2C (0x48–0x4B)
resolution: 16-bit (±0.1875 mV at 4.096V FS)
library: Adafruit ADS1X15
cost: ~$5
best_for: Precision voltage measurement, differential sensor reading, AVR ADC upgrade
known_issues:
  - Not a replacement for fast sampling: max 860 SPS
  - PGA settings: ±6.144V, ±4.096V, ±2.048V, ±1.024V, ±0.512V, ±0.256V
```

### MCP3008 — 10-bit ADC (8-ch, SPI)
```yaml
type: component
channels: 8 single-ended (10-bit)
protocol: SPI
library: Adafruit MCP3008
cost: ~$4
notes: Good for adding analog inputs at 200 ksps. 5V operation.
```

### MCP4725 — 12-bit DAC (I2C)
```yaml
type: component
channels: 1 (12-bit DAC, 0–VCC)
protocol: I2C (0x60–0x67)
library: Adafruit MCP4725
cost: ~$3
best_for: Analog output for control loops, waveform generation
```

---

## 🔴 Quick Reference: Pin Wiring Tables

### I2C Sensor Wiring (Standard)
```
Sensor VCC → 3.3V or 5V (check sensor spec!)
Sensor GND → GND
Sensor SDA → Board SDA (Uno: A4, Mega: 20, ESP32: 21, Nano: A4)
Sensor SCL → Board SCL (Uno: A5, Mega: 21, ESP32: 22, Nano: A5)
# Add 4.7kΩ pull-up resistors if the board/module doesn't have them
```

### SPI Device Wiring (Standard)
```
Device VCC → 3.3V or 5V
Device GND → GND
Device MOSI → Board MOSI (Uno: 11, Mega: 51, ESP32: 23)
Device MISO → Board MISO (Uno: 12, Mega: 50, ESP32: 19)
Device SCK  → Board SCK  (Uno: 13, Mega: 52, ESP32: 18)
Device CS   → Any GPIO (configurable)
```

### Common Pin Conflicts on ESP32
```
Pins 34, 35, 36, 39: INPUT ONLY (no internal pull-up/pull-down)
Pins 6-11: Connected to internal SPI flash — AVOID
ADC2 pins (many): Unusable when WiFi is active (use ADC1 pins: 32-39)
Pins 1, 3: UART0 (connected to USB-serial) — avoid for GPIO
Pins 21, 22: Default I2C
Pins 16, 17: UART2 (default RX2, TX2) — safe for GPIO if not using UART2
```

### Common Pin Conflicts on Arduino Uno/Nano (ATmega328P)
```
Pin 0, 1: UART (connected to USB chip) — avoid during Serial communication
Pin 13: Built-in LED (pull-up). Has resistor — can be used but LED may flicker.
Pins 3, 5, 6, 9, 10, 11: PWM capable (all 6 PWM pins use different timers — but Servo library disables PWM on 9 & 10)
Pins 10, 11, 12, 13: SPI (used by ICSP header too)
Pin A4, A5: I2C (shared with SDA/SCL)
```
