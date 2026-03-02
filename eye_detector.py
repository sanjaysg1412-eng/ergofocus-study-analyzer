import cv2
import mediapipe as mp
import time
import math


class EyeDetector:
    def __init__(self, ear_threshold=0.21, alert_duration=60):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(refine_landmarks=True)

        self.ear_threshold = ear_threshold
        self.alert_duration = alert_duration

        self.eye_closed_start = None
        self.total_eye_closed_duration = 0
        self.alert_triggered = False

        # Left and right eye landmark indices (MediaPipe FaceMesh)
        self.LEFT_EYE = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE = [362, 385, 387, 263, 373, 380]

    # -----------------------------------
    # Calculate distance between two points
    # -----------------------------------
    def distance(self, p1, p2):
        return math.sqrt((p1[0] - p2[0]) ** 2 +
                         (p1[1] - p2[1]) ** 2)

    # -----------------------------------
    # Calculate Eye Aspect Ratio (EAR)
    # -----------------------------------
    def eye_aspect_ratio(self, eye):
        # eye is a list of 6 landmark points
        A = self.distance(eye[1], eye[5])
        B = self.distance(eye[2], eye[4])
        C = self.distance(eye[0], eye[3])
        ear = (A + B) / (2.0 * C)
        return ear

    # -----------------------------------
    # Detect Eye Closure
    # -----------------------------------
    def analyze(self, frame):
        """
        Analyzes if eyes are closed (prolonged closure).
        Returns: (is_closed, alert_triggered, alert_message)
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)

        alert_message = ""
        alert_triggered = False

        if not results.multi_face_landmarks:
            return False, False, ""

        for face_landmarks in results.multi_face_landmarks:
            landmarks = face_landmarks.landmark

            # Extract eye landmarks
            left_eye = [(landmarks[idx].x, landmarks[idx].y)
                        for idx in self.LEFT_EYE]
            right_eye = [(landmarks[idx].x, landmarks[idx].y)
                         for idx in self.RIGHT_EYE]

            # Calculate Eye Aspect Ratio
            left_ear = self.eye_aspect_ratio(left_eye)
            right_ear = self.eye_aspect_ratio(right_eye)
            avg_ear = (left_ear + right_ear) / 2.0

            # Check if eyes are closed
            if avg_ear < self.ear_threshold:
                if self.eye_closed_start is None:
                    self.eye_closed_start = time.time()
                else:
                    elapsed = time.time() - self.eye_closed_start
                    if elapsed > self.alert_duration and not self.alert_triggered:
                        self.alert_triggered = True
                        alert_triggered = True
                        alert_message = f"Eyes closed for {int(elapsed)} seconds!"
            else:
                if self.eye_closed_start is not None:
                    duration = time.time() - self.eye_closed_start
                    self.total_eye_closed_duration += duration
                    self.eye_closed_start = None
                    self.alert_triggered = False

        return False, alert_triggered, alert_message

    # -----------------------------------
    # Get Total Eye Closed Duration
    # -----------------------------------
    def get_total_eye_closed_duration(self):
        return self.total_eye_closed_duration
