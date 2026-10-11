import cv2
from ultralytics import YOLO
from ultralytics import solutions

from exercises import (
    TrackPushup,
)

# Initialize pose estimation model and capture webcam input
model = YOLO("yolo26n-pose.pt") 
inputCamera = cv2.VideoCapture(0)

# For pushups, track Shoulder.R, Elbow.R, Wrist.R
pushups = TrackPushup()

#gym = solutions.AIGym(
#    kpts = [6, 8, 10],
#    model = model,
#)

# Exit on 'q' keypress
while inputCamera.isOpened():

    success, frame = inputCamera.read()
    if not success:
        print("ERROR: Empty frame.")
        break

    # Evaluate the current frame with AIGym
    #results = gym.process(frame)
    results = pushups.process(frame)

    # Display the annotated frame.
    cv2.imshow("AIGym", results.plot_im)

    # Allow a quit option by pressing 'q'. 
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Clean up. 
inputCamera.release()
cv2.destroyAllWindows()
