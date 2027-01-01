"""One console reader for customer diagnostics and optional Improv Serial."""
import logging

import esphome.codegen as cg
import esphome.config_validation as cv
import esphome.final_validate as fv
from esphome import automation
from esphome.components import logger, uart
from esphome.const import CONF_ID
from esphome.core import CORE

from .logging_policy import logging_policy

_LOGGER = logging.getLogger(__name__)

DEPENDENCIES = ["logger"]
AUTO_LOAD = ["uart"]

ns = cg.esphome_ns.namespace("shs_selftest")
SelfTestConsole = ns.class_("SelfTestConsole", cg.Component, uart.UARTComponent)
CONFIG_SCHEMA = cv.Schema({
    cv.GenerateID(): cv.declare_id(SelfTestConsole),
    cv.Required("on_request"): automation.validate_automation(single=True),
}).extend(cv.COMPONENT_SCHEMA)


def validate(config):
    full = fv.full_config.get()
    if "shs_test_serial" in full:
        raise cv.Invalid("Only one console reader may be configured")


FINAL_VALIDATE_SCHEMA = validate


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    # Observe UART bytes only. No debug sequence, extra reader or raw logging.
    cg.add_define("USE_UART_DEBUGGER")
    log = CORE.config["logger"]
    defaults, available = logging_policy(log)
    if defaults:
        instance = await cg.get_variable(log[CONF_ID])
        for tag, level in defaults.items():
            cg.add(instance.set_log_level(tag, logger.LOG_LEVELS[level]))
    if not available:
        # Keep the component registered for the YAML's P1 helpers. Leave
        # Improv on its own transport and do not install a second reader.
        _LOGGER.warning("P1MeterKit USB self-test disabled by custom logger settings")
        return

    cg.add_define("USE_SHS_V3_USB_TEST")
    logger.request_console(384)
    if "improv_serial" in CORE.config:
        serial = CORE.config["improv_serial"]
        if "uart_id" not in serial:
            improv = await cg.get_variable(serial[CONF_ID])
            cg.add_define("USE_IMPROV_SERIAL_UART")
            cg.add(improv.set_uart(var))
            cg.add(var.set_forward_improv(True))
    await automation.build_automation(var.get_request_trigger(), [], config["on_request"])
