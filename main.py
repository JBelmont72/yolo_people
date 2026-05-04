'''

ByteTrack tracking

optical-flow smoothing using OpenCV

your existing Ultralytics YOLOv8 detector

compatibility with your future ESP32-S3 Eye RTSP stream



results = model.track(source=0, persist=True)

'''
'''
import os
# os.environ["QT_QPA_PLATFORM"] = "xcb"

from camera import Camera
import cv2
import time
import config
from detector import Detector
#from yolox.tracker.byte_tracker import BYTETracker
#from bytetracker import ByteTrackerWrapper   # NEW: ByteTrack wrapper
import math
import numpy as np
from ultralytics import YOLO

model = YOLO("yolo11n.pt")


# ------------------------------------------------
# CAMERA SETUP
# ------------------------------------------------
cam = Camera(
    config.CAMERA_INDEX,
    config.FRAME_WIDTH,
    config.FRAME_HEIGHT
)

# ------------------------------------------------
# DETECTOR + TRACKER
# ------------------------------------------------
detector = Detector()
tracker = ByteTrackerWrapper()   # ByteTrack replaces old tracker

# ------------------------------------------------
# PERFORMANCE VARIABLES
# ------------------------------------------------
fps = 0
t0 = time.time()

# ------------------------------------------------
# OPTICAL FLOW VARIABLES
# ------------------------------------------------
prev_gray = None
prev_pts = None

# ------------------------------------------------
# DETECTION STORAGE
# ------------------------------------------------
detections = []
frame_count = 0
results = None

# ------------------------------------------------
# MAIN LOOP
# ------------------------------------------------
while True:

    frame = cam.read()

    if frame is None:
        continue

    # grayscale frame for optical flow
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    frame_count += 1

    # ---------------------------------------------
    # RUN YOLO DETECTION EVERY N FRAMES
    # ---------------------------------------------
    if frame_count % config.DETECT_EVERY == 0:

        detections = []  # IMPORTANT: reset detections

        # YOLO should receive color frame
        results = detector.detect(frame)

        for r in results:

            if r.boxes is None:
                continue

            for box in r.boxes:

                cls = int(box.cls[0])
                conf = float(box.conf[0])

                # Only detect persons
                if cls != config.PERSON_CLASS_ID:
                    continue

                if conf < config.CONF_THRESHOLD:
                    continue

                x1, y1, x2, y2 = box.xyxy[0]

                if any(math.isnan(v) for v in [x1, y1, x2, y2]):
                    continue

                detections.append([
                    int(x1),
                    int(y1),
                    int(x2),
                    int(y2),
                    conf
                ])

        # -----------------------------------------
        # INITIALIZE OPTICAL FLOW POINTS
        # -----------------------------------------
        if len(detections) > 0:

            x1, y1, x2, y2, conf = detections[0]

            roi = gray[y1:y2, x1:x2]

            pts = cv2.goodFeaturesToTrack(
                roi,
                maxCorners=40,
                qualityLevel=0.01,
                minDistance=5
            )

            if pts is not None:

                pts[:, 0, 0] += x1
                pts[:, 0, 1] += y1

                prev_pts = pts

    # ------------------------------------------------
    # BYTE TRACK UPDATE
    # ------------------------------------------------
    tracks = tracker.update(detections)

    # ------------------------------------------------
    # DRAW TRACKING RESULTS
    # ------------------------------------------------
    for tid, x1, y1, x2, y2 in tracks:

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"ID {tid}",
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

    # ------------------------------------------------
    # OPTICAL FLOW SMOOTHING
    # ------------------------------------------------
    if prev_gray is not None and prev_pts is not None:

        next_pts, status, err = cv2.calcOpticalFlowPyrLK(
            prev_gray,
            gray,
            prev_pts,
            None
        )

        if next_pts is not None:

            good_new = next_pts[status == 1]

            for p in good_new:
                x, y = p.ravel()

                cv2.circle(
                    frame,
                    (int(x), int(y)),
                    2,
                    (255, 0, 0),
                    -1
                )

            prev_pts = good_new.reshape(-1, 1, 2)

    prev_gray = gray

    # ------------------------------------------------
    # FPS CALCULATION
    # ------------------------------------------------
    t1 = time.time()
    dt = t1 - t0
    t0 = t1

    fps = 0.96 * fps + 0.04 * (1 / dt)

    if config.SHOW_FPS:

        cv2.putText(
            frame,
            f"FPS: {fps:.1f}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 0, 255),
            2
        )

    # ------------------------------------------------
    # DISPLAY
    # ------------------------------------------------
    cv2.imshow("YOLO ByteTrack", frame)

    if cv2.waitKey(1) == ord('q'):
        break

# ------------------------------------------------
# CLEANUP
# ------------------------------------------------
cam.stop()
cv2.destroyAllWindows()

'''
# 7 M<arch 2026 added bytetracker and python3.11


# main.py
import cv2
import time
import math
import numpy as np
from camera import Camera
import config
from detector import Detector
from tracker import Tracker
from ultralytics import YOLO

# ------------------------------------------------
# CAMERA SETUP
# ------------------------------------------------
cam = Camera(
    config.CAMERA_INDEX,
    config.FRAME_WIDTH,
    config.FRAME_HEIGHT
)

# ------------------------------------------------
# DETECTOR
# ------------------------------------------------
detector = Detector()

# ------------------------------------------------
# CUSTOM TRACKER
# ------------------------------------------------
tracker = Tracker()

# ------------------------------------------------
# YOLOv8 MODEL
# ------------------------------------------------
model = YOLO("yolo11n.pt")

# Use smaller image size for speed
YOLO_IMGSZ = 320

# ------------------------------------------------
# PERFORMANCE VARIABLES
# ------------------------------------------------
frame_count = 0
prev_gray = None
prev_pts = None
fps = 0
t0 = time.time()

# ------------------------------------------------
# MAIN LOOP
# ------------------------------------------------
while True:
    frame = cam.read()
    if frame is None:
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    frame_count += 1

    # Only run YOLO every N frames for speed
    if frame_count % config.DETECT_EVERY == 0:
        results = model.track(
            frame,
            persist=True,
            imgsz=YOLO_IMGSZ,
            conf=config.CONF_THRESHOLD,
            verbose=False
        )

        detections = []
        for r in results:
            if r.boxes is None:
                continue
            for box in r.boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                if cls != config.PERSON_CLASS_ID:
                    continue
                if conf < config.CONF_THRESHOLD:
                    continue
                x1, y1, x2, y2 = box.xyxy[0]
                if any(math.isnan(v) for v in [x1, y1, x2, y2]):
                    continue
                detections.append([int(x1), int(y1), int(x2), int(y2), conf])

        # Update your custom tracker
        tracked_objects = tracker.update([d[:4] for d in detections])

        # Draw detections + IDs
        for obj_id, box in tracked_objects.items():
            x1, y1, x2, y2 = box
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"ID {obj_id}", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    # ------------------------------------------------
    # OPTICAL FLOW SMOOTHING (optional)
    # ------------------------------------------------
    if prev_gray is not None and prev_pts is not None:
        next_pts, status, _ = cv2.calcOpticalFlowPyrLK(prev_gray, gray, prev_pts, None)
        if next_pts is not None:
            good_new = next_pts[status == 1]
            for p in good_new:
                x, y = p.ravel()
                cv2.circle(frame, (int(x), int(y)), 2, (255, 0, 0), -1)
            prev_pts = good_new.reshape(-1, 1, 2)

    # Initialize optical flow points on first detection
    if frame_count % config.DETECT_EVERY == 0 and detections:
        x1, y1, x2, y2, conf = detections[0]
        roi = gray[y1:y2, x1:x2]
        pts = cv2.goodFeaturesToTrack(roi, maxCorners=40, qualityLevel=0.01, minDistance=5)
        if pts is not None:
            pts[:, 0, 0] += x1
            pts[:, 0, 1] += y1
            prev_pts = pts

    prev_gray = gray

    # ------------------------------------------------
    # FPS CALCULATION
    # ------------------------------------------------
    t1 = time.time()
    dt = t1 - t0
    t0 = t1
    fps = 0.96 * fps + 0.04 * (1 / dt)
    if config.SHOW_FPS:
        cv2.putText(frame, f"FPS: {fps:.1f}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    # ------------------------------------------------
    # DISPLAY
    # ------------------------------------------------
    cv2.imshow("YOLO Tracking", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ------------------------------------------------
# CLEANUP
# ------------------------------------------------
cam.stop()
cv2.destroyAllWindows()











'''
import os
os.environ["QT_QPA_PLATFORM"] = "xcb"
from camera import Camera
import cv2
import time
import config
from detector import Detector
from tracker import Tracker
import math

# cap = cv2.VideoCapture(config.CAMERA_INDEX)

# cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
# cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)

cam = Camera(config.CAMERA_INDEX,
             config.FRAME_WIDTH,
             config.FRAME_HEIGHT)
detector = Detector()
tracker = Tracker()
fps = 0
t0 = time.time()
prev_gray = None
prev_pts = None
detections =[]
frame_count = 0
results = None
#while True:

#    ret, frame = cap.read()
#    if not ret:
#       break
#    frame = cam.read()
while True:

    frame = cam.read()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    if frame is None:
        continue

    frame_count += 1

    if frame_count % config.DETECT_EVERY == 0:

        results = detector.detect(gray)
        # new_detections = []
        # detections =[]
        for r in results:

            if r.boxes is None:
                continue

            for box in r.boxes:

                cls = int(box.cls[0])
                conf = float(box.conf[0])

                if cls != config.PERSON_CLASS_ID:
                    continue

                if conf < config.CONF_THRESHOLD:
                    continue

                x1, y1, x2, y2 = box.xyxy[0]

                if any(math.isnan(v) for v in [x1,y1,x2,y2]):
                    continue
                detections.append((int(x1), int(y1), int(x2), int(y2)))  
        #         new_detections.append((int(x1), int(y1), int(x2), int(y2)))
        # if len(new_detections)>0:
        if len(detections) > 0:

            x1,y1,x2,y2 = detections[0]

            roi = gray[y1:y2, x1:x2]

            pts = cv2.goodFeaturesToTrack(
                roi,
                maxCorners=40,
                qualityLevel=0.01,
                minDistance=5
            )

            if pts is not None:
                pts[:,0,0] += x1
                pts[:,0,1] += y1
                prev_pts = pts

# TRACK SECTION  EVERY FRAme
    tracked = tracker.update(detections)

    for obj_id,(x1,y1,x2,y2) in tracked.items():
#for obj_id,(cx,cy,x1,y1,x2,y2) in tracked.items():

       cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)

       cv2.putText(frame, f"ID {obj_id}",(x1,y1-10),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,0),2)
#                    print(f'ID: {obj_id} ,{x1} , {y1-10}')
    # FPS calculation
    t1 = time.time()
    dt = t1 - t0
    t0 = t1
    fps = 0.96 * fps + 0.04*(1/dt)

    if config.SHOW_FPS:
        cv2.putText(frame,
                    f"FPS: {fps:.1f}",
                    (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0,0,255),
                    2)

    cv2.imshow("YOLO", frame)

    if cv2.waitKey(1) == ord('q'):
        break
cam.stop()
#cap.release()
cv2.destroyAllWindows()
'''