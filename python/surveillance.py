import cv2
from arduino_bridge import Bridge

# Connect to the Arduino side
board = Bridge()
video_url = "http://10.71.34.230:8080/video"

cap = cv2.VideoCapture(video_url)
_, frame1 = cap.read()
_, frame2 = cap.read()

def run_vision():
    global frame1, frame2
    while cap.isOpened():
        # Find difference between frames (Motion Detection)
        diff = cv2.absdiff(frame1, frame2)
        gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5,5), 0)
        _, thresh = cv2.threshold(blur, 25, 255, cv2.THRESH_BINARY)

        # Camera feed being alive means phone is at the dock (owner left without it)
        # Motion above threshold = intruder → SENTRY_CAM mode
        if thresh.sum() > 500000:
            board.set("mode", 2)    # SENTRY_CAM: phone left, intruder detected
            board.set("threat", 1)
        else:
            board.set("threat", 0)  # No motion — proximity.py controls mode

        frame1 = frame2
        _, frame2 = cap.read()

if __name__ == "__main__":
    run_vision()