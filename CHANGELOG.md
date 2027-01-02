# Changelog

All notable customer-facing firmware changes for P1MeterKit are tracked in this file.

This changelog starts on 2026-05-13. Earlier firmware versions existed before that date, but they were not tracked in a customer-facing changelog.

## [Unreleased]

- Add customer-facing changes here before the next release is published.

## [P1MeterKit V3 3.16] - 2027-01-02

- Choose **P1 Update Interval** in Home Assistant under Configuration. The default is 1 second. Choose 2, 5, 10 or 30 seconds to reduce updates for individual numeric P1 sensors. The device saves your choice across restarts.
- The reader waits at least one second between requests. Slower meters keep their own reporting pace. Longer intervals can hide brief power peaks.
- Cloud reporting and the existing gas reading safeguards keep working independently of this setting. The USB self-test checks fresh power readings even with a long interval.
- The separate Thread configuration keeps its five-second request interval.

## [P1MeterKit V2 2.15] - 2027-01-02

- Choose **P1 Update Interval** in Home Assistant under Configuration. The default is 1 second. Choose 2, 5, 10 or 30 seconds to reduce updates for individual numeric P1 sensors. The device saves your choice across restarts.
- The reader waits at least one second between requests. Slower meters keep their own reporting pace. Longer intervals can hide brief power peaks.
- Cloud reporting and the existing gas reading safeguards keep working independently of this setting.

## [P1MeterKit V1 1.11] - 2027-01-02

- Choose **P1 Update Interval** in Home Assistant under Configuration. The default is 1 second. Choose 2, 5, 10 or 30 seconds to reduce updates for individual numeric P1 sensors. The device saves your choice across restarts.
- The reader waits at least one second between requests. Slower meters keep their own reporting pace. Longer intervals can hide brief power peaks.
- Cloud reporting and the existing gas reading safeguards keep working independently of this setting.

## [P1MeterKit V3 3.15] - 2027-01-01

- Restore HDC1080, I²C and UART warnings in both WiFi variants. General logs remain quiet to keep meter fields and Cloud data private. The V3 README explains how to enable targeted USB setup warnings.
- Allow custom logger settings after taking control. If the console cannot carry the USB self-test, the test stays off and Improv keeps its configured transport. Rebuilding the WiFi packages requires ESPHome 2026.12.3 or later.

## [P1MeterKit V3 3.14] - 2027-01-01

- Includes the USB self-test in both the web installer and OTA firmware. The SmartHomeShop installer requests one test after flashing. You can run it again over USB without reinstalling. Normal restarts and OTA updates do not start a test.
- Checks for fresh temperature and humidity readings. Checks for a fresh P1 telegram with a valid checksum and a power reading. The test skips this check if the meter is silent or sends no checksum. Normal readings from older meters remain supported.

## [P1MeterKit V2 2.14] - 2026-12-29

- Set up a new or factory-reset device over Bluetooth, USB or the temporary open Wi-Fi network. The setup network closes after five minutes or when Wi-Fi connects. Use it only in a trusted location. A Wi-Fi outage no longer opens a hotspot on a configured device.
- The firmware selector starts on the installed variant, so a saved selection cannot redirect updates after a restart.
- Add stable configuration IDs for the P1 reader, I²C bus, hardware version and factory reset button.

## [P1MeterKit V1 1.10] - 2026-12-26

- Prevent a temporary zero gas reading from causing a false spike in Home Assistant. After a positive reading, the kit ignores zeros on that counter, including after a restart. Dutch and Belgian gas readings are tracked separately.
- A new counter can still start at zero. After a meter replacement, the first positive reading is accepted even if it is lower. This update does not correct existing consumption history.

## [P1MeterKit V2 2.13] - 2026-12-26

- Prevent a temporary zero gas reading from causing a false spike in Home Assistant. After a positive reading, the kit ignores zeros on that counter, including after a restart. Dutch and Belgian gas readings are tracked separately.
- A new counter can still start at zero. After a meter replacement, the first positive reading is accepted even if it is lower. This update does not correct existing consumption history.

## [P1MeterKit V3 3.13] - 2026-12-26

- Prevent a temporary zero gas reading from causing a false spike in Home Assistant. After a positive reading, the kit ignores zeros on that counter, including after a restart. Dutch and Belgian gas readings are tracked separately.
- A new counter can still start at zero. After a meter replacement, the first positive reading is accepted even if it is lower. This update does not correct existing consumption history.

## [P1MeterKit V2 2.12] - 2026-11-02


- P1MeterKit V2/V3: ignore damaged or empty DSMR Identification updates to prevent invalid text from interrupting the Home Assistant API connection. Preserve the last valid identification and existing entity. P1MeterKit V1 is not included in this change.



## [P1MeterKit V3 3.12] - 2026-11-02


- P1MeterKit V2/V3: ignore damaged or empty DSMR Identification updates to prevent invalid text from interrupting the Home Assistant API connection. Preserve the last valid identification and existing entity. P1MeterKit V1 is not included in this change.



