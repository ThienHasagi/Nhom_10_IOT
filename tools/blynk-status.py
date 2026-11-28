"""Read cloud connection state without printing credentials."""
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[1]
config = (root / "include/secrets.h").read_text(encoding="utf-8")
match = re.search(r'^#define\s+BLYNK_AUTH_TOKEN\s+"([^"\r\n]+)"', config, re.M)
if not match:
    raise SystemExit("Missing Blynk token")
url = "https://blynk.cloud/external/api/isHardwareConnected?" + urllib.parse.urlencode({"token": match[1]})
try:
    with urllib.request.urlopen(url, timeout=15) as response:
        result = json.loads(response.read(4096))
        report = {"http_status": response.status, "server": urllib.parse.urlparse(response.url).hostname}
        if isinstance(result, bool):
            report["hardware_connected"] = result
        else:
            report["error"] = "Unexpected API response; credentials hidden"
except urllib.error.HTTPError as error:
    report = {"http_status": error.code, "error": "Cloud rejected request; credentials hidden"}
except Exception as error:
    report = {"error_type": type(error).__name__, "error": "Cloud request failed; credentials hidden"}
(root / "tools/blynk-status.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report))
