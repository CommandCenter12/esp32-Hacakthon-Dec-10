# Ticker: ESP32-S3 Handheld Stock & Info Device

A pocket device with a 4.0" touch screen. Turn it on, enter your PIN, and browse your stocks, calendar, weather and clock from an Apple TV-style home screen. A bottom bar switches to an **Ask AI** screen for quick questions.

It runs on a custom carrier PCB with an ESP32-S3, a LiPo charger (IP5306), a WS2812B status LED and three buttons.

**Demo:** [click through every screen in the interactive demo](https://claude.ai/artifact/HZGkgamUoWvstkTchnERTM) (demo data only), or open [`Demo/index.html`](Demo/index.html) in a browser.

---

## Why I Made It

I wanted a small desk and pocket screen that shows market moves, news, weather, and my schedule without pulling out my phone or opening another browser tab. Building it let me put together a custom PCB, a 3D printed case, Arduino code, and a local Python script in one project.

---

## How it works

1. **Turn it on.** Slide the power switch **SW1** to ON, then press the power button **SW3**. The screen shows "Connecting Wi-Fi…", then "Loading data…".
2. **Unlock.** The lock screen shows a keypad. Enter your 6-digit PIN. The PIN is set in `Firmware/secrets.h`.
3. **Home (Apple TV-style).** Six large tiles: **Stocks**, **Trades**, **Calendar**, **Weather**, **Clock**, **Settings**. Tap a tile to open it. `< BACK` returns to the home screen.
4. **Stocks.** Live prices and daily change for your watchlist. Tap a stock to see a short summary of recent headlines.
5. **Trades: approve or deny (planned, shown in the demo).** Proposed buy and sell orders will appear under Trades. Approve or deny each one. *This version never sends orders to a broker. Approving only records your decision.*
6. **Bottom bar (planned, shown in the demo).** Switches between **Apps** (the tile grid) and **Ask AI** (ask a question in plain English and get a short answer).
7. **Lock.** Tap the lock button **SW2** to lock. The screen dims after 30 s idle, locks after 2 min, and turns off after 1 more minute. Hold SW2 for about 1.2 s to turn the screen off.

### Feature status

| Feature | In firmware today | Notes |
| --- | :---: | --- |
| PIN lock and keypad | Yes | 6-digit PIN from `Firmware/secrets.h` |
| Home tile grid | Yes | Stocks, Calendar, Weather, Clock, Settings |
| Live stock prices and change | Yes | Finnhub, refreshed every minute |
| Stock summary from headlines | Yes | Needs the proxy (see below) |
| Calendar (today) | Yes | Needs the proxy (see below) |
| Weather | Yes | Open-Meteo, no key needed |
| Battery, USB and Wi-Fi status | Yes | |
| Trades: approve / deny | Demo only | Planned. The proxy will supply trade proposals |
| Buy / sell from the stock screen | Demo only | Planned |
| Ask AI bottom bar | Demo only | The proxy already has `/ask`. The screen is planned |

### Status LED

| Colour | Meaning |
| --- | --- |
| Red, blinking slowly | No Wi-Fi |
| Red, fast blink | Battery low, not on USB |
| Orange | Charging |
| Green | Plugged in, battery full |
| Dim blue | Locked |
| Green / red | Stocks mood (average daily change up / down) |

---

## Hardware

- **Board:** custom carrier PCB (EasyEDA, 2026-12-10). Files are in [`Hardware/`](Hardware/).
- **Brain:** ESP32-S3 DevKitC-1 (N16R8), plugged into the board.
- **Display:** 4.0" 480×320 ST7796S with XPT2046 touch, on the 14-pin header U2.
- **Power:** IP5306 charger and 5 V boost from a single-cell LiPo (connector CN1), with USB-C input.
- **Inputs:** SW1 power slide switch, SW3 power key, SW2 lock/wake button.
- **Output:** WS2812B status LED.

![Ticker Schematic](Hardware/SCH_Schematic1_1-P1_2026-12-14%20(1).png)

- Gerbers (order this file at JLCPCB or any PCB house): [`Hardware/Gerber_PCB1_2026-12-10 (1).zip`](Hardware/Gerber_PCB1_2026-12-10%20(1).zip)
- Bill of materials: [`BOM.csv`](BOM.csv).

| PCB side with the SMD parts | Other side |
| --- | --- |
| ![SMD side](Hardware/pcb-smd-side.png) | ![Other side](Hardware/pcb-other-side.png) |

- **Enclosure:** Custom case designed in Autodesk Fusion, featuring a collapsible kickstand on the back and cutouts for the screen, ports, and buttons (printed in PETG).

| Enclosure front | Side profile & ports | Back with collapsible kickstand |
| --- | --- | --- |
| <img width="770" height="509" alt="Screenshot 2026-12-14 at 6 46 16 PM" src="https://github.com/user-attachments/assets/c5e499af-d253-4667-9464-0d9019173e88" /> | <img width="354" height="162" alt="Screenshot 2026-12-14 at 6 47 21 PM" src="https://github.com/user-attachments/assets/b0adeccc-08b8-4348-8e94-30bde37184d9" /> | <img width="328" height="195" alt="Screenshot 2026-12-14 at 6 47 40 PM" src="https://github.com/user-attachments/assets/32191405-ff13-4897-9faa-93551e9b7e9d" /> |

## Bill of Materials (BOM)

| No. | Qty | Designator | Part / Description | Notes |
| --- | --- | --- | --- | --- |
| 1 | 1 | U1 | ESP32-S3 DevKitC-1 N16R8 | Using N16R8 instead of N8R8 |
| 2 | 1 | Display | 4.0-inch ST7796S SPI TFT display | Already owned |
| 3 | 1 | BAT1 | 3.7 V 2000mAh LiPo battery + shipping | 1 battery on AliExpress ($10.56 total) |
| 4 | 1 | LED1 | WS2812B 5050 RGB LED (AliExpress, $7.93, free shipping) | Replaced $6 LED; hand-soldered instead of LCSC C114586 (100-pack option) |
| 5 | 1 | U2 | 14-pin 2.54 mm display socket | Not assembled by JLCPCB, hand-soldered |
| 6 | 1 | SW1 | Power slide switch | Not assembled by JLCPCB, hand-soldered |
| 7 | 1 | PCB | Custom PCB ($41.64 + $31.20 shipping) | $72.84 before coupons |
| 8 | 1 | Enclosure | PETG filament (1 spool) + .f3d / .step / .stl | 3D printed case and kickstand |
| 9 | 1 | Hardware | M3 screws and standoffs | 4x M3x25 case, 2x M3x16 kickstand, M3x10 standoffs |
| 10 | 1 | Filament (Black) | Black filament spool + .f3d / .step / .stl ($[PRICE]) | 3D printed case and kickstand; verify total stays <= $125.00 |
## Pinout

| Function | ESP32-S3 Pin | Notes |
| --- | --- | --- |
| TFT CS / RST / DC | GPIO 8 / 9 / 10 | Set in `User_Setup.h` (`ST7796_DRIVER`) |
| TFT MOSI / SCLK / MISO | GPIO 11 / 12 / 13 | HSPI display bus in `User_Setup.h` |
| Touch CLK / CS / DIN / DO / IRQ | GPIO 14 / 15 / 16 / 17 / 18 | Dedicated SPI bus in `ticker.ino` |
| Backlight (`BL_PIN`) | GPIO 40 | Active LOW P-MOSFET (`0` = off, `255` = full) |
| RGB LED (`LED_PIN`) | GPIO 21 | WS2812B status LED |
| Lock button SW2 (`BTN_PIN`) | GPIO 42 | Active LOW to GND (tap = lock/wake, hold = screen off) |
| Battery Sense (`BAT_PIN`) | GPIO 1 | Voltage divider R5/R6 (ratio 2:1) |
| USB Sense (`USB_PIN`) | GPIO 2 | USB 5 V divider R7/R8 (ratio 2:1) |

## Repository layout

    BOM.csv
    JOURNAL.md
    LICENSE
    .gitignore
    Hardware/
      Gerber_PCB1_2026-12-10 (1).zip
      Hackathon Dec 10 ticker.f3d
      ProDoc_PCB1_2026-12-14.epro
      SCH_Schematic1_1-P1_2026-12-14 (1).png
      Ticker case (all parts).stl
      Ticker case (full assembly).step
      pcb-other-side.png
      pcb-smd-side.png
    Firmware/
      ticker.ino
      User_Setup.h
      secrets.h.example
    Proxy/
      proxy.py
      calendar.example.json
    Demo/
      index.html

---

## Setup

### 1. Flash the device

1. Clone or download the repository (`CommandCenter12/esp32-Hacathon-Dec-10`).
2. Install the Arduino IDE 2 and the **esp32 board package 3.x** (Boards Manager).
3. Install these libraries (Library Manager): **TFT_eSPI**, **XPT2046_Touchscreen**, **ArduinoJson** (v7), **Adafruit NeoPixel**.
4. Back up the original `Documents/Arduino/libraries/TFT_eSPI/User_Setup.h`, then replace it with `Firmware/User_Setup.h`.
5. Copy `Firmware/secrets.h.example` to `Firmware/secrets.h` and fill in your Wi-Fi name and password, your PIN, your Finnhub key, your computer's IP address, your location and your time zone. This file stays on your computer. Git ignores it.
6. Select the board **ESP32S3 Dev Module** with **USB CDC On Boot: Enabled** and **PSRAM: OPI PSRAM**, then upload `Firmware/ticker.ino`.

### 2. Run the proxy on your computer

The device fetches calendar events and stock summaries from a small server on your computer, on the same Wi-Fi. The proxy needs only Python 3, with no packages to install.

- `cd Proxy`
- `export FINNHUB_KEY=your_finnhub_key`
- `export ANTHROPIC_API_KEY=your_claude_api_key`
- `python3 proxy.py`

---

## License

This project is licensed under the [MIT License](LICENSE).
