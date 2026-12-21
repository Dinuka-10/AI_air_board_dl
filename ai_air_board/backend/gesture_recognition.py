def recognize_gesture(landmarks):

    if landmarks is None:
        return "idle"


    # Check whether a finger is raised
    def finger_is_up(tip, pip):

        return landmarks[tip].y < landmarks[pip].y


    # Finger detection
    index_up = finger_is_up(8, 6)

    middle_up = finger_is_up(12, 10)

    ring_up = finger_is_up(16, 14)

    pinky_up = finger_is_up(20, 18)


    # DRAW GESTURE
    if index_up and not middle_up:

        return "draw"


    # ERASER GESTURE
    if (
        index_up
        and middle_up
        and ring_up
        and pinky_up
    ):

        return "erase"


    # IDLE
    return "idle"