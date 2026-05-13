# Arduino Fingerprint Data Extractor

This project allows you to capture and export raw fingerprint images and templates from an Adafruit-compatible fingerprint sensor to your computer. It bypasses the sensor's internal storage to let you analyze the raw biometric data on your PC.

## 🚀 Project Overview

The system consists of:
- **Arduino Firmware**: Acts as a transparent bridge between the fingerprint sensor (UART) and the computer (USB Serial).
- **Python Scripts**: Handle the communication, data collection, and conversion of raw sensor bytes into viewable PNG images.

## 🛠 Hardware Setup

### Connections
| Sensor Pin | Arduino Pin | Note |
|------------|-------------|------|
| VCC        | 5V / 3.3V   | Power |
| GND        | GND         | Ground |
| TX         | Digital 2    | SoftwareSerial RX |
| RX         | Digital 3    | SoftwareSerial TX |

### Dependencies
- **Arduino**: `Adafruit Fingerprint Sensor Library`
- **Python**: `pyserial`, `Pillow` (PIL)

## 💻 Software Usage

### 1. Flash the Arduino
Upload `fingerprint.ino` to your Arduino board. Once uploaded, the board will wait for commands from the Python scripts.

### 2. Capture Data

There are two main ways to capture data:

#### A. Batch Capture (Recommended)
Use `fingerprint-batch.py` to capture multiple fingers in one session.
```bash
python fingerprint-batch.py
```
This script will:
1. Ask how many fingers you want to capture.
2. For each finger, create a folder (e.g., `finger_1/`).
3. Save the fingerprint template as `template.bin`.
4. Save the visual image as `view.png`.

#### B. Single Capture
Use `fingerprint.py` for quick, individual tests of templates or images.
```bash
python fingerprint.py
```

### 3. Convert Raw Images
If you have `.raw` files (captured via `fingerprint.py`) and want to see them as images:
```bash
python raw-convert.py
```
This script finds the latest `.raw` file and converts it to a `.png` by stripping sensor packet headers and inverting the colors.

## 📂 Project Structure
- `fingerprint.ino`: Arduino bridge firmware.
- `fingerprint-batch.py`: Main tool for structured multi-finger data collection.
- `fingerprint.py`: Basic utility for single-shot captures.
- `raw-convert.py`: Utility to convert raw byte streams to PNG images.
- `finger_X/`: Folders containing the extracted `template.bin` and `view.png`.

## ⚠️ Technical Notes
- **Baud Rates**: The Arduino communicates with the PC at `115200` and with the sensor at `57600`.
- **Image Processing**: The sensor sends data in 139-byte packets. The scripts strip the 9-byte headers and 2-byte checksums to extract the raw 128x288 pixel grid.
