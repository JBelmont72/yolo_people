from ultralytics import YOLO
import config

class Detector:

    def __init__(self):
        print("Loading YOLO pytorch  model...")
#        self.model = YOLO(config.MODEL_PATH, task="detect")
        self.model = YOLO("yolo11n.pt")
    def detect(self, frame):

        results = self.model(
            frame,
            conf=config.CONF_THRESHOLD,
            verbose=False,
            imgsz= config.IMG_SIZE,
            device ="cpu" )
        return results 
