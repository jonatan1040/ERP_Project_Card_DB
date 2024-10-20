# import cv2
import cv2
import numpy as np
import pdb
import time


def get_led_color():
    # Number of frames to capture
    num_frames = 10
    colors_found = []
    # import cv2
    try:
        # Open the default camera
        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            raise Exception("Could not open camera")

        # List to store captured frames
        frames = []

        # Capture multiple frames
        for i in range(num_frames):
            ret, frame = cap.read()  # Capture a frame

            if not ret:
                raise Exception(f"Could not capture frame {i + 1}")

            frames.append(frame)  # Store the frame

            # Optionally display each captured frame (commented out)
            cv2.imshow(f"Frame {i + 1}", frame)
            cv2.waitKey(500)  # Display each frame for 500 ms (adjust as needed)

        # Release the camera
        cap.release()

        # Process each frame and determine the dominant color in the ROI
        for i, frame in enumerate(frames):
            # Set the ROI as the entire frame
            roi = frame  # ROI is the whole image

            # Convert BGR to RGB (if needed)
            roi_rgb = cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)

            # Get the average color in the ROI
            average_color = cv2.mean(roi_rgb)[:3]  # Returns (R, G, B) tuples
            print(f"Average color in ROI (RGB) for Frame {i + 1}:", average_color)

            # Determine which color is dominant
            r, g, b = average_color
            print(f"Red: {r}, Green: {g}, Blue: {b}")

            if r > g and r > b:
                dominant_color = "red"
            elif g > r and g > b:
                dominant_color = "green"
            elif b > r and b > g:
                dominant_color = "blue"
            else:
                dominant_color = "undetermined"

            colors_found.append(dominant_color)
            print(f"Dominant color in the ROI for Frame {i + 1} is:", dominant_color)

        # Close all OpenCV windows
        cv2.destroyAllWindows()

        # Initialize counters for each color
        red_count = 0
        green_count = 0
        blue_count = 0
        undetermined_count = 0

        for color in colors_found:
            if color == "red":
                red_count += 1
            elif color == "green":
                green_count += 1
            elif color == "blue":
                blue_count += 1
            else:
                undetermined_count += 1

        # Find the most common color
        max_count = max(red_count, green_count, blue_count, undetermined_count)
        if max_count == red_count:
            return "red"
        elif max_count == green_count:
            return "green"
        elif max_count == blue_count:
            return "blue"
        else:
            return "undetermined"

    except Exception as e:
        print("An error occurred:", str(e))
        if 'cap' in locals() and cap.isOpened():
            cap.release()


# Example call to the function
# dominant_color = get_led_color()
# print(f"The dominant color is: {dominant_color}")
