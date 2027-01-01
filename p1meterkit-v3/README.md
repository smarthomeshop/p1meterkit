# P1MeterKit V3

Hardware version V3 is based on the **ESP32-C6**.

## Specifications

| Component | Details |
|-----------|---------|
| **MCU** | ESP32-C6 |
| **Connectivity** | WiFi with Improv BLE/Serial or local Thread |
| **P1 Interface** | DSMR v4/v5 compatible |
| **Sensors** | HDC1080 (Temp/Humidity) |
| **Status LED** | GPIO1 |
| **Green LED** | GPIO7 |
| **Flash** | 4MB |

## GPIO Pinout

| Function | GPIO |
|----------|------|
| Status LED | GPIO1 |
| Green LED | GPIO7 |
| I2C SDA | GPIO6 |
| I2C SCL | GPIO5 |
| DSMR RX | GPIO4 |
| DSMR Request | GPIO0 |

## Firmware Variants

| Variant | Description |
|---------|-------------|
| **p1meterkit.yaml** | Standard local WiFi firmware for the ESP32-C6 hardware revision |
| **p1meterkit-cloud.yaml** | WiFi firmware with SmartHomeShop cloud registration and telemetry sync |
| **p1meterkit-thread.yaml** | Local Home Assistant firmware over an existing Thread network |

## Installation via ESPHome Dashboard

```yaml
packages:
  p1meterkit: github://smarthomeshop/p1meterkit/p1meterkit-v3/p1meterkit.yaml@main
```

## USB diagnostics and Device Builder

Both WiFi packages require **ESPHome 2026.12.3 or later** for the shared
logger console. Keep the matching package URL when taking control. The local
package keeps local operation and the Cloud package keeps its registration.
Keep your own API key and OTA settings private. The Thread package does not
include this USB test or its logging policy.

The SmartHomeShop installer requests a test after flashing or when you select
the test over USB. A restart or OTA update does not trigger it. A pass for P1
requires a new power sample and a valid telegram checksum. An absent sample
or checksum gives a skip. The test listens to the existing reader without
requesting extra telegrams. A successful test does not verify gas consumption
or calibrate the meter.

### What appears in logs

V3 3.14 suppressed ordinary messages. In 3.15, the startup and general
runtime levels remain `NONE` on USB and in ESPHome log viewers, including
Home Assistant, Device Builder and the web interface. The self-test component
sets defaults after your configuration is merged. It enables warnings and
errors for `hdc1080`, `i2c` and `uart`, plus `shs_test` at `INFO` on a
compatible console. Explicit per-tag settings take precedence. The requested
test reports status, temperature and humidity. P1 results omit meter readings.
Cloud registration responses, tokens and device IDs stay out of these logs.
Existing entities such as Cloud Device ID remain available to their users.

To investigate USB provisioning after taking control, temporarily add this
override to your Device Builder YAML and rebuild. Remove it after diagnosis.

```yaml
logger:
  level: INFO
  initial_level: NONE
  boot_log_level: NONE
  logs:
    improv_serial: WARN
```

`level` is the maximum included at build time. `initial_level` controls the
general runtime threshold. Raising only `level` to `DEBUG` leaves other tags
silent. Keep both general runtime and boot logging off for troubleshooting.
Even global `WARN` can include invalid DSMR fields in error messages. Avoid
raw UART, sensor, HTTP, WiFi and Cloud traces. Share only the relevant,
reviewed lines and never send a raw capture of the shared Improv port.

### Using a custom logger

The V3 USB bridge uses `UART0` at 115200 baud. Keep `tx_buffer_size` at
512 bytes or larger, `runtime_tag_levels: true` and both the compiled and
effective `shs_test` levels at `INFO` or higher for the web test. These are
the package defaults. A lower level such as `WARN`, a muted test tag,
a smaller buffer or another port or speed disables the USB test. The build
reports this and leaves Improv on its configured transport. Skip the web
test in that case, as the installer may reset an unresponsive device.

To turn off serial logging entirely, keep the logger component and remove
the shared Improv Serial transport in the same local override. ESPHome
requires a nonzero baud rate for Improv on this console.

```yaml
logger:
  baud_rate: 0
improv_serial: !remove
```

This also disables USB setup through Improv and the web test. Bluetooth
onboarding, the native API and the OTA configuration remain available.
Restore both defaults to use USB provisioning and diagnostics again.

## Notes

- Initial onboarding is handled through captive portal, Improv BLE, or Improv Serial.
- HTTP OTA updates are exposed through the firmware update entity.
- Serial logging and Improv Serial use `UART0`, matching the ESP32-C6 USB-to-UART bridge used by the web flasher.
- The fallback access point uses the device name as SSID and password.
- The standard firmware is local-only; the separate cloud variant adds SmartHomeShop HTTP registration and telemetry sync.
- The Thread variant is local-only and requires the Active Dataset TLVs from an existing Thread network. It reads one DSMR telegram every 5 seconds to keep Thread traffic low.

## Thread Installation

Use the dedicated package in ESPHome and replace the dataset placeholder with
the Active Dataset TLVs from Home Assistant:

```yaml
substitutions:
  thread_dataset: "PASTE_YOUR_ACTIVE_DATASET_TLVS_HERE"

packages:
  remote_package:
    url: https://github.com/smarthomeshop/p1meterkit
    ref: main
    files: [p1meterkit-v3/p1meterkit-thread.yaml]
    refresh: 1d
```

The first installation must be done over USB. Thread firmware has no WiFi
fallback hotspot and no SmartHomeShop cloud connection.

## OTA Updates

Firmware updates are automatically made available via:
- `https://smarthomeshop.github.io/p1meterkit/p1meterkit-v3-manifest.json`
- `https://smarthomeshop.github.io/p1meterkit/p1meterkit-v3-cloud-manifest.json`
