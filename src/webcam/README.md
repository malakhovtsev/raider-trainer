# Webcam

Connects Tuttle's pose trackers (`pose_track`) to the workout session. `PoseRepDetector(exercise_id)` is a session `RepDetector`: give it camera frames and it returns the reps counted in each. Make a new one per set.

- `TRACKERS` maps exercise ids to trackers: `pushup` uses `TrackPushup`; `biceps_curl` uses the same tracker with curl angles. Add an entry to track another exercise.
- Rep counts are read from the tracker's per-person state, so reps keep counting if the person is lost and found again under a new id.
- The trackers only detect full reps; partial reps aren't reported yet.
- `OcrWeightReader` (in `weight_reader.py`) is a session `WeightReader` using EasyOCR: it reads all text in a frame and takes the most confident number, so "25 KG" gives 25. `read_text(frame)` also returns each text's box, for drawing. A read takes a fraction of a second, so run it in a background thread, not on every frame (the terminal does this). Loading takes several seconds; the first run downloads EasyOCR's models.

Needs the project's `.venv` (Ultralytics, OpenCV, EasyOCR) and `yolo26n-pose.pt` at the repo root.
