import cv2

class FakeBoard:
    def set(self, key, val): print(f"[Bridge] {key} = {val}")
board = FakeBoard()
video_url = "http://#inputip/video"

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
        if thresh.sum() > 5000000:
            board.set("threat", 1)
        else:
            board.set("threat", 0)

        frame1 = frame2
        _, frame2 = cap.read()

if __name__ == "__main__":
    run_vision()
