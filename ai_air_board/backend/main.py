from contextlib import asynccontextmanager
from pathlib import Path
from threading import Thread, Lock, Event
from uuid import uuid4
import time

import numpy as np
import cv2

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.hand_tracking import HandTracker
from backend.gesture_recognition import recognize_gesture
from backend.drawing import DrawingBoard


# PROJECT PATHS
BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = (BASE_DIR / "frontend").resolve()
MODEL_PATH = BASE_DIR / "models" / "hand_landmarker.task"
SAVE_DIR = BASE_DIR / "saved_drawings"

SAVE_DIR.mkdir(parents=True, exist_ok=True)

print("\n========== AI AIR BOARD PATHS ==========")
print("BASE_DIR:", BASE_DIR)
print("FRONTEND_DIR:", FRONTEND_DIR)
print("HTML EXISTS:", (FRONTEND_DIR / "index.html").is_file())
print("CSS EXISTS:", (FRONTEND_DIR / "style.css").is_file())
print("JS EXISTS:", (FRONTEND_DIR / "script.js").is_file())
print("MODEL EXISTS:", MODEL_PATH.is_file())
print("========================================\n")


if not FRONTEND_DIR.is_dir():
    raise RuntimeError(f"Frontend folder not found: {FRONTEND_DIR}")


# CAMERA SERVICE
class CameraService:

    def __init__(self):

        self.board = DrawingBoard()

        self.camera = None
        self.tracker = None
        self.thread = None

        self.stop_event = Event()

        self.frame_lock = Lock()
        self.status_lock = Lock()

        self.latest_frame = self.placeholder()

        self.status = "Starting"
        self.error = None

        self.hand_detected = False
        self.current_gesture = "idle"

        # Finger cursor position
        self.cursor_x = None
        self.cursor_y = None

    # PLACEHOLDER FRAME
    def placeholder(self):

        frame = np.zeros((675, 900, 3), dtype=np.uint8)
        frame[:] = (18, 24, 40)

        cv2.putText(
            frame,
            "Starting camera...",
            (35, 340),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (220, 225, 240),
            2
        )

        return frame

    # UPDATE STATUS
    def update_status(self, status, error=None):

        with self.status_lock:
            self.status = status
            self.error = error

    # START CAMERA
    def start(self):

        if self.thread and self.thread.is_alive():
            return

        self.stop_event.clear()

        self.thread = Thread(
            target=self.run,
            daemon=True,
            name="AirBoardCameraThread"
        )

        self.thread.start()

    # CAMERA PROCESSING
    def run(self):

        try:

            print("Loading MediaPipe hand tracker...")

            self.tracker = HandTracker(MODEL_PATH)

            print("Opening webcam...")

            self.camera = cv2.VideoCapture(0)

            if not self.camera.isOpened():
                raise RuntimeError("Unable to open webcam.")

            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

            self.update_status("Camera connected")

            print("AI Air Board camera started successfully.")

            while not self.stop_event.is_set():

                success, frame = self.camera.read()

                if not success:
                    time.sleep(0.01)
                    continue

                # Mirror webcam
                frame = cv2.flip(frame, 1)

                # Hand tracking
                annotated, landmarks = self.tracker.process(frame)

                # Gesture recognition
                gesture = recognize_gesture(landmarks)

                # Update hand information
                with self.status_lock:

                    self.hand_detected = landmarks is not None
                    self.current_gesture = gesture

                    if landmarks is not None:

                        self.cursor_x = landmarks[8].x
                        self.cursor_y = landmarks[8].y

                    else:

                        self.cursor_x = None
                        self.cursor_y = None

                # Drawing logic
                if landmarks is not None:

                    index_finger = landmarks[8]

                    if gesture in ["draw", "erase"]:

                        self.board.add_point(
                            index_finger.x,
                            index_finger.y,
                            gesture
                        )

                    else:
                        self.board.end_stroke()

                else:
                    self.board.end_stroke()

                # Webcam gesture information
                cv2.putText(
                    annotated,
                    f"Gesture: {gesture.upper()}",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (46, 213, 115),
                    2
                )

                hand_text = (
                    "Hand Detected"
                    if landmarks is not None
                    else "No Hand Detected"
                )

                cv2.putText(
                    annotated,
                    hand_text,
                    (20, 70),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0) if landmarks is not None else (0, 0, 255),
                    2
                )

                # Update webcam frame
                with self.frame_lock:
                    self.latest_frame = annotated.copy()

        except Exception as error:

            print("CAMERA ERROR:", error)
            self.update_status("Error", str(error))

        finally:

            if self.camera is not None:
                self.camera.release()
                self.camera = None

            if self.tracker is not None:

                try:
                    self.tracker.close()
                except Exception as error:
                    print("TRACKER CLOSE ERROR:", error)

                self.tracker = None

            if self.error is None:
                self.update_status("Stopped")

    # STOP CAMERA
    def stop(self):

        self.stop_event.set()

        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=5)

    # CAMERA FRAME
    def get_camera_frame(self):

        with self.frame_lock:
            frame = self.latest_frame.copy()

        success, encoded = cv2.imencode(".jpg", frame)

        return encoded.tobytes() if success else b""

    # DRAWING BOARD FRAME
    def get_board_frame(self):

        board = self.board.render()

        height, width = board.shape[:2]

        with self.status_lock:

            x = self.cursor_x
            y = self.cursor_y
            gesture = self.current_gesture
            hand_detected = self.hand_detected

        # Draw finger cursor
        if hand_detected and x is not None and y is not None:

            center_x = int(x * width)
            center_y = int(y * height)

            if gesture == "erase":
                cursor_color = (0, 80, 255)

            elif gesture == "draw":
                cursor_color = (46, 213, 115)

            else:
                cursor_color = (255, 255, 255)

            # Outer glow
            cv2.circle(
                board,
                (center_x, center_y),
                17,
                cursor_color,
                2,
                cv2.LINE_AA
            )

            # Inner dot
            cv2.circle(
                board,
                (center_x, center_y),
                4,
                cursor_color,
                -1,
                cv2.LINE_AA
            )

        success, encoded = cv2.imencode(".jpg", board)

        return encoded.tobytes() if success else b""

    # STATUS
    def get_status(self):

        with self.status_lock:

            return {
                "status": self.status,
                "error": self.error,
                "hand_detected": self.hand_detected,
                "gesture": self.current_gesture
            }


