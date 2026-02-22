import os
import time
import bluetooth
# from arduino_bridge import Bridge
from dotenv import load_dotenv

load_dotenv()

# Fake Bridge for testing — replace with Bridge() when deploying
class FakeBoard:
    def set(self, key, val): print(f"[Bridge] {key} = {val}")
board = FakeBoard()
# board = Bridge()
MY_PHONE_MAC = os.getenv("PHONE_MAC")  # Set in .env file (not committed to git)

def scan_for_owner():
    while True:
        # Short duration = only detects strong (close) signals
        # Increase duration to extend range, decrease to shrink it
        nearby = bluetooth.discover_devices(duration=2, flush_cache=True)
        found = MY_PHONE_MAC.upper() in [d.upper() for d in nearby]

        if found:
            board.set("mode", 0)  # WORK: you are at desk with phone
            print("Phone found — WORK mode")
        else:
            board.set("mode", 1)  # SENTRY_BT: you left WITH your phone
            print("Phone not found — SENTRY_BT mode")

        time.sleep(1)

if __name__ == "_main_":
    scan_for_owner()
