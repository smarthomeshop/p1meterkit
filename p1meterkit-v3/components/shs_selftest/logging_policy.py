"""Resolve defaults after package merging, including Device Builder overrides."""

# ESPHome rejects fixed YAML tag levels above a customer's compile-time level.
# Keep the general logger silent and enable only reviewed hardware diagnostics.
_INFO_OR_HIGHER = ("INFO", "DEBUG", "VERBOSE", "VERY_VERBOSE")


def logging_policy(log):
    level = log["level"]
    overrides = log.get("logs", {})
    defaults = {}
    if log.get("runtime_tag_levels") and level != "NONE":
        for tag in ("hdc1080", "i2c", "uart"):
            if tag not in overrides:
                defaults[tag] = "ERROR" if level == "ERROR" else "WARN"
        if level in _INFO_OR_HIGHER and "shs_test" not in overrides:
            defaults["shs_test"] = "INFO"

    effective = {**defaults, **overrides}.get("shs_test", log.get("initial_level", level))
    available = (
        log["hardware_uart"] == "UART0"
        and log["baud_rate"] == 115200
        and log["tx_buffer_size"] >= 512
        and level in _INFO_OR_HIGHER
        and effective in _INFO_OR_HIGHER
    )
    if not available:
        defaults.pop("shs_test", None)
    return defaults, available