## [P1MeterKit V1 1.9] - 2026-11-02


- Increase UART receive and DSMR telegram buffers to 4096 bytes so larger Belgian Fluvius P1 telegrams can be received.
- Support per-device native API encryption keys provisioned at runtime and retained across normal OTA updates. Existing YAML keys require a one-time migration; other native API clients need the provisioned key once encryption is active.


## [P1MeterKit V2 2.11] - 2026-11-02


- Increase UART receive and DSMR telegram buffers to 4096 bytes so larger Belgian Fluvius P1 telegrams can be received.
- Support per-device native API encryption keys provisioned at runtime and retained across normal OTA updates. Existing YAML keys require a one-time migration; other native API clients need the provisioned key once encryption is active.


## [P1MeterKit V3 3.11] - 2026-11-02


- Increase UART receive and DSMR telegram buffers to 4096 bytes so larger Belgian Fluvius P1 telegrams can be received.
- Support per-device native API encryption keys provisioned at runtime and retained across normal OTA updates. Existing YAML keys require a one-time migration; other native API clients need the provisioned key once encryption is active.


## [P1MeterKit V1 1.8] - 2026-10-17


- V1 cloud firmware no longer restarts every 15 minutes when Home Assistant is not connected.


## [P1MeterKit V1 1.7] - 2026-09-08


- Expanded P1MeterKit V1, V2, and V3 with the full DSMR meter diagnostics and metadata set used by WaterP1MeterKit.


## [P1MeterKit V2 2.10] - 2026-09-08


- Expanded P1MeterKit V1, V2, and V3 with the full DSMR meter diagnostics and metadata set used by WaterP1MeterKit.


## [P1MeterKit V3 3.10] - 2026-09-08


- Expanded P1MeterKit V1, V2, and V3 with the full DSMR meter diagnostics and metadata set used by WaterP1MeterKit.


## [P1MeterKit V1 1.6] - 2026-09-08


- Added support for Belgian gas readings and DSMR-connected digital water meters on P1MeterKit V1, V2, and V3.
- Reduced P1MeterKit V3 firmware size so dashboard imports with API encryption fit the available OTA partition.


## [P1MeterKit V2 2.9] - 2026-09-08


- Added support for Belgian gas readings and DSMR-connected digital water meters on P1MeterKit V1, V2, and V3.
- Reduced P1MeterKit V3 firmware size so dashboard imports with API encryption fit the available OTA partition.


## [P1MeterKit V3 3.9] - 2026-09-08


- Added support for Belgian gas readings and DSMR-connected digital water meters on P1MeterKit V1, V2, and V3.
- Reduced P1MeterKit V3 firmware size so dashboard imports with API encryption fit the available OTA partition.


## [P1MeterKit V3 3.8] - 2026-08-04


- Added guided post-install hardware checks for P1MeterKit V3 local and cloud
  firmware flashed through the SmartHomeShop website.
- Added an optional DSMR Reader package for forwarding raw P1 telegrams over the local network from P1MeterKit V1, V2, and V3 WiFi firmware.


## [P1MeterKit V2 2.8] - 2026-07-17


- Added a CPU temperature diagnostic sensor, also synced to SmartHomeShop Cloud, and updated the built-in web interface to version 3.



## [P1MeterKit V3 3.7] - 2026-07-17


- Added a CPU temperature diagnostic sensor, also synced to SmartHomeShop Cloud, and updated the built-in web interface to version 3.



## [P1MeterKit V2 2.7] - 2026-07-17


- Fixed cloud firmware restarting every 15 minutes when Home Assistant is not connected: the no-client reboot of the native API is now disabled on cloud firmware, so cloud-only setups run uninterrupted.



## [P1MeterKit V3 3.6] - 2026-07-17


- Fixed cloud firmware restarting every 15 minutes when Home Assistant is not connected: the no-client reboot of the native API is now disabled on cloud firmware, so cloud-only setups run uninterrupted.



## [P1MeterKit V3 3.5] - 2026-07-11


- Added the P1MeterKit V3 Thread package, matching the WaterMeterKit Thread workflow. It connects locally to an existing Thread network, uses Home Assistant over IPv6, and reads DSMR data every 5 seconds to limit Thread traffic.


## [P1MeterKit V2 2.6] - 2026-07-07


- Added the branded SmartHomeShop setup portal to P1MeterKit V2 and V3 WiFi and cloud firmware: connecting to the fallback hotspot now opens a SmartHomeShop setup page to pick your WiFi network, choose the local or SmartHomeShop App firmware variant, and see clear next steps for Home Assistant or the app.
- Added a Firmware Variant selector to P1MeterKit V2 and V3 so the built-in updater can switch between the local and SmartHomeShop App (cloud) firmware manifests.
- Added the P1MeterKit V3 Thread package, matching the WaterMeterKit Thread workflow. It connects locally to an existing Thread network, uses Home Assistant over IPv6, and reads DSMR data every 5 seconds to limit Thread traffic.


