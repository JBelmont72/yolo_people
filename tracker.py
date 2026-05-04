'''class Tracker:

    def __init__(self):
        pass

    def update(self, detections):
        return detections
'''
'''
import math

class Tracker:

    def __init__(self):
        self.objects = {}
        self.next_id = 0

    def update(self, detections):

        updated_objects = {}

        for (x1,y1,x2,y2) in detections:

            cx = int((x1+x2)/2)
            cy = int((y1+y2)/2)

            best_id = None
            best_dist = 1e9

            for obj_id,(px,py) in self.objects.items():

                dist = math.hypot(cx-px,cy-py)

                if dist < best_dist and dist < 100:
                    best_dist = dist
                    best_id = obj_id

            if best_id is None:
                best_id = self.next_id
                self.next_id += 1

            updated_objects[best_id] = (cx,cy,x1,y1,x2,y2)

#       self.objects = {k:(v[0],v[1]) for k,v in updated_objects.items()}

#        return updated_objects
        # If no detections this frame, keep previous objects
        if len(updated_objects) == 0:
            result = {}

            for obj_id,(px,py) in self.objects.items():
        # return last known box position
        # (we don't know new box so we just skip drawing center-only)
                result[obj_id] = (px,py,px-40,py-40,px+40,py+40)

            return result

        # otherwise update normally
            self.objects = {k:(v[0],v[1]) for k,v in updated_objects.items()}

        return updated_objects
'''

import math

class Tracker:

    def __init__(self):
        self.objects = {}          # id -> box
        self.missing = {}          # id -> frames missing
        self.next_id = 0
        self.max_missing = 10

    def center(self, box):
        x1,y1,x2,y2 = box
        return ((x1+x2)//2, (y1+y2)//2)

    def distance(self, b1, b2):
        c1 = self.center(b1)
        c2 = self.center(b2)
        return math.hypot(c1[0]-c2[0], c1[1]-c2[1])

    def update(self, detections):

        updated = {}

        # Try to match detections to existing objects
        for det in detections:

            best_id = None
            best_dist = 1e9

            for obj_id,box in self.objects.items():

                dist = self.distance(det, box)

                if dist < best_dist and dist < 150:
                    best_dist = dist
                    best_id = obj_id

            if best_id is None:
                best_id = self.next_id
                self.next_id += 1

            updated[best_id] = det
            self.missing[best_id] = 0

        # Handle objects not detected this frame
        for obj_id in list(self.objects.keys()):

            if obj_id not in updated:

                self.missing[obj_id] += 1

                if self.missing[obj_id] <= self.max_missing:
                    updated[obj_id] = self.objects[obj_id]
                else:
                    self.missing.pop(obj_id, None)

        self.objects = updated

        return self.objects




































