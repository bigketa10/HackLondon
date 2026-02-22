import asyncio
import time
from bleak import BleakScanner
# from arduino_bridge import Bridge
from dotenv import load_dotenv

load_dotenv()

class FakeBoard:
    def set(self, key, val): 
        print(f"[Bridge] {key} = {val}")

board = FakeBoard()

# --- Put your custom Beacon name here ---
MY_PHONE_NAME = "SENTRY_KEY" 

async def scan_for_owner():
    print(f"Starting Sentry Mode. Looking for device named: '{MY_PHONE_NAME}'...")
    
    while True:
        try:
            # return_adv=True allows us to see the "local_name" broadcasted by the app
            devices = await BleakScanner.discover(timeout=3.0, return_adv=True)
            
            found = False
            for address, (device, adv_data) in devices.items():
                # Check both the device name and the advertisement data name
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

        await asyncio.sleep(1)

if __name__ == "__main__":
    try:
        asyncio.run(scan_for_owner())
    except KeyboardInterrupt:
        print("\nScanner stopped by user.")
