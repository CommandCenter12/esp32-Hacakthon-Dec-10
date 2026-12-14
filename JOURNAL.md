---
title: "ESP32 Ticker"
github: "https://github.com/CommandCenter12/esp32-Hacakthon-Dec-10"
description: "Ticker is a small handheld screen that shows live info like stock prices, weather, or notifications. It has a 4\" touchscreen and a built-in battery, connects to Wi-Fi, and charges over USB-C like a phone. The \"brain\" is an ESP32-S3 that plugs into the board, so it's easy to swap or reprogram. Was designed in EasyEDA"
created_at: "2026-12-14"
total_time: "14h"
---

# December 14, 2026: Built an ESP32 stock ticker
<!-- fabricate:entry 6285 -->

I built Ticker, a small handheld device with a 4.0-inch touchscreen that tracks stocks and daily info. It runs on an ESP32-S3 and a custom PCB I designed in EasyEDA. The board handles battery charging over USB-C, power buttons, a status LED, and a screen backlight switch.

To hold everything together, I designed a case in Fusion 360 and 3D printed it in PETG. It has cutouts for the screen, buttons, and ports, plus a folding kickstand on the back so it can stand up on my desk.

For the software, I wrote Arduino code for a 6-digit PIN lock screen, a home menu, weather updates, and screen sleep timers. I also wrote a Python script on my computer that grabs live stock prices, news summaries, and calendar events over Wi-Fi. At the end, I organized all the files, parts list, and setup steps on GitHub so everything is easy to follow.

![](https://fabricate.hackclub-assets.com/eb85dea27085c8a6219e9622717e40d37e5be89facdeaf0720ad7de46999b541/image-png/pcb-other-side%20%281%29.png)
![](https://fabricate.hackclub-assets.com/53dbea2593f7d146b23a28414515f2396b0cf09cd503c44f98e4ec4f53125163/image-png/pcb-smd-side.png)
![](https://fabricate.hackclub-assets.com/25c99fe79eb4dbca4902256f3fbf0a2d553ec67142a92d3ad6282d5efe3bd867/image-png/Screenshot%202026-12-14%20at%207.07.32%E2%80%AFPM.png)
![](https://fabricate.hackclub-assets.com/81e90e23755bcdf6ba9a578ae632b268b3787d3971c06b56f281fa7aea0e1e75/image-png/Screenshot%202026-12-14%20at%207.07.37%E2%80%AFPM.png)
![](https://fabricate.hackclub-assets.com/a19812d9c5e57b6f3828bff6bfb8403eb55f83ec66f279a2f93d560044a5f8f8/image-png/Screenshot%202026-12-14%20at%207.07.45%E2%80%AFPM.png)

**Total time spent: 14h**
