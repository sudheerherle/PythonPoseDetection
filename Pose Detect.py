# PyQt5 + OpenCV + MediaPipe Pose Detection
# Detects a human pose from webcam and displays landmarks in a Qt UI

import sys
import cv2
import mediapipe as mp
from PyQt5.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget, QPushButton
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import QTimer

class PoseApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Human Pose Detection - OpenCV + Qt")
        self.setGeometry(100, 100, 900, 700)

        # UI
        self.video_label = QLabel("Camera Feed")
        self.start_btn = QPushButton("Start Camera")
        self.stop_btn = QPushButton("Stop Camera")

        # Layouts
        self.video_label.setMinimumSize(640, 480)

        self.status_label = QLabel("Status: Waiting")
        self.status_label.setStyleSheet("font-size:16px; font-weight:bold;")

        self.counter_label = QLabel("Throw Attempts: 0")
        self.counter_label.setStyleSheet("font-size:16px; color:blue;")

        right_layout = QVBoxLayout()
        right_layout.addWidget(self.status_label)
        right_layout.addWidget(self.counter_label)
        right_layout.addStretch()

        main_layout = QVBoxLayout()
        main_layout.addWidget(self.video_label)
        main_layout.addLayout(right_layout)

        control_layout = QVBoxLayout()
        control_layout.addWidget(self.start_btn)
        control_layout.addWidget(self.stop_btn)

        final_layout = QVBoxLayout()
        final_layout.addLayout(main_layout)
        final_layout.addLayout(control_layout)

        self.setLayout(final_layout)

        # Signals
        self.start_btn.clicked.connect(self.start_camera)
        self.stop_btn.clicked.connect(self.stop_camera)

        # Camera & timer
        self.cap = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)

        # Throw detection variables
        self.throw_count = 0
        self.prev_wrist_y = None
        self.throw_cooldown = 0

        # MediaPipe Pose
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils

    def start_camera(self):
        self.cap = cv2.VideoCapture(0)
        self.timer.start(30)

    def stop_camera(self):
        self.timer.stop()
        if self.cap:
            self.cap.release()
            self.cap = None
        self.video_label.clear()

    def update_frame(self):
        if not self.cap:
            return

        ret, frame = self.cap.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb)

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            right_wrist = landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]
            right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]

            # Simple throw heuristic: fast upward wrist movement
            if self.prev_wrist_y is not None:
                delta = self.prev_wrist_y - right_wrist.y
                if delta > 0.05 and self.throw_cooldown == 0:
                    self.throw_count += 1
                    self.counter_label.setText(f"Throw Attempts: {self.throw_count}")
                    self.status_label.setText("Status: THROW DETECTED")
                    self.status_label.setStyleSheet("font-size:16px; font-weight:bold; color:red;")
                    self.throw_cooldown = 15
                else:
                    self.status_label.setText("Status: Monitoring")
                    self.status_label.setStyleSheet("font-size:16px; font-weight:bold; color:green;")

            self.prev_wrist_y = right_wrist.y
            if self.throw_cooldown > 0:
                self.throw_cooldown -= 1

            self.mp_draw.draw_landmarks(
                frame,
                results.pose_landmarks,
                self.mp_pose.POSE_CONNECTIONS
            )

        h, w, ch = frame.shape
        bytes_per_line = ch * w
        qt_img = QImage(frame.data, w, h, bytes_per_line, QImage.Format_BGR888)
        self.video_label.setPixmap(QPixmap.fromImage(qt_img))

    def closeEvent(self, event):
        self.stop_camera()
        event.accept()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = PoseApp()
    window.show()
    sys.exit(app.exec_())

"""
INSTALLATION:

pip install pyqt5 opencv-python mediapipe

FEATURES:
- Real-time human pose detection
- Uses MediaPipe ML pose model (lightweight, offline)
- Easy to extend for actions like throwing detection

NEXT EXTENSIONS:
- Detect throwing action using wrist + shoulder velocity
- Save image when suspicious pose detected
- Add alarm sound on detection
"""
