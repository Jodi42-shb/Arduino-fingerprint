import serial
import time
import os
import sys
from PIL import Image

PORT = '/dev/ttyUSB0'
BAUD = 115200

def convert_and_save(raw_data, output_path):
    # The first 12 bytes of 'image_data' are the sensor's ACK packet. Strip them.
    actual_pixels = raw_data[12:]
    
    pixel_data = bytearray()
    # Extract 128-byte pixel chunks from 139-byte sensor packets
    for i in range(0, len(actual_pixels), 139):
        chunk = actual_pixels[i+9 : i+137] 
        pixel_data.extend(chunk)

    if len(pixel_data) >= 36864:
        img = Image.frombytes('L', (128, 288), bytes(pixel_data[:36864]))
        img = Image.eval(img, lambda x: 255 - x) # Invert colors
        img = img.resize((256, 288), Image.Resampling.LANCZOS) # Fix Aspect Ratio
        img.save(output_path)
        return True
    return False

try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    time.sleep(2)

    while True:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if "READY" in line: break

    num_fingers = int(input("How many fingers to capture? "))
    
    for f_idx in range(1, num_fingers + 1):
        input(f"\n[Finger {f_idx}/{num_fingers}] Press Enter, then place finger...")
        ser.write(b'b')
        
        folder = f"finger_{f_idx}"
        os.makedirs(folder, exist_ok=True)
        
        template_data = bytearray()
        image_data = bytearray()
        mode = None

        while True:
            line = ser.readline()
            if not line and mode: # Timeout check
                break
                
            if b"PROMPT_PLACEMENT" in line:
                print(">>> LED ON: Keep finger on sensor...")
            elif b"START_TEMPLATE" in line:
                mode = "T"
                print("Receiving Template...")
            elif b"START_IMAGE" in line:
                mode = "I"
                print("Receiving Image Data...")
            elif b"BATCH_DONE" in line:
                break
            elif mode == "T":
                template_data.extend(line)
            elif mode == "I":
                image_data.extend(line)
                sys.stdout.write(f"\rProgress: {len(image_data)} bytes")
                sys.stdout.flush()

        # Save files
        with open(f"{folder}/template.bin", "wb") as f:
            f.write(template_data[:534])
            
        if convert_and_save(image_data, f"{folder}/view.png"):
            print(f"\n✅ Finger {f_idx} Complete.")
        else:
            print(f"\n❌ Finger {f_idx} Failed (Got {len(image_data)} bytes).")

except Exception as e:
    print(f"\nError: {e}")
finally:
    ser.close()