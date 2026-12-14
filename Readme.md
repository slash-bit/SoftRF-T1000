# SoftRF T1000E Dual Protocol (FLARM + FANET) Implementation

![SoftRF](https://img.shields.io/badge/SoftRF-VB09-blue)
![Status](https://img.shields.io/badge/Status-Production-green)
![License](https://img.shields.io/badge/License-GPL--3.0-green)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-buy%20me%20a%20coffee-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/vladbelayev)

A dual-protocol aircraft detection and traffic awareness system for pilots using **Seeed T1000E** hardware with **LR1110 radio chip**. Simultaneously supports **FLARM (Legacy)** and **FANET** protocols with GPS PPS-synchronized time-slicing.

##  Overview

This project extends Moshe Braner's fork of [SoftRF](https://github.com/moshe-braner/SoftRF/tree/master) to SenseCap T1000E-Card device with simultaneous FLARM and FANET protocol support, enabling a single device to detect and transmit position data in two incompatible RF formats without collision or interference.

### Key Features

- **Dual Protocol Support**: FLARM (FSK @ 868.2 MHz) + FANET (LoRa @ 868.2 MHz)
- **GPS PPS Synchronization**: Microsecond-level timing accuracy via GPS pulse-per-second signal
- **Fast Protocol Switching**: ~5-6ms radio reconfiguration between FSK and LoRa modes
- **LR1110 Optimized**: Fast standby mode transitions, minimal SPI overhead
- **Traffic Awareness**: Real-time aircraft detection and collision alerts
- **Multi-Format Export**: NMEA, GDL90, D1090, JSON, MAVLink output
- **SenseCap T1000E Card
<img width="391" height="317" alt="SenseCap_T1000E" src="https://github.com/user-attachments/assets/3e919131-ca08-4444-bbb6-4e658738db44" />

## Publishing a release

Releases are tagged `VB<major>-<number>`, for example `VB09-01` (version code 901). Attach these assets, built from the same source:

| Asset | SoftDevice | Used by |
|---|---|---|
| `SoftRF-nrf52-s140v7.uf2` | S140 7.3.0 | Manual USB copy |
| `SoftRF-nrf52-s140v7.zip` | S140 7.3.0 | [Web flasher](https://skysignals.app/mysoftrf/flasher.html), update page and Bluetooth (OTA) updates |
| `SoftRF-nrf52-s140v6.uf2` | S140 6.1.1 | Manual USB copy |
| `SoftRF-nrf52-s140v6.zip` | S140 6.1.1 | Web flasher and update page |
| `SoftRF.ino.zip` | S140 6.1.1 | Same file as `SoftRF-nrf52-s140v6.zip`, kept for older Configurator and SkySignal versions |

One build per SoftDevice runs on all supported nRF52 boards (T1000-E, MeshTracker X1, T-Echo, ThinkNode M3). The `.zip` files are the DFU packages from PlatformIO, not zipped UF2s.

```
gh release create VB09-01 --title VB09-01 --notes-file notes.md   SoftRF-nrf52-s140v7.uf2 SoftRF-nrf52-s140v7.zip   SoftRF-nrf52-s140v6.uf2 SoftRF-nrf52-s140v6.zip SoftRF.ino.zip
```

Publishing the release runs `.github/workflows/release-binaries.yml`, which copies the assets into `Binaries/` and updates `Binaries/version.json`. Check that the run succeeded and that a new commit appeared on `main`.
