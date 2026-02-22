import os
import time
import subprocess
import bluetooth
from dotenv import load_dotenv
from bridge import Bridge

load_dotenv()

# Fake Bridge for testing — replace with Bridge() when deploying
#class FakeBoard:
#    def set(self, key, val): print(f"[Bridge] {key} = {val}")
#board = FakeBoard()
#board = Bridge()

MY_PHONE_MAC = os.getenv("PHONE_MAC", "14:E0:1D:E7:A2:C5")  # Set in .env file (not committed to git)

def get_rssi(mac):
    """Use hcitool to get signal strength of a nearby BT device."""
    try:
        result = subprocess.run(
            ["hcitool", "rssi", mac],
            capture_output=True, text=True, timeout=5
        )
        # Output: "RSSI return value: -55"
        for part in result.stdout.split():
            try:
                val = int(part)
                return val
            except ValueError:
                continue
    except Exception:
        pass
    return None

def scan_for_owner():
    while True:
        # Scan for classic BT devices
        nearby = bluetooth.discover_devices(duration=2, flush_cache=True)
        found = MY_PHONE_MAC.upper() in [d.upper() for d in nearby]

        if found:
            rssi = get_rssi(MY_PHONE_MAC)
            print(f"Phone found — RSSI: {rssi} dBm")
            # If RSSI available use it, otherwise treat presence as at-desk
            if rssi is None or rssi > -5:
                Bridge.notify("mode", 0)  # WORK: you are at desk with phone
                print("→ WORK mode")
            else:
                Bridge.notify("mode", 1)  # Too far despite being visible
                print("→ SENTRY_BT mode (weak signal)")
        else:
            Bridge.notify("mode", 1)  # SENTRY_BT: you left WITH your phone
            print("Phone not found — SENTRY_BT mode")

        time.sleep(1)

if __name__ == "__main__":
    scan_for_owner()

App.run(user_loop=loop)
