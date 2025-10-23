import cv2
import numpy as np
import time

from Tests.commFunctions import get_file_debugger


def get_led_color():
    # Configuration
    num_frames = 20  # Number of frames to analyze
    frame_interval = 0.5  # Time (seconds) between frames
    brightness_threshold = 2  # Brightness threshold for "on" state, adjust as needed
    led_states = []  # Store the brightness state per frame

    try:
        # Open the default camera
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise Exception("Could not open camera")

        print("Capturing frames...")

        # Capture and analyze frames
        for i in range(num_frames):
            ret, frame = cap.read()
            if not ret:
                raise Exception("Could not capture frame")

            # Convert frame to grayscale to measure brightness
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            average_brightness = np.mean(gray_frame)
            print(f"Frame {i + 1} - Average brightness: {average_brightness}")
            # get_file_debugger().debug(f"Frame {i + 1} - Average brightness: {average_brightness}")

            # Determine LED state based on brightness
            if average_brightness > brightness_threshold:
                led_states.append("on")
            else:
                led_states.append("off")

            time.sleep(frame_interval)  # Wait before capturing the next frame

        # Release the camera
        cap.release()

        # Analyze LED states to determine behavior
        num_on_states = led_states.count("on")
        num_off_states = led_states.count("off")

        # Determine final state based on observations
        if num_on_states == len(led_states):  # All frames were "on"
            led_state = "always on"
        elif num_off_states == len(led_states):  # All frames were "off"
            led_state = "off"
        else:
            # Check if the LED is blinking
            state_changes = sum(1 for i in range(1, len(led_states)) if led_states[i] != led_states[i - 1])
            if state_changes > 0.2*num_frames:  # Arbitrary threshold for blinking detection
                led_state = "blinking"
            else:
                led_state = "inconsistent or intermittent"

        print(f"LED State: {led_state}")
        return led_state

    except Exception as e:
        print("An error occurred:", str(e))
        if 'cap' in locals() and cap.isOpened():
            cap.release()


# def get_led_color():
#     # Number of frames to capture once the LED is detected as "on"
#     num_frames = 10
#     colors_found = []
#     brightness_threshold_on = 14  # LED "on" brightness threshold
#     brightness_threshold_off = 1  # LED "off" brightness threshold
#     detection_timeout = 20  # Timeout in seconds
#
#     try:
#         # Open the default camera
#         cap = cv2.VideoCapture(0)
#
#         if not cap.isOpened():
#             raise Exception("Could not open camera")
#
#         # Detection loop to find when LED is "on"
#         led_on_detected = False
#         start_time = time.time()  # Record the start time
#
#         print("Waiting for LED to turn on...")
#
#         while not led_on_detected and (time.time() - start_time) < detection_timeout:
#             ret, frame = cap.read()
#             if not ret:
#                 raise Exception("Could not capture frame for LED detection")
#
#             # Convert frame to grayscale to measure brightness
#             gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
#             average_brightness = np.mean(gray_frame)
#             print(f"Average brightness: {average_brightness}")
#
#             # Check if brightness exceeds the threshold (LED is "on")
#             if average_brightness > brightness_threshold_on:
#                 led_on_detected = True
#                 print("LED detected as on!")
#                 # time.sleep(0.1)  # Small delay for capturing when LED is fully "on"
#
#         # If the timeout was reached and LED is not detected, stop the function
#         if not led_on_detected:
#             print("LED was not detected within the 30-second timeout.")
#             cap.release()
#             return "LED not detected"
#
#         # Once LED is on, capture multiple frames
#         print("Capturing frames...")
#         frames = []
#         for i in range(num_frames):
#             ret, frame = cap.read()
#             if not ret:
#                 raise Exception(f"Could not capture frame {i + 1}")
#
#             frames.append(frame)
#             cv2.imshow(f"Frame {i + 1}", frame)
#             cv2.waitKey(1000)  # Adjust this delay as needed between frames
#
#         # Release the camera after capturing frames
#         cap.release()
#
#         # Process each captured frame and determine the dominant color in the ROI
#         for i, frame in enumerate(frames):
#             # Convert frame to grayscale for brightness check
#             gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
#             average_brightness = np.mean(gray_frame)
#
#             # If the brightness is below the off threshold, mark as "undetermined"
#             if average_brightness < brightness_threshold_off:
#                 colors_found.append("undetermined")
#                 print(f"Frame {i + 1}: LED off - marked as undetermined")
#                 continue
#
#             # Convert BGR to RGB
#             roi_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#             average_color = cv2.mean(roi_rgb)[:3]
#             print(f"average_color:{average_color}")
#             # Determine dominant color
#             r, g, b = average_color
#             if r > g and r > b:
#                 dominant_color = "red"  # 14-16
#             elif g > r and g > b:
#                 dominant_color = "green"  # 14-16
#             elif b > r and b > g:
#                 dominant_color = "blue"
#             else:
#                 dominant_color = "undetermined"
#
#             colors_found.append(dominant_color)
#             print(f"Dominant color in the ROI for Frame {i + 1} is:", dominant_color)
#
#         # Close all OpenCV windows
#         cv2.destroyAllWindows()
#
#         # Count the most frequent color
#         color_counts = {"red": 0, "green": 0, "blue": 0, "undetermined": 0}
#         for color in colors_found:
#             color_counts[color] += 1
#
#         # Determine the most common color
#         dominant_color = max(color_counts, key=color_counts.get)
#         return dominant_color
#
#     except Exception as e:
#         print("An error occurred:", str(e))
#         if 'cap' in locals() and cap.isOpened():
#             cap.release()
#
# Example call to the function
# while True:
#     dominant_color = get_led_color()
#     print(f"The dominant color is: {dominant_color}")
