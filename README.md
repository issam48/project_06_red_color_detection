# Project 6: Red Color Detection with Fan Control

## Description
Detects red color in webcam feed using OpenCV HSV color thresholding and controls a DC fan on Arduino.

## Hardware Setup
- Arduino Uno/Nano
- DC Fan (5V or 12V)
- Transistor (2N2222 or similar) on pin 6
- Diode (1N4007) for protection (reverse polarity)
- Resistor (1kΩ) for transistor base
- USB cable for Arduino
- Webcam

## Software Setup
1. Install dependencies: `pip install opencv-python pyserial numpy`
2. Upload `arduino_code.ino` to your Arduino
3. Update `ARDUINO_PORT` in `main.py`
4. Run: `python main.py`

## How It Works
- Converts webcam frame to HSV color space
- Creates mask for red color (handles red wrapping around 180°)
- Calculates red pixel area
- Significant red detected → sends '1' → Fan ON
- No red → sends '0' → Fan OFF

## Adjusting Sensitivity
- Modify `MIN_RED_AREA` in `main.py` to change detection threshold
- Adjust HSV ranges (`LOWER_RED1`, `UPPER_RED1`, etc.) for different shades of red

## Fan Circuit
```
Arduino Pin 6 → 1kΩ Resistor → Transistor Base
Transistor Emitter → GND
Transistor Collector → Fan Negative
Fan Positive → VCC (5V or 12V)
Diode across fan (cathode to positive, anode to negative)
```

## Notes
- Ensure good lighting for accurate color detection
- Red color detection works best with solid red objects
- Adjust HSV values based on your lighting conditions

