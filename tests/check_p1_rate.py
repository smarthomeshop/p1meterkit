"""Run the actual shared rate lambda and both gas guards on a C++ host."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

import yaml


ROOT = Path(__file__).resolve().parents[1]
package = yaml.safe_load((ROOT / "packages/p1-rate.yaml").read_text())
select, = package["select"]
assert select["id"] == "p1_update_interval" and select["name"] == "P1 Update Interval"
assert select["initial_option"] == "1 s" and select["entity_category"] == "config"
assert select["options"] == ["1 s", "2 s", "5 s", "10 s", "30 s"]
assert select["optimistic"] is True and select["restore_value"] is True
assert package["dsmr"]["request_interval"] == "1s" and "interval" not in package
boot, = package["esphome"]["on_boot"]
assert boot["priority"] < select["setup_priority"] < 0
code = boot["then"][0]["lambda"]
ids = re.findall(r"id\((dsmr_\w+)\)", code)
assert len(ids) == len(set(ids)) == 38

guards = {}
for gen in (1, 2, 3):
    root = ROOT / f"p1meterkit-v{gen}"
    assert "!include ../packages/p1-rate.yaml" in (root / "wifi.yaml").read_text()
    base = yaml.safe_load((root / "base.yaml").read_text().replace("!lambda", ""))
    fields, = (s for s in base["sensor"] if s["platform"] == "dsmr")
    assert set(ids) == {s["id"] for s in fields.values() if isinstance(s, dict)}
    for region, name in (("nl", "gas_delivered"), ("be", "gas_delivered_be")):
        body = fields[name]["filters"][0]["lambda"]
        assert guards.setdefault(region, body) == body
    cloud = (root / "cloud.yaml").read_text()
    assert "get_raw_state" not in cloud and ".raw_state" not in cloud
    for name in ("power_delivered", "gas_delivered", "gas_delivered_be"):
        assert "id(" + fields[name]["id"] + ").state" in cloud
assert "request_interval: 5s" in (root / "thread.yaml").read_text()
assert "id(dsmr_electricity_currently_delivered).add_on_raw_state_callback" in (root / "selftest.yaml").read_text()

stub = r'''
#include <cassert>
#include <cmath>
#include <cstdint>
#include <optional>
using std::optional;
uint32_t now;
uint32_t millis() { return now; }
struct Flash {
  unsigned writes = 0;
  uint8_t value = 3;
  bool load(uint8_t *v) { *v = value; return true; }
  bool save(const uint8_t *v) { value = *v; ++writes; return true; }
} flash;
struct Preferences { unsigned syncs=0; void sync() { ++syncs; } } prefs;
auto *global_preferences = &prefs;
struct Choice {
  size_t index = 0;
  void (*notify)(size_t) = nullptr;
  optional<size_t> active_index() { return index; }
  void publish_state(size_t i) { index = i; if (notify) notify(i); }
  void add_on_state_callback(void (*cb)(size_t)) { notify = cb; }
  template<typename T> Flash &make_entity_preference(uint32_t, bool use_flash) {
    assert(use_flash); return flash;
  }
} p1_update_interval;
namespace sensor {
struct Filter { virtual optional<float> new_value(float) = 0; };
struct Sensor {
  Filter *filter = nullptr;
  float state = NAN;
  unsigned sent = 0;
  void add_filter(Filter *f) { assert(!filter); filter = f; }
  void input(optional<float> x) {
    if (!x) return;
    if (auto y = filter->new_value(*x)) { state = *y; ++sent; }
  }
};
}
struct Flag { bool value = false; void update() {} } nl, be;
auto *gas_seen_positive_nl = &nl, *gas_seen_positive_be = &be;
#define id(x) ((x)->value)
'''
for region, body in guards.items():
    stub += f"optional<float> guard_{region}(float x) {{\n{body}\n}}\n"
stub += "#undef id\n#define id(x) (&x)\n"
stub += "sensor::Sensor " + ", ".join(ids) + ";\nvoid setup() {\n" + code + "\n}\n"
stub += r'''
int main() {
  setup();
  auto &sel = p1_update_interval;
  auto &power = dsmr_electricity_currently_delivered;
  auto &voltage = dsmr_phase_voltage_l1;
  auto &gas_nl = dsmr_extra_device_delivered;
  auto &gas_be = dsmr_gas_delivered_be;
#ifdef USE_ESP8266
  assert(sel.index == 3 && prefs.syncs == 0);
  power.input(7); now=9999; power.input(8);
  assert(power.sent == 1 && power.state == 8);
  sel.publish_state(0); assert(prefs.syncs == 1);
#else
  assert(sel.index == 0);
#endif
  auto before = power.sent;
  for (auto tick : {0, 991, 1996, 3002, 13002}) { now = tick; power.input(1); }
  assert(power.sent == before + 5);
  for (size_t idx = 1; idx <= 4; ++idx) {
    sel.publish_state(idx);
    before = power.sent;
    const uint32_t period[] = {1000, 2000, 5000, 10000, 30000};
    now = UINT32_MAX-400;
    power.input(NAN); power.input(INFINITY);
    assert(power.sent == before && power.state == 1);
    power.input(2);
    ++now;
    const unsigned prior = voltage.sent;
    voltage.input(228);
    assert(voltage.sent == prior+1);
    sel.publish_state(idx);
    now += period[idx]-2;
    power.input(9); voltage.input(230);
    assert(power.sent == before+1 && power.state == 9);
    assert(voltage.sent == prior+1 && voltage.state == 230);
    ++now; power.input(1); voltage.input(231);
    assert(power.sent == before+2 && voltage.sent == prior+1);
    ++now; voltage.input(229);
    assert(voltage.sent == prior+2);
  }
  now=0;
  gas_nl.input(guard_nl(0)); gas_be.input(guard_be(0));
  assert(gas_nl.sent == 1 && gas_be.sent == 1);
  now=1000;
  gas_nl.input(guard_nl(6650)); gas_be.input(guard_be(42));
  assert(nl.value && be.value && gas_nl.state==6650 && gas_be.state==42);
  now=30000;
  gas_nl.input(guard_nl(0)); gas_be.input(guard_be(0));
  assert(gas_nl.state==6650 && gas_be.state==42 && gas_nl.sent==1 && gas_be.sent==1);
  gas_nl.input(guard_nl(6650.5f)); gas_be.input(guard_be(2));
  assert(gas_nl.sent==2 && gas_be.sent==2 && gas_be.state==2);
  sel.publish_state(0);
  assert(gas_nl.sent==2 && gas_be.sent==2);
  gas_nl.input(guard_nl(1)); assert(gas_nl.sent==3 && gas_nl.state==1);
}
'''
with tempfile.TemporaryDirectory() as work:
    src = Path(work) / "rate.cpp"
    src.write_text(stub)
    for name, flags in (("ESP32", []), ("ESP8266", ["-DUSE_ESP8266"])):
        exe = Path(work) / name
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++20", "-Wall", "-Wextra",
                        "-Werror", *flags, str(src), "-o", str(exe)], check=True)
        subprocess.run([str(exe)], check=True)
        print(name, "host simulation passed")