# GLOBAL SERVICE
service = CameraService()


# FASTAPI LIFESPAN
@asynccontextmanager
async def lifespan(app: FastAPI):

    print("\nStarting AI Air Board...")

    service.start()

    yield

    print("\nStopping AI Air Board...")

    service.stop()


# FASTAPI APPLICATION
app = FastAPI(
    title="AI Air Board",
    description="Real-Time Hand Gesture Drawing System",
    version="1.2.0",
    lifespan=lifespan
)


# STATIC FILES
app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR), check_dir=True),
    name="static"
)


# HOME PAGE
@app.get("/")
def home():

    return FileResponse(
        FRONTEND_DIR / "index.html",
        media_type="text/html"
    )


# VIDEO STREAM
def video_stream(get_frame):

    while True:

        frame = get_frame()

        if frame:

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + frame +
                b"\r\n"
            )

        time.sleep(0.04)


@app.get("/api/camera-feed")
def camera_feed():

    return StreamingResponse(
        video_stream(service.get_camera_frame),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.get("/api/board-feed")
def board_feed():

    return StreamingResponse(
        video_stream(service.get_board_frame),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


# STATUS API
@app.get("/api/status")
def status():

    return service.get_status()


# COLOR API
class ColorRequest(BaseModel):
    color: str


@app.post("/api/color")
def change_color(request: ColorRequest):

    try:

        service.board.set_color(request.color)

        return {
            "message": "Color updated successfully",
            "color": request.color
        }

    except ValueError as error:

        raise HTTPException(status_code=400, detail=str(error))


# TOOL API
class ToolRequest(BaseModel):
    tool: str


@app.post("/api/tool")
def change_tool(request: ToolRequest):

    try:

        service.board.set_tool(request.tool)

        return {
            "message": "Tool updated successfully",
            "tool": request.tool
        }

    except ValueError as error:

        raise HTTPException(status_code=400, detail=str(error))


# UNDO API
@app.post("/api/undo")
def undo():

    service.board.undo()

    return {"message": "Last stroke removed"}


# CLEAR API
@app.post("/api/clear")
def clear():

    service.board.clear()

    return {"message": "Drawing board cleared"}


# SAVE DRAWING API
@app.post("/api/save")
def save_drawing():

    filename = f"air_board_{uuid4().hex[:10]}.png"

    output_path = SAVE_DIR / filename

    try:

        service.board.save(output_path)

    except (OSError, ValueError) as error:

        raise HTTPException(status_code=500, detail=str(error))

    return FileResponse(
        output_path,
        media_type="image/png",
        filename=filename
    )