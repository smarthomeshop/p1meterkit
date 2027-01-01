#include <cassert>
#include <cstdio>
#include <string>
#include <optional>
#include <array>
#include <functional>
#include "p1_check.h"
#include <dsmr_parser/packet_accumulator.h>
#include <dsmr_parser/fields.h>
using namespace dsmr_parser;
using namespace dsmr_parser::fields;
using esphome::shs_selftest::P1Check;
#include "filters.inc"

static std::string packet(const std::string &lines) {
  std::string text = "/SHS5SIM\r\n\r\n" + lines + "!";
  unsigned crc = 0;
  for (unsigned char b : text) {
    crc ^= b;
    for (int bit=0;bit<8;++bit) crc = (crc&1)? (crc>>1)^0xA001 : crc>>1;
  }
  char out[8];
  std::snprintf(out,sizeof(out),"%04X\r\n",crc);
  return text+out;
}
static bool parse(P1Check &check, const std::string &packet, unsigned tick, bool be, bool *gas_ok=nullptr) {
  std::array<uint8_t,4096> buf{};
  PacketAccumulator acc(buf,false); // match the production CRC configuration
  for (uint8_t b:packet) check.receive(b,tick);
  for (uint8_t b:packet) {
    auto t=acc.process_byte(b);
    if (!t) continue;
    ParsedData<identification,p1_version,p1_version_be,power_delivered,gas_delivered,gas_delivered_be> data;
    if (!DsmrParser::parse(data,*t)) return false;
    if (data.power_delivered_present) check.power(data.power_delivered,tick);
    if (gas_ok) {
      assert(be ? data.gas_delivered_be_present : data.gas_delivered_present);
      *gas_ok=be?bool(filter_be(data.gas_delivered_be)):bool(filter_nl(data.gas_delivered));
    }
    return true;
  }
  return false;
}
int main() {
  P1Check check;
  for (bool be:{false,true}) {
    const std::string country=be?"0-0:96.1.4(50217)\r\n":"1-3:0.2.8(50)\r\n";
    const std::string kw="1-0:1.7.0(00.000*kW)\r\n";
    const std::string gas=be?"0-1:24.2.3":"0-1:24.2.1";
    auto gas_sample=[&](std::string volume) {
      return packet(country+kw+gas+"(270101120000W)("+volume+"*m3)\r\n");
    };
    bool published=false;
    const auto good=gas_sample("06650.000"),zero=gas_sample("00000.000");
    assert(DsmrUnencryptedTelegram::from_bytes(good,true));
    check.begin();
    assert(parse(check,zero,1,be,&published) && published && check.passed());
    check.begin();
    assert(parse(check,good,2,be,&published) && published && check.passed());
    reboot(); // independent flags reloaded from simulated persistent storage
    for(int i=0;i<5;++i) {
      check.begin();assert(!check.passed());
      assert(parse(check,zero,10+i,be,&published) && !published && check.passed());
    }
    assert(parse(check,gas_sample("06650.123"),20,be,&published) && published);
    assert(parse(check,gas_sample("00001.234"),21,be,&published) && published);
    auto filter=be?filter_be:filter_nl;
    assert(!filter(-1) && !filter(NAN) && !filter(INFINITY));
    std::string bad=good;
    bad[bad.size()-3]=bad[bad.size()-3]=='F'?'0':'F';
    assert(!DsmrUnencryptedTelegram::from_bytes(bad,true));
    check.begin();
    assert(parse(check,bad,30,be) && check.bad_crc() && !check.passed());
    assert(parse(check,good,31,be) && !check.bad_crc() && check.passed());
    check.begin();
    assert(!parse(check,gas_sample("garbage"),32,be) && !check.passed());
    check.begin();
    assert(!parse(check,packet(country+kw+kw),33,be) && !check.passed());
    check.begin();
    assert(!parse(check,packet(country+"1-0:1.7.0(NaN*kW)\r\n"),34,be) && !check.passed());
    check.begin();
    assert(!parse(check,good.substr(0,good.size()-2),35,be) && !check.passed());
    check.begin();
    assert(parse(check,good.substr(0,good.size()-6)+"\r\n",36,be) && !check.passed() && !check.bad_crc());
    check.begin();
    assert(parse(check,packet(country),37,be) && !check.passed());
    check.power(1,38);assert(!check.passed());
    check.begin();
    assert(parse(check,bad+good,39,be) && !check.passed());
    check.begin();
    assert(!parse(check,packet(country+std::string(4100,'X')+"\r\n"),40,be) && !check.passed());
    check.finish();assert(parse(check,good,41,be) && !check.passed());
  }
  assert(syncs==2 && saved_nl && saved_be);
}
