# ✋ AI Air Board – Real-Time Hand Gesture Drawing System

AI Air Board is a real-time computer vision project that allows users to draw in the air using hand gestures.

The system uses **Python, OpenCV, and MediaPipe** to detect hand landmarks, recognize gestures, and convert finger movements into digital drawings.

It also provides a web-based interface built with HTML, CSS, and JavaScript, powered by a FastAPI backend.

## 🚀 Features

- Real-time hand tracking using MediaPipe.
- Air drawing using the index finger.
- Gesture-based drawing and erasing.
- Real-time camera feed.
- Live drawing board preview.
- Multiple drawing colors.
- Custom color selection.
- Manual drawing and eraser tools.
- Undo drawing functionality.
- Clear drawing board.
- Save drawings as PNG images.
- Mouse cursor and fingertip cursor visualization.
- Professional dark-themed web interface.

## 🛠️ Technologies Used

### Backend
- Python
- FastAPI
- OpenCV
- MediaPipe
- NumPy
- Uvicorn

### Frontend
- HTML
- CSS
- JavaScript

### Computer Vision
- MediaPipe Hand Landmarker
- Hand Landmark Detection
- Hand Gesture Recognition

## 📁 Project Structure

```text
ai_air_board/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── hand_tracking.py
│   ├── gesture_recognition.py
│   └── drawing.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── models/
│   └── hand_landmarker.task
│
├── saved_drawings/
│
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd ai_air_board
```

### 3. Create a Conda Environment (Optional)

```bash
conda create -n air_board_env python=3.11
```

Activate the environment:

```bash
conda activate air_board_env
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Download the MediaPipe Model

Download the MediaPipe Hand Landmarker model:

[MediaPipe Hand Landmarker Model](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task)

Place the downloaded model inside the `models` folder.

The final model path should be:

```text
models/hand_landmarker.task
```

### 6. Run the Application

From the project root directory, execute:

```bash
python -m uvicorn backend.main:app --reload
```

### 7. Open the Application

Open your browser and visit:

```text
http://127.0.0.1:8000
```

Allow camera access when your browser requests permission.

## 🖐️ Hand Gesture Controls

| Hand Gesture | Action |
|---|---|
| Index finger up | Draw |
| Four fingers up | Erase |
| Other gestures | Idle |

### Drawing Controls

- Select different colors from the toolbar.
- Use the manual drawing tool.
- Use the manual eraser tool.
- Undo the previous drawing action.
- Clear the entire drawing board.
- Save your drawing as a PNG image.

## 🔌 API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Load the frontend |
| `/api/camera-feed` | GET | Real-time camera stream |
| `/api/board-feed` | GET | Real-time drawing board stream |
| `/api/status` | GET | Get hand tracking and application status |
| `/api/color` | POST | Change drawing color |
| `/api/tool` | POST | Change drawing tool |
| `/api/undo` | POST | Undo the last drawing action |
| `/api/clear` | POST | Clear the drawing board |
| `/api/save` | POST | Save the drawing |

## 🧠 How It Works

1. OpenCV captures live video from the webcam.
2. MediaPipe detects the user's hand and identifies hand landmarks.
3. The gesture recognition module identifies the current hand gesture.
4. The index finger position is used to control the drawing.
5. The drawing module converts finger movements into digital strokes.
6. FastAPI provides the camera and drawing board streams to the frontend.
7. The frontend displays the live camera feed and drawing board.

## 📸 Output

The application provides:

- Live webcam feed.
- Real-time hand tracking.
- Gesture-based air drawing.
- Live drawing board visualization.
- Interactive drawing controls.

## 🔮 Future Improvements

- Support for multiple-hand tracking.
- More hand gesture commands.
- Shape recognition.
- Text recognition.
- Voice commands.
- AI-powered drawing assistance.

## 👨‍💻 Author

**Dinuka Samarakoon**

Aspiring AI Engineer | Computer Vision | Machine Learning | Deep Learning

## ⭐ Acknowledgements

- [Google MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker)
- [OpenCV](https://opencv.org/)
- [FastAPI](https://fastapi.tiangolo.com/)

---

If you find this project interesting, consider giving the repository a ⭐ on GitHub!