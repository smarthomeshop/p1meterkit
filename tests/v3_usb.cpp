#include "request_parser.h"
#include <cassert>
#include <string>

int main() {
  using namespace esphome::shs_selftest;
  RequestParser p;
  bool busy = false;
  int starts = 0;
  unsigned now = 0;
  std::string forwarded;
  auto send = [&](const std::string &data) {
    for (unsigned char c : data) p.feed(c, now++,
        [&]() { if (busy) return false; ++starts; busy = true; return true; },
        [&](const uint8_t *bytes, size_t n) { forwarded.append(reinterpret_cast<const char *>(bytes), n); });
  };
  const std::string start = "SHS_TEST/1 start ";
  const std::string a = start + "0123456789abcdef0123456789abcdef\n";
  const std::string b = start + std::string(32,'b') + "\n";
  send(start+"p1meterkit-v3\n"+start+"p1meterkit-v3-cloud\n");
  send(start+std::string(31,'0')+"\n"+start+std::string(33,'a')+"\n");
  send(start+std::string(32,'A')+"\n"+start+std::string(32,'g')+"\n");
  send("garbage"+a+"SHS_TEST/1 capabilities discover-1\n"+start+std::string(400,'1')+"\n");
  assert(starts==0);
  std::string payload = "secret\n" + a + b;
  std::string frame = "IMPROV\x01\x03";
  frame += static_cast<char>(payload.size());
  frame += payload;
  unsigned sum = 0;
  for (unsigned char byte:frame) sum += byte;
  frame += static_cast<char>(sum);
  send(frame.substr(0,12));
  now += 3000;
  send(frame.substr(12));
  assert(starts==0 && forwarded==frame);
  send(a.substr(0,18)); assert(!starts); send(a.substr(18));
  send(a);send(b); assert(starts==1);
  busy=false;send(a);assert(starts==1);
  send(b);assert(starts==2);busy=false;send(a+b);assert(starts==2);
  send(start+std::string(32,'1')+"\n");assert(starts==3);
}
