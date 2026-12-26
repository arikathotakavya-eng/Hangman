import tkinter as tk
from theme import INK_COLOR

# Colors of the emoji
FACE_COLOR = "#FFD23F"        # yellow
FACE_OUTLINE = "#C98A1B"
CHEEK_COLOR = "#FF9E8A"       # pink cheeks
MOUTH_COLOR = "#7A2E1D"
TONGUE_COLOR = "#E8707A"
SLEEVE_COLOR = "#2E5E8C"      # blue sleeve of the thumbs up


def rounded_rectangle(canvas, x1, y1, x2, y2, radius, **options):
    """Draws a rectangle with rounded corners."""
    points = [
        x1 + radius, y1, x1 + radius, y1,
        x2 - radius, y1, x2 - radius, y1,
        x2, y1, x2, y1 + radius, x2, y1 + radius,
        x2, y2 - radius, x2, y2 - radius, x2, y2,
        x2 - radius, y2, x2 - radius, y2,
        x1 + radius, y2, x1 + radius, y2,
        x1, y2, x1, y2 - radius, x1, y2 - radius,
        x1, y1 + radius, x1, y1 + radius, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **options)


class EmojiFace:
    """Draws a smiling face with a thumbs up, or a winking face."""

    WIDTH = 190
    HEIGHT = 110

    def __init__(self, parent, bg_color):
        self.job = None     # the wink animation that is waiting to run
        self.step = 0
        self.canvas = tk.Canvas(
            parent, width=self.WIDTH, height=self.HEIGHT,
            bg=bg_color, highlightthickness=0,
        )

    # =================================================
    #  The two emojis
    # =================================================
    def show_smile(self):
        """A big smile and a thumbs up (won without a hint)."""
        self.cancel()
        self.canvas.delete("all")
        self.draw_face(55, 55, winking=False, big_smile=True)
        self.draw_thumbs_up(118, 24)

    def show_wink(self):
        """A face that winks at us a few times (won with a hint)."""
        self.cancel()
        self.step = 0
        self.wink_step()

    def wink_step(self):
        # True = winking, False = both eyes open. It ends with a wink.
        pattern = [True, False, True, False, True]
        if self.step >= len(pattern):
            self.job = None
            return

        self.canvas.delete("all")
        self.draw_face(95, 55, winking=pattern[self.step], big_smile=False)

        self.step += 1
        self.job = self.canvas.after(550, self.wink_step)   # wait 550 milliseconds

    def cancel(self):
        """Stops the animation if it is waiting to run."""
        if self.job is not None:
            self.canvas.after_cancel(self.job)
            self.job = None

    # =================================================
    #  Drawing the parts
    # =================================================
    def draw_face(self, cx, cy, winking, big_smile):
        c = self.canvas
        r = 45

        # the face
        c.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            fill=FACE_COLOR, outline=FACE_OUTLINE, width=3,
        )

        # pink cheeks
        for side in (-1, 1):
            c.create_oval(
                cx + side * 30 - 8, cy + 6, cx + side * 30 + 8, cy + 18,
                fill=CHEEK_COLOR, outline="",
            )

        # left eye (always open)
        self.draw_open_eye(cx - 16, cy - 10)

        # right eye: closed when winking, open otherwise
        if winking:
            c.create_line(
                cx + 8, cy - 10, cx + 16, cy - 4, cx + 24, cy - 10,
                smooth=True, width=4, fill=INK_COLOR, capstyle="round",
            )
            self.draw_sparkle(cx + 54, cy - 24)
        else:
            self.draw_open_eye(cx + 16, cy - 10)

        # mouth
        if big_smile:
            c.create_arc(                                    # open mouth
                cx - 24, cy - 2, cx + 24, cy + 30,
                start=180, extent=180, style="chord",
                fill=MOUTH_COLOR, outline=INK_COLOR, width=2,
            )
            c.create_rectangle(                              # teeth
                cx - 16, cy + 14, cx + 16, cy + 19,
                fill="white", outline="",
            )
            c.create_oval(                                   # tongue
                cx - 7, cy + 21, cx + 7, cy + 28,
                fill=TONGUE_COLOR, outline="",
            )
        else:
            c.create_arc(                                    # simple smile
                cx - 24, cy - 4, cx + 24, cy + 28,
                start=200, extent=140, style="arc",
                width=4, outline=INK_COLOR,
            )

    def draw_open_eye(self, x, y):
        c = self.canvas
        c.create_oval(x - 5, y - 7, x + 5, y + 7, fill=INK_COLOR, outline="")
        c.create_oval(x - 2, y - 4, x + 1, y - 1, fill="white", outline="")   # shine

    def draw_sparkle(self, x, y):
        """A small white star next to the winking eye."""
        points = [
            x, y - 8, x + 3, y - 3, x + 8, y, x + 3, y + 3,
            x, y + 8, x - 3, y + 3, x - 8, y, x - 3, y - 3,
        ]
        self.canvas.create_polygon(
            points, fill="white", outline=FACE_OUTLINE, width=1,
        )

    def draw_thumbs_up(self, x, y):
        c = self.canvas

        # the thumb (drawn first, so the fist covers its bottom)
        rounded_rectangle(
            c, x + 20, y + 2, x + 38, y + 36, 8,
            fill=FACE_COLOR, outline=FACE_OUTLINE, width=2,
        )
        # the sleeve
        c.create_rectangle(
            x, y + 30, x + 14, y + 60,
            fill=SLEEVE_COLOR, outline=INK_COLOR, width=2,
        )
        # the fist
        rounded_rectangle(
            c, x + 14, y + 26, x + 58, y + 60, 8,
            fill=FACE_COLOR, outline=FACE_OUTLINE, width=2,
        )
        # the lines between the fingers
        for line_y in (36, 43, 50):
            c.create_line(
                x + 40, y + line_y, x + 56, y + line_y,
                fill=FACE_OUTLINE, width=2, capstyle="round",
            )