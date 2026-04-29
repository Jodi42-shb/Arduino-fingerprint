import serial
import time
import sys

PORT = '/dev/ttyUSB0'
BAUD = 115200

try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    time.sleep(2) # Wait for reset

    # Wait for READY signal
    while True:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if "READY" in line: break

    cmd = input("Enter 't' (Template) or 'i' (Image): ").strip()
    ser.write(cmd.encode())

    raw_data = bytearray()
    started = False

    print("Looking for finger...")
    while True:
        line = ser.readline()
        if b"PROMPT_PLACEMENT" in line:
            print(">>> SENSOR ACTIVE: Place your finger now!")
            continue
        if b"START_TEMPLATE" in line or b"START_IMAGE" in line:
            print("Receiving data (this may take a minute for images)...")
            started = True
            continue
        if b"END_TRANSFER" in line:
            break
        
        if started:
            raw_data.extend(line)
            # Progress indicator
            sys.stdout.write(f"\rReceived: {len(raw_data)} bytes")
            sys.stdout.flush()

    if len(raw_data) > 0:
        ext = "bin" if cmd == 't' else "raw"
        filename = f"capture_{int(time.time())}.{ext}"
        with open(filename, "wb") as f:
            f.write(raw_data)
        print(f"\n\n✅ SUCCESS: Saved to {filename}")
    else:
        print("\n\n❌ ERROR: No data received.")

except Exception as e:
    print(f"\nCRITICAL ERROR: {e}")
finally:
    ser.close()