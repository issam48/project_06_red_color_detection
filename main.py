"""
Project 6: Red Color Detection using OpenCV
Detects red color in webcam feed and controls DC fan on Arduino

Requirements:
- opencv-python
- pyserial
- numpy
"""

import cv2
import numpy as np
import serial
import time

# Configuration
ARDUINO_PORT = 'COM8'  # Change this to your Arduino COM port
BAUD_RATE = 9600
CAMERA_INDEX = 0

# Red color detection parameters (HSV color space)
# Adjust these values based on your lighting and red object
LOWER_RED1 = np.array([0, 50, 50])      # Lower bound for red (hue 0-10)
UPPER_RED1 = np.array([10, 255, 255])  # Upper bound for red (hue 0-10)
LOWER_RED2 = np.array([170, 50, 50])   # Lower bound for red (hue 170-180)
UPPER_RED2 = np.array([180, 255, 255]) # Upper bound for red (hue 170-180)

# Minimum area of red pixels to trigger detection
MIN_RED_AREA = 5000  # Adjust based on your needs

# Initialize serial connection to Arduino
try:
    arduino = serial.Serial(ARDUINO_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    print(f"Connected to Arduino on {ARDUINO_PORT}")
except serial.SerialException as e:
    print(f"Error connecting to Arduino: {e}")
    exit(1)

# Initialize webcam
cap = cv2.VideoCapture(CAMERA_INDEX)

if not cap.isOpened():
    print("Error: Could not open webcam")
    exit(1)

print("Red Color Detection started! Press 'q' to quit.")
print(f"Minimum red area: {MIN_RED_AREA} pixels")

# Variables for state management
last_state = None

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Convert BGR to HSV color space
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Create mask for red color (red wraps around 180 in HSV)
    # Red appears in two ranges: 0-10 and 170-180
    mask1 = cv2.inRange(hsv, LOWER_RED1, UPPER_RED1)
    mask2 = cv2.inRange(hsv, LOWER_RED2, UPPER_RED2)
    
    # Combine both masks
    red_mask = cv2.bitwise_or(mask1, mask2)
    
    # Apply morphological operations to reduce noise
    kernel = np.ones((5, 5), np.uint8)
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel)
    
    # Find contours of red regions
    contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    red_detected = False
    total_red_area = 0
    
    # Check if red area is significant
    for contour in contours:
        area = cv2.contourArea(contour)
        total_red_area += area
        
        if area > MIN_RED_AREA:
            red_detected = True
            
            # Draw bounding rectangle around red object
            x, y, w, h = cv2.boundingRect(contour)
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
            cv2.putText(frame, "RED DETECTED!", (x, y-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    
    # Send command to Arduino
    if red_detected:
        if last_state != '1':
            arduino.write(b'1')
            last_state = '1'
            print(f"Red color detected! Area: {total_red_area:.0f} - Fan ON")
    else:
        if last_state != '0':
            arduino.write(b'0')
            last_state = '0'
            if total_red_area > 0:
                print(f"No significant red - Area: {total_red_area:.0f} - Fan OFF")
            else:
                print("No red color - Fan OFF")
    
    # Display status on frame
    status_text = "RED DETECTED - FAN ON" if red_detected else "NO RED - FAN OFF"
    status_color = (0, 0, 255) if red_detected else (0, 255, 0)
    cv2.putText(frame, status_text, (10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
    
    if total_red_area > 0:
        cv2.putText(frame, f"Red Area: {total_red_area:.0f} px", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    # Show original frame and red mask side by side
    display_height = 480
    scale = display_height / frame.shape[0]
    display_width = int(frame.shape[1] * scale)
    
    frame_display = cv2.resize(frame, (display_width, display_height))
    mask_display = cv2.resize(red_mask, (display_width, display_height))
    mask_display = cv2.cvtColor(mask_display, cv2.COLOR_GRAY2BGR)
    
    # Combine frames horizontally
    combined = cv2.hconcat([frame_display, mask_display])
    cv2.putText(combined, "Original", (10, 20),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    cv2.putText(combined, "Red Mask", (display_width + 10, 20),
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    cv2.imshow('Red Color Detection', combined)
    
    # Exit on 'q' key press
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
arduino.close()
print("Program terminated")

