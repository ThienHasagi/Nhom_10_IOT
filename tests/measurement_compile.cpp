#include "measurement.h"

static_assert(mq3Index(0) == 0, "No negative index");
static_assert(mq3Index(1500) == 0, "Baseline");
static_assert(mq3Index(1818) == 50, "Integer boundary");
static_assert(mq3Index(1819) == 51, "First default alarm sample");
static_assert(mq3Index(4095) == 415, "Maximum 12-bit ADC");
static_assert(!alarmState(false, 50, 50), "Strict threshold");
static_assert(alarmState(false, 51, 50), "Alarm starts above threshold");
static_assert(alarmState(true, 49, 50), "Hysteresis prevents flicker");
static_assert(!alarmState(true, 45, 50), "Alarm clears at threshold minus five");
static_assert(!alarmState(true, 0, 0), "Zero threshold can clear");
