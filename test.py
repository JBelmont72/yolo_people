# from ultralytics import YOLO
# #from yolox.tracker.byte_tracker import BYTETracker
# model = YOLO("yolo11n.pt")

# results = model.track(source=0, persist=True, show=True)




from ultralytics import YOLO
import cv2

model = YOLO("yolo11n.pt")

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        conf=0.4,
        imgsz=320,
        verbose=False
    )

    annotated = results[0].plot()

    cv2.imshow("tracking", annotated)

    if cv2.waitKey(1) == 27:
        break