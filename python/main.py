import asyncio
import threading
import time
from bleak import BleakScanner
from arduino.app_utils import App

# --- Configuration ---
MY_PHONE_NAME = "SENTRY_KEY"

class FakeBoard:
    def set(self, key, val): 
        print(f"[Bridge] {key} = {val}")

board = FakeBoard()

async def scan_task():
    """Background task that handles the Bluetooth scanning logic."""
    print(f"Starting Sentry Mode. Looking for: '{MY_PHONE_NAME}'...")
    while True:
        try:
            # Short timeout to keep the loop responsive
            devices = await BleakScanner.discover(timeout=3.0, return_adv=True)
            
            found = False
            for address, (device, adv_data) in devices.items():
                name = device.name or adv_data.local_name or ""
                if name == MY_PHONE_NAME:
                    found = True
                    break

            if found:
                board.set("mode", 0)  
                print(">>> Phone found — WORK mode")
            else:
                board.set("mode", 1)  
                print("--- Phone not found — SENTRY_BT mode")
                
        except Exception as e:
            print(f"Bluetooth Error: {e}")

        await asyncio.sleep(2)

def start_async_loop(loop):
    """Function to run the asyncio loop in a separate thread."""
    asyncio.set_event_loop(loop)
    loop.run_until_complete(scan_task())

# Create a new event loop for the background thread
new_loop = asyncio.new_event_loop()
t = threading.Thread(target=start_async_loop, args=(new_loop,), daemon=True)
t.start()

def loop():
    """This function is called repeatedly by the Arduino App framework."""
    # You can add other periodic logic here if needed
    # We use a small sleep so we don't hog the CPU
    time.sleep(1)

if __name__ == "__main__":
    print("Initializing App...")
    # This call is blocking and starts the Arduino App lifecycle
    App.run(user_loop=loop)
