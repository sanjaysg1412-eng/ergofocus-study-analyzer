import sqlite3
from datetime import datetime


class DatabaseManager:
    def __init__(self, db_name="ergofocus.db"):
        self.db_name = db_name
        self.connection = None
        self.connect()
        self.create_tables()

    # ---------------------------
    # Database Connection
    # ---------------------------
    def connect(self):
        try:
            self.connection = sqlite3.connect(
                self.db_name, check_same_thread=False)
        except sqlite3.Error as e:
            print("Database connection error:", e)

    # ---------------------------
    # Create Required Tables
    # ---------------------------
    def create_tables(self):
        try:
            cursor = self.connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_time TEXT,
                    end_time TEXT,
                    total_duration REAL,
                    bad_posture_duration REAL,
                    eye_closure_duration REAL,
                    focus_score REAL
                );
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER,
                    event_type TEXT,
                    duration REAL,
                    timestamp TEXT,
                    FOREIGN KEY(session_id) REFERENCES sessions(session_id)
                );
            """)

            self.connection.commit()

        except sqlite3.Error as e:
            print("Error creating tables:", e)

    # ---------------------------
    # Start New Session
    # ---------------------------
    def create_session(self):
        try:
            cursor = self.connection.cursor()
            start_time = datetime.now().isoformat()

            cursor.execute("""
                INSERT INTO sessions (start_time, end_time,
                total_duration, bad_posture_duration,
                eye_closure_duration, focus_score)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (start_time, None, 0, 0, 0, 0))

            self.connection.commit()
            return cursor.lastrowid  # return session_id

        except sqlite3.Error as e:
            print("Error creating session:", e)
            return None

    # ---------------------------
    # Update Session at End
    # ---------------------------
    def update_session(self, session_id,
                       total_duration,
                       bad_posture_duration,
                       eye_closure_duration,
                       focus_score):

        try:
            cursor = self.connection.cursor()
            end_time = datetime.now().isoformat()

            cursor.execute("""
                UPDATE sessions
                SET end_time = ?,
                    total_duration = ?,
                    bad_posture_duration = ?,
                    eye_closure_duration = ?,
                    focus_score = ?
                WHERE session_id = ?
            """, (end_time,
                  total_duration,
                  bad_posture_duration,
                  eye_closure_duration,
                  focus_score,
                  session_id))

            self.connection.commit()

        except sqlite3.Error as e:
            print("Error updating session:", e)

    # ---------------------------
    # Log Event (Posture/Eye)
    # ---------------------------
    def log_event(self, session_id, event_type, duration):
        try:
            cursor = self.connection.cursor()
            timestamp = datetime.now().isoformat()

            cursor.execute("""
                INSERT INTO events (session_id,
                                    event_type,
                                    duration,
                                    timestamp)
                VALUES (?, ?, ?, ?)
            """, (session_id,
                  event_type,
                  duration,
                  timestamp))

            self.connection.commit()

        except sqlite3.Error as e:
            print("Error logging event:", e)

    # ---------------------------
    # Fetch Session Data
    # ---------------------------
    def get_session(self, session_id):
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT * FROM sessions WHERE session_id = ?
            """, (session_id,))
            return cursor.fetchone()

        except sqlite3.Error as e:
            print("Error fetching session:", e)
            return None

    # ---------------------------
    # Close Database
    # ---------------------------
    def close(self):
        if self.connection:
            self.connection.close()
