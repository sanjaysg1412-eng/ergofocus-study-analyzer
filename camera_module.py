import cv2
import threading
import time

from posture_detector import PostureDetector
from eye_detector import EyeDetector


class CameraModule:
    def __init__(self, database_manager, alert_callback):
        """
        database_manager: instance of DatabaseManager
        alert_callback: function from GUI to show popup
        """

        self.db = database_manager
        self.alert_callback = alert_callback

        self.cap = None
        self.running = False
        self.thread = None

        self.posture_detector = PostureDetector()
        self.eye_detector = EyeDetector()

        self.session_id = None
        self.session_start_time = None

        self.total_duration = 0

    # -----------------------------------
    # Start Camera Session
    # -----------------------------------
    def start(self):
        self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():
            raise Exception("Camera not accessible")

        self.session_id = self.db.create_session()
        self.session_start_time = time.time()

        self.running = True
        self.thread = threading.Thread(target=self.process_frames)
        self.thread.start()

    # -----------------------------------
    # Stop Camera Session
    # -----------------------------------
    def stop(self):
        self.running = False

        if self.thread:
            self.thread.join()

        if self.cap:
            self.cap.release()

        session_end_time = time.time()
        self.total_duration = session_end_time - self.session_start_time

        bad_duration = self.posture_detector.get_total_bad_duration()
        eye_duration = self.eye_detector.get_total_eye_closed_duration()

        focus_score = self.calculate_focus_score(
            self.total_duration,
            bad_duration,
            eye_duration
        )

        # Update DB
        self.db.update_session(
            self.session_id,
            self.total_duration,
            bad_duration,
            eye_duration,
            focus_score
        )

        return {
            "total_duration": self.total_duration,
            "bad_posture": bad_duration,
            "eye_closure": eye_duration,
            "focus_score": focus_score
        }

    # -----------------------------------
    # Frame Processing Thread
    # -----------------------------------
    def process_frames(self):
        while self.running:
            ret, frame = self.cap.read()

            if not ret:
                continue

            posture_status, posture_alert, posture_msg = \
                self.posture_detector.analyze(frame)

            eye_status, eye_alert, eye_msg = \
                self.eye_detector.analyze(frame)

            # Trigger Alerts
            if posture_alert:
                self.alert_callback("Bad posture detected for 60 seconds!")
                self.db.log_event(self.session_id, "POSTURE", 60)

            if eye_alert:
                self.alert_callback("Eyes closed for 60 seconds!")
                self.db.log_event(self.session_id, "EYE", 60)

            time.sleep(0.03)

    # -----------------------------------
    # Focus Score Calculation
    # -----------------------------------
    def calculate_focus_score(self,
                              total_duration,
                              bad_duration,
                              eye_duration):

        if total_duration == 0:
            return 100

        bad_ratio = bad_duration / total_duration
        eye_ratio = eye_duration / total_duration

        score = 100 - (bad_ratio * 50) - (eye_ratio * 50)

        return max(0, round(score, 2))
