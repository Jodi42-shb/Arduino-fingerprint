from PIL import Image
import os

def raw_to_png(raw_file):
    output_file = raw_file.replace(".raw", ".png")
    
    with open(raw_file, "rb") as f:
        data = f.read()

    # Extract 128-byte pixel chunks from 139-byte packets
    pixel_data = bytearray()
    for i in range(0, len(data), 139):
        # 9-byte header, 128-byte data, 2-byte checksum
        chunk = data[i+9 : i+137]
        pixel_data.extend(chunk)

    pixel_count = len(pixel_data)
    print(f"Extracted {pixel_count} pixels.")

    # Determine resolution based on pixel count
    if pixel_count >= 73728:
        size = (256, 288)
        pixels = pixel_data[:73728]
    elif pixel_count >= 36864:
        size = (128, 288)
        pixels = pixel_data[:36864]
    else:
        print(f"❌ Error: Incomplete data ({pixel_count} pixels). Expected at least 36864.")
        return

    # Create image
    img = Image.frombytes('L', size, bytes(pixels))
    
    # Invert colors (0x00 is often white on these sensors)
    img = Image.eval(img, lambda x: 255 - x)
    
    # If it's half-width, stretch it back to 256 for better viewing
    if size == (128, 288):
        img = img.resize((256, 288), Image.Resampling.LANCZOS)
        
    img.save(output_file)
    print(f"✅ SUCCESS: Converted to {output_file} ({size[0]}x{size[1]})")

# Automatically find the latest .raw file in the current directory
raw_files = [f for f in os.listdir('.') if f.endswith('.raw')]
if raw_files:
    latest_file = max(raw_files, key=os.path.getctime)
    raw_to_png(latest_file)
else:
    print("No .raw files found.")