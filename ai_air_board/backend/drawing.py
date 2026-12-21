import cv2
import numpy as np
import threading


class DrawingBoard:

    def __init__(self, width=900, height=675):

        self.width = width

        self.height = height

        self.background = (8, 13, 25)

        self.color = (255, 255, 255)

        self.brush_size = 10

        self.eraser_size = 200

        self.strokes = []

        self.current_stroke = None

        self.lock = threading.RLock()


    # COLOR SELECTION
    def set_color(self, hex_color):

        value = hex_color.lstrip("#")

        if len(value) != 6:
            raise ValueError("Invalid color")

        red = int(value[0:2], 16)

        green = int(value[2:4], 16)

        blue = int(value[4:6], 16)

        with self.lock:

            self.color = (blue, green, red)

            self.current_stroke = None


    # TOOL SELECTION
    def set_tool(self, tool):

        if tool not in ["draw", "erase"]:
            raise ValueError("Invalid drawing tool")

        with self.lock:

            self.tool = tool

            self.current_stroke = None


    # ADD DRAWING POINT
    def add_point(self, x, y, gesture):

        if gesture not in ["draw", "erase"]:

            self.current_stroke = None

            return


        x = max(
            0,
            min(self.width - 1, int(x * self.width))
        )

        y = max(
            0,
            min(self.height - 1, int(y * self.height))
        )


        with self.lock:

            if (
                self.current_stroke is None
                or self.current_stroke["tool"] != gesture
            ):

                self.current_stroke = {

                    "tool": gesture,

                    "color": self.color,

                    "points": []

                }

                self.strokes.append(self.current_stroke)


            self.current_stroke["points"].append((x, y))


    # END STROKE
    def end_stroke(self):

        with self.lock:

            self.current_stroke = None


    # UNDO
    def undo(self):

        with self.lock:

            if self.strokes:

                self.strokes.pop()

            self.current_stroke = None


    # CLEAR BOARD
    def clear(self):

        with self.lock:

            self.strokes.clear()

            self.current_stroke = None


    # RENDER CANVAS
    def render(self):

        with self.lock:

            canvas = np.zeros(

                (self.height, self.width, 3),

                dtype=np.uint8

            )

            canvas[:] = self.background


            for stroke in self.strokes:

                points = stroke["points"]

                if not points:
                    continue


                color = (

                    self.background

                    if stroke["tool"] == "erase"

                    else stroke["color"]

                )


                thickness = (

                    self.eraser_size

                    if stroke["tool"] == "erase"

                    else self.brush_size

                )


                if len(points) == 1:

                    cv2.circle(

                        canvas,

                        points[0],

                        thickness // 2,

                        color,

                        -1

                    )

                else:

                    for start, end in zip(
                        points[:-1],
                        points[1:]
                    ):

                        cv2.line(

                            canvas,

                            start,

                            end,

                            color,

                            thickness,

                            cv2.LINE_AA

                        )


            return canvas

    # SAVE DRAWING
    def save(self, output_path):

        image = self.render()

        success = cv2.imwrite(
            str(output_path),
            image
        )

        if not success:

            raise OSError("Unable to save drawing")