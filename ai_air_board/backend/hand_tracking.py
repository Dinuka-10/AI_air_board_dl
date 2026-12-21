from pathlib import Path
import cv2
import mediapipe as mp


class HandTracker:

    def __init__(self, model_path):

        if not Path(model_path).exists():
            raise FileNotFoundError(
                f"MediaPipe model not found: {model_path}"
            )

        base_options = mp.tasks.BaseOptions(
            model_asset_path=str(model_path)
        )

        options = mp.tasks.vision.HandLandmarkerOptions(

            base_options=base_options,

            running_mode=mp.tasks.vision.RunningMode.VIDEO,

            num_hands=1,

            min_hand_detection_confidence=0.6,

            min_hand_presence_confidence=0.6,

            min_tracking_confidence=0.6

        )

        self.landmarker = (
            mp.tasks.vision.HandLandmarker.create_from_options(
                options
            )
        )

        self.last_timestamp_ms = 0

    def process(self, frame):

        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        # Create MediaPipe image
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        timestamp_ms = max(
            self.last_timestamp_ms + 1,
            int(
                cv2.getTickCount() * 1000 /
                cv2.getTickFrequency()
            )
        )

        self.last_timestamp_ms = timestamp_ms

        # Detect hand landmarks
        results = self.landmarker.detect_for_video(
            mp_image,
            timestamp_ms
        )

        hands = results.hand_landmarks

        if hands:

            landmarks = hands[0]

            height, width = frame.shape[:2]

            # Hand connections
            connections = [

                (0, 1), (1, 2), (2, 3), (3, 4),

                (0, 5), (5, 6), (6, 7), (7, 8),

                (5, 9), (9, 10), (10, 11), (11, 12),

                (9, 13), (13, 14), (14, 15), (15, 16),

                (13, 17), (17, 18), (18, 19), (19, 20),

                (0, 17)

            ]

            # Draw connections
            for start, end in connections:

                p1 = (
                    int(landmarks[start].x * width),
                    int(landmarks[start].y * height)
                )

                p2 = (
                    int(landmarks[end].x * width),
                    int(landmarks[end].y * height)
                )

                cv2.line(
                    frame,
                    p1,
                    p2,
                    (46, 213, 115),
                    2
                )

            # Draw landmarks
            for index, point in enumerate(landmarks):

                x = int(point.x * width)

                y = int(point.y * height)

                color = (
                    (71, 71, 255)
                    if index == 8
                    else (46, 213, 115)
                )

                radius = 7 if index == 8 else 4

                cv2.circle(
                    frame,
                    (x, y),
                    radius,
                    color,
                    -1
                )

            return frame, landmarks

        return frame, None


    def close(self):

        self.landmarker.close()