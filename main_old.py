import os
os.environ["QT_QPA_PLATFORM"] = "xcb"
from camera import Camera
import cv2
import time
import config
from detector import Detector
from tracker import Tracker
import math
'''
cap = cv2.VideoCapture(config.CAMERA_INDEX)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
'''



cam = Camera(config.CAMERA_INDEX,
             config.FRAME_WIDTH,
             config.FRAME_HEIGHT)
detector = Detector()
tracker = Tracker()

fps = 0
t0 = time.time()

frame_count = 0
results = None

#while True:

#    ret, frame = cap.read()
#    if not ret:
#       break
#    frame = cam.read()
while True:

    frame = cam.read()

    if frame is None:
        continue

    frame_count += 1

    if frame_count % config.DETECT_EVERY == 0:
        results = detector.detect(frame)

    if results is None:
        continue







#    if frame is None:
#        continue
    results = detector.detect(frame)

    tracked = tracker.update(results)

    for r in results:
        boxes = r.boxes

        for box in boxes:

            cls = int(box.cls[0])
            conf =float(box.conf[0])
            if conf < config.CONF_THRESHOLD:
                continue

            if cls != config.PERSON_CLASS_ID:
                continue

            x1, y1, x2, y2 =  box.xyxy[0]
            # skip invalide detections
            if any(math.isnan(v) for  v in [x1,y1,x2,y2]):
                continue
            x1,y1,x2,y2 =map(int,(x1,y1,x2,y2))
            cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)

    # FPS calculation
    t1 = time.time()
    dt = t1 - t0
    t0 = t1
    fps = 0.9*fps + 0.1*(1/dt)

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
