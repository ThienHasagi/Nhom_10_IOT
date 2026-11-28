"""Capture redacted ESP32 Serial output; --reset explicitly pulses EN via RTS."""
import argparse
import re
import sys
import time
from pathlib import Path

import serial

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

parser = argparse.ArgumentParser()
parser.add_argument("--seconds", type=int, default=30)
parser.add_argument("--reset", action="store_true")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
config = (root / "include/secrets.h").read_text(encoding="utf-8")
secrets = re.findall(r'^#define\s+(?:BLYNK_AUTH_TOKEN|WIFI_PASSWORD)\s+"([^"\r\n]+)"', config, re.M)

def redact(text):
    for value in secrets:
        text = text.replace(value, "[REDACTED]")
    return re.sub(r"(?im)((?:auth[ _-]*token|password)\s*[:=]\s*)\S+", r"\1[REDACTED]", text)

port = serial.Serial(port=None, baudrate=115200, timeout=0.25, rtscts=False, dsrdtr=False)
port.dtr = False
port.rts = False
port.port = "COM5"
data = bytearray()
try:
    port.open()
    if args.reset:
        print("Resetting application via RTS to capture startup.", flush=True)
        port.rts = True
        time.sleep(0.15)
        port.rts = False
    start = time.monotonic()
    print(f"Observing COM5 at 115200 for {args.seconds} seconds.", flush=True)
    while time.monotonic() - start < args.seconds:
        chunk = port.read(min(max(port.in_waiting, 1), 4096))
        if chunk:
            data.extend(chunk)
finally:
    if port.is_open:
        port.close()
text = redact(data.decode("utf-8", errors="replace"))
(root / "tools/new-firmware-serial.txt").write_text(text, encoding="utf-8")
print(f"Closed COM5; received {len(data)} bytes.")
lines = text.replace("\r", "").splitlines()
if len(lines) > 100:
    print("Showing first 35 and last 40 lines; complete redacted log saved locally.")
    lines = lines[:35] + ["..."] + lines[-40:]
print("\n".join(lines))
