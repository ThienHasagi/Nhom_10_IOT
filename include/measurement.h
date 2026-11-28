#pragma once

// Legacy numeric mapping only. This is NOT a calibrated blood alcohol value.
constexpr int mq3Index(int adc) {
  return adc <= 1500 ? 0 : (adc - 1500) * 16 / 100;
}

constexpr bool alarmState(bool wasActive, int value, int threshold) {
  // Five index units of hysteresis; allow clearing at zero for small thresholds.
  return wasActive ? value > (threshold > 5 ? threshold - 5 : 0)
                   : value > threshold;
}
