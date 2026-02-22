import cv2
from bridge import Bridge
# Connect to the Arduino side

#board = Bridge()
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
        
        # If pixels changed significantly, tell the MCU
        if thresh.sum() > 80000:
            Bridge.notify("threat", 1)
        else:
            Bridge.notify("threat", 0)

        frame1 = frame2
        _, frame2 = cap.read()

if __name__ == "__main__":
    run_vision()

App.run(user_loop=loop)
