#pragma once
#include <cmath>
#include <cstdint>

namespace esphome::shs_selftest {
// Observe bytes already read by ESPHome. No second UART reader and no raw
// telegram storage. Only qualify fresh power callbacks following a valid CRC.
// The regular DSMR reader keeps its existing policy for older meters.
class P1Check {
 public:
  void begin() { *this = P1Check{}; active_ = true; }
  void finish() { active_ = false; }
  bool passed() const { return passed_; }
  bool bad_crc() const { return bad_crc_ && !passed_; }
  void power(float value, uint32_t tick) {
    if (active_ && checked_ && !ambiguous_ && footer_tick_ == tick && std::isfinite(value) && value >= 0) passed_ = true;
    checked_ = false;
  }
  void receive(uint8_t byte, uint32_t tick) {
    if (!active_ || passed_) return;
    if (byte == '/') {
      // ESPHome observes a whole UART chunk before parsing it. Never match
      // the power of frame A to the CRC of frame B from the same loop.
      ambiguous_ = ended_ && footer_tick_ == tick;
      state_ = BODY;
      size_ = crc_ = supplied_ = digits_ = 0;
      checked_ = false;
    }
    if (state_ == IDLE) return;
    if (++size_ > 4096) { state_ = IDLE; return; }
    if (state_ == BODY) {
      crc_ ^= byte;
      for (uint8_t bit=0; bit<8; ++bit)
        crc_ = (crc_ >> 1) ^ ((crc_ & 1) ? 0xA001 : 0);
      if (byte == '!') state_ = FOOTER;
      return;
    }
    if (state_ == LF) {
      state_ = IDLE;
      ended_ = true;
      footer_tick_ = tick;
      if (byte != '\n' || digits_ == 0) return;
      checked_ = digits_ == 4 && supplied_ == crc_;
      if (!checked_) bad_crc_ = true;
      return;
    }
    if (byte == '\r') { state_ = LF; return; }
    if (byte == '\n') { state_ = IDLE; return; }
    if (digits_ >= 4) { digits_ = 5; return; }
    const auto c = byte | 32;
    if ('0' <= byte && byte <= '9') supplied_ = (supplied_ << 4) | (byte-'0');
    else if ('a' <= c && c <= 'f') supplied_ = (supplied_ << 4) | (c-'a'+10);
    else { digits_ = 5; return; }
    ++digits_;
  }
 private:
  enum : uint8_t { IDLE, BODY, FOOTER, LF } state_{IDLE};
  bool active_{false}, checked_{false}, passed_{false}, bad_crc_{false};
  bool ended_{false}, ambiguous_{false};
  uint32_t footer_tick_{0};
  uint16_t size_{0}, crc_{0}, supplied_{0};
  uint8_t digits_{0};
};
}  // namespace esphome::shs_selftest
