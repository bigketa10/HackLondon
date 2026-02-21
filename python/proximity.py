import os
import time
from bluetooth import ble # Standard on Uno Q Linux
from arduino_bridge import Bridge
from dotenv import load_dotenv

load_dotenv()

board = Bridge()
MY_PHONE_MAC = os.getenv("PHONE_MAC")  # Set in .env file (not committed to git)

def scan_for_owner():
    while True:
        devices = ble.discover(duration=2)
        found = False
        for d in devices:
            if d.address == MY_PHONE_MAC:
                # Stronger than -75dB means you are at the desk
                if d.rssi > -75: 
                    found = True
                    break
        
        board.set("mode", 0 if found else 1)
        time.sleep(1)

if __name__ == "__main__":
    scan_for_owner()