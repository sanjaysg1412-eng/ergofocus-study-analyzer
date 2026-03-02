import tkinter as tk
from tkinter import messagebox
from camera_module import CameraModule
from database_manager import DatabaseManager


class ErgoFocusGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ErgoFocus – Study Analyzer")
        self.root.geometry("600x500")
        self.root.resizable(False, False)

        # Database
        self.db = DatabaseManager()

        # Camera module (alert callback passed)
        self.camera_module = CameraModule(self.db, self.show_alert)

        self.session_data = None

        self.build_ui()

    # -----------------------------------
    # UI Layout
    # -----------------------------------
    def build_ui(self):
        title = tk.Label(self.root,
                         text="ErgoFocus – Study Posture & Focus Analyzer",
                         font=("Arial", 14, "bold"))
        title.pack(pady=10)

        self.status_label = tk.Label(self.root,
                                     text="Status: Stopped",
                                     fg="red",
                                     font=("Arial", 12))
        self.status_label.pack(pady=5)

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        self.start_btn = tk.Button(button_frame,
                                   text="Start",
                                   width=12,
                                   command=self.start_session,
                                   bg="green",
                                   fg="white")

        self.start_btn.grid(row=0, column=0, padx=10)

        self.stop_btn = tk.Button(button_frame,
                                  text="Stop",
                                  width=12,
                                  command=self.stop_session,
                                  bg="red",
                                  fg="white",
                                  state=tk.DISABLED)

        self.stop_btn.grid(row=0, column=1, padx=10)

        # Alert Banner
        self.alert_label = tk.Label(self.root,
                                    text="",
                                    bg="yellow",
                                    fg="black",
                                    font=("Arial", 11))
        self.alert_label.pack(fill="x", pady=5)

        # Dashboard Frame
        self.dashboard_frame = tk.Frame(self.root)
        self.dashboard_frame.pack(pady=10)

        self.report_text = tk.Text(self.dashboard_frame,
                                   height=12,
                                   width=70)
        self.report_text.pack()

    # -----------------------------------
    # Start Session
    # -----------------------------------
    def start_session(self):
        try:
            self.camera_module.start()
            self.status_label.config(text="Status: Monitoring",
                                     fg="green")

            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)

            self.report_text.delete("1.0", tk.END)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # -----------------------------------
    # Stop Session
    # -----------------------------------
    def stop_session(self):
        self.session_data = self.camera_module.stop()

        self.status_label.config(text="Status: Stopped",
                                 fg="red")

        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

        self.generate_dashboard()

    # -----------------------------------
    # Alert Popup
    # -----------------------------------
    def show_alert(self, message):
        self.alert_label.config(text=message)

        # Clear alert after 5 seconds
        self.root.after(5000, lambda:
                        self.alert_label.config(text=""))

    # -----------------------------------
    # Dashboard Generation
    # -----------------------------------
    def generate_dashboard(self):
        if not self.session_data:
            return

        total = round(self.session_data["total_duration"], 2)
        bad = round(self.session_data["bad_posture"], 2)
        eye = round(self.session_data["eye_closure"], 2)
        score = self.session_data["focus_score"]

        feedback = self.generate_feedback(score)

        report = f"""
        SESSION REPORT
        ----------------------------
        Total Duration: {total} seconds
        Bad Posture Duration: {bad} seconds
        Eye Closure Duration: {eye} seconds
        Focus Score: {score}

        AI Feedback:
        {feedback}
        """

        self.report_text.insert(tk.END, report)

    # -----------------------------------
    # AI Feedback Logic
    # -----------------------------------
    def generate_feedback(self, score):
        if score >= 85:
            return "Excellent focus and posture control!"
        elif score >= 70:
            return "Good session. Try to improve posture consistency."
        else:
            return "Frequent posture or eye closure detected. Improve ergonomics."

    # -----------------------------------
    # Run App
    # -----------------------------------
    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

    # -----------------------------------
    # Safe Close
    # -----------------------------------
    def on_closing(self):
        try:
            self.camera_module.stop()
        except Exception:
            pass

        self.db.close()
        self.root.destroy()
