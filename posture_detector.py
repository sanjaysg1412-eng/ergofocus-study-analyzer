import cv2
import mediapipe as mp
import time
import math


class PostureDetector:
    def __init__(self, bad_posture_threshold=15, alert_duration=60):
        """
        bad_posture_threshold: angle threshold in degrees
        alert_duration: seconds before triggering alert
        """

        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose()
        self.bad_posture_threshold = bad_posture_threshold
        self.alert_duration = alert_duration

        self.bad_posture_start = None
        self.total_bad_duration = 0
        self.alert_triggered = False

    # -----------------------------------
    # Calculate Angle Between Two Points
    # -----------------------------------
    def calculate_angle(self, p1, p2):
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        angle = math.degrees(math.atan2(dy, dx))
        return abs(angle)

    # -----------------------------------
    # Detect Bad Posture (Neck Angle)
    # -----------------------------------
    def analyze(self, frame):
        """
        Analyzes posture based on neck angle.
        Returns: (is_bad_posture, alert_triggered, alert_message)
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)

        alert_message = ""

        if not results.pose_landmarks:
            return False, False, ""

        landmarks = results.pose_landmarks.landmark

        # Key points for neck angle
        # 11 = left shoulder, 12 = right shoulder
        # 9 = left ear, 10 = right ear
        left_shoulder = (landmarks[11].x, landmarks[11].y)
        right_shoulder = (landmarks[12].x, landmarks[12].y)
        left_ear = (landmarks[9].x, landmarks[9].y)
        right_ear = (landmarks[10].x, landmarks[10].y)

        # Calculate average neck angle
        left_angle = self.calculate_angle(left_shoulder, left_ear)
        right_angle = self.calculate_angle(right_shoulder, right_ear)
        avg_angle = (left_angle + right_angle) / 2

        is_bad = avg_angle > self.bad_posture_threshold

        alert_triggered = False

        if is_bad:
            if self.bad_posture_start is None:
                self.bad_posture_start = time.time()
            else:
                elapsed = time.time() - self.bad_posture_start
                if elapsed > self.alert_duration and not self.alert_triggered:
                    self.alert_triggered = True
                    alert_triggered = True
                    alert_message = f"Bad posture detected for {int(elapsed)} seconds!"
        else:
            if self.bad_posture_start is not None:
                duration = time.time() - self.bad_posture_start
                self.total_bad_duration += duration
                self.bad_posture_start = None
                self.alert_triggered = False

        return is_bad, alert_triggered, alert_message

    # -----------------------------------
    # Get Total Bad Posture Duration
    # -----------------------------------
    def get_total_bad_duration(self):
        return self.total_bad_duration