## [P1MeterKit V3 3.4] - 2026-07-07


- Added the branded SmartHomeShop setup portal to P1MeterKit V2 and V3 WiFi and cloud firmware: connecting to the fallback hotspot now opens a SmartHomeShop setup page to pick your WiFi network, choose the local or SmartHomeShop App firmware variant, and see clear next steps for Home Assistant or the app.
- Added a Firmware Variant selector to P1MeterKit V2 and V3 so the built-in updater can switch between the local and SmartHomeShop App (cloud) firmware manifests.


## [P1MeterKit V1 1.5] - 2026-06-11


- Cloud firmware variants are now published for P1MeterKit V1, V2, and V3 with SmartHomeShop HTTP cloud registration and telemetry sync.
- GitHub Actions now builds and publishes separate cloud binaries and Web Tools manifests for V1, V2, and V3.
- P1MeterKit V2 keeps a legacy MQTT cloud package filename online for existing imports, while using the HTTP cloud telemetry module.
- P1MeterKit V3 now has a cloud firmware option in addition to the local-only WiFi firmware.


## [P1MeterKit V2 2.5] - 2026-06-11


- Cloud firmware variants are now published for P1MeterKit V1, V2, and V3 with SmartHomeShop HTTP cloud registration and telemetry sync.
- GitHub Actions now builds and publishes separate cloud binaries and Web Tools manifests for V1, V2, and V3.
- P1MeterKit V2 keeps a legacy MQTT cloud package filename online for existing imports, while using the HTTP cloud telemetry module.
- P1MeterKit V3 now has a cloud firmware option in addition to the local-only WiFi firmware.


## [P1MeterKit V3 3.3] - 2026-06-11


- Cloud firmware variants are now published for P1MeterKit V1, V2, and V3 with SmartHomeShop HTTP cloud registration and telemetry sync.
- GitHub Actions now builds and publishes separate cloud binaries and Web Tools manifests for V1, V2, and V3.
- P1MeterKit V2 keeps a legacy MQTT cloud package filename online for existing imports, while using the HTTP cloud telemetry module.
- P1MeterKit V3 now has a cloud firmware option in addition to the local-only WiFi firmware.


## [P1MeterKit V1 1.4] - 2026-06-01


- P1MeterKit V1 now enables 115200 baud serial live logging and Improv Serial WiFi provisioning over USB.
- P1MeterKit V2 now routes serial live logging over `UART0`, matching the USB-UART provisioning path used by the web flasher.
- P1MeterKit V2 now uses the device name as both fallback hotspot SSID and password.
- P1MeterKit V1 and V2 now expose DSMR current average demand and WiFi MAC diagnostics.
- P1MeterKit V1 and V2 now keep their hardware pinout in substitutions, matching the V3 configuration structure without changing the actual pins.


## [P1MeterKit V2 2.4] - 2026-06-01


- P1MeterKit V1 now enables 115200 baud serial live logging and Improv Serial WiFi provisioning over USB.
- P1MeterKit V2 now routes serial live logging over `UART0`, matching the USB-UART provisioning path used by the web flasher.
- P1MeterKit V2 now uses the device name as both fallback hotspot SSID and password.
- P1MeterKit V1 and V2 now expose DSMR current average demand and WiFi MAC diagnostics.
- P1MeterKit V1 and V2 now keep their hardware pinout in substitutions, matching the V3 configuration structure without changing the actual pins.


## [P1MeterKit V3 3.2] - 2026-05-13


- P1MeterKit V3 now routes serial logging and Improv Serial over `UART0`, matching the WaterMeterKit ESP32-C6 provisioning setup used by the web flasher.
- P1MeterKit V3 now uses the device name as both fallback hotspot SSID and password.
- P1MeterKit V3 has been simplified to a single WiFi-only configuration file, matching the WaterMeterKit V3 package layout.


## [P1MeterKit V3 3.1] - 2026-05-13


- Initial P1MeterKit V3 firmware track has been added for the ESP32-C6 hardware revision.
- P1MeterKit V3 now includes local DSMR reading, HDC1080 temperature/humidity sensing, Improv BLE, Improv Serial, and HTTP OTA update support.
- P1MeterKit V3 uses the ESP32-C6 pinout from the validated local test build: status LED GPIO1, green LED GPIO7, I2C GPIO6/GPIO5, DSMR RX GPIO4, and DSMR request GPIO0.
- P1MeterKit V3 is published as a local-only firmware without SmartHomeShop cloud registration, MQTT telemetry, or cloud reset controls.
- Firmware publishing now matches the shared SmartHomeShop release flow with changelog validation, automatic version tags, gh-pages manifests, and GitHub Releases.


## [P1MeterKit V2 2.3] - 2026-05-13

### Added

- Customer-facing version history now lives in this repository.
- GitHub Releases will now be published for future firmware versions.

## [P1MeterKit V1 1.3] - 2026-05-13

### Added

- Customer-facing version history now lives in this repository.
- GitHub Releases will now be published for future firmware versions.
