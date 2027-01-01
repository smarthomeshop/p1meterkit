#pragma once
#include <cstddef>
#include <cstdint>
#include <cstring>

namespace esphome::shs_selftest {
// The installer retries one UUID (lowercase, without hyphens) every 600 ms.
// Parse whole lines only. Improv payloads may contain arbitrary text and LF.
class RequestParser {
 public:
  template<class Start, class Forward>
  void feed(uint8_t b, uint32_t now, Start start, Forward forward) {
    // Never reinterpret a slow Improv payload as a command after a pause.
    if (mode_ == LINE && uint32_t(now - last_ms_) > 1000) mode_ = DROP;
    last_ms_ = now;
    if (mode_ == IDLE) {
      if (b == '\n' || b == '\r') return;
      used_ = 0;
      mode_ = b == 'I' ? FRAME : b == 'S' ? LINE : DROP;
    }
    if (mode_ == FRAME) {
      frame_[used_++] = b;
      if (used_ <= 6 && b != "IMPROV"[used_-1]) {
        mode_ = b == '\n' ? IDLE : DROP;
      } else if (used_ >= 10 && used_ == 10U + frame_[8]) {
        forward(frame_, used_);
        mode_ = IDLE;
      }
      return;
    }
    if (mode_ == DROP) {
      if (b == '\n') mode_ = IDLE;
      return;
    }
    constexpr char prefix[] = "SHS_TEST/1 start ";
    constexpr size_t offset = sizeof(prefix)-1;
    if (b != '\n') {
      if (used_ >= offset+32) { mode_ = DROP; return; }
      frame_[used_++] = b;
      return;
    }
    mode_ = IDLE;
    if (used_ != offset+32 || std::memcmp(frame_, prefix, offset)) return;
    const auto *nonce = frame_ + offset;
    for (size_t i=0; i<32; ++i) {
      const auto c = nonce[i];
      if (!(('a'<=c && c<='f') || ('0'<=c && c<='9'))) return;
    }
    for (const auto &n : recent_) if (std::memcmp(n, nonce, 32) == 0) return;
    // Do not consume a new request while still serving the previous one.
    if (!start()) return;
    std::memcpy(recent_[next_], nonce, 32);
    next_ = (next_+1) % 4;
  }
 private:
  enum Mode : uint8_t { IDLE, LINE, FRAME, DROP } mode_{IDLE};
  uint32_t last_ms_{0};
  uint8_t frame_[265]{}, recent_[4][32]{};
  size_t used_{0}, next_{0};
};
}  // namespace esphome::shs_selftest
