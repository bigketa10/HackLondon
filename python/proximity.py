import os
import time
from bluetooth import ble  # Standard on Uno Q Linux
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
        devices = ble.discover(duration=2)
        found = False
        for d in devices:
            if d.address == MY_PHONE_MAC:
                print(f"Phone seen — RSSI: {d.rssi} dBm")
                # Stronger than -75dBm means phone (and you) are at the desk
                if d.rssi > -75:
                    found = True
                    break

        if found:
            board.set("mode", 0)  # WORK: you are at desk with phone
            print(f"Phone found — WORK mode")
        else:
            board.set("mode", 1)  # SENTRY_BT: you left WITH your phone
            print(f"Phone not found — SENTRY_BT mode")
        time.sleep(1)

if __name__ == "__main__":
    scan_for_owner()