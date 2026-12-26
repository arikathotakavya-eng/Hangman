import math
import tkinter as tk
from theme import (
    WOOD_COLOR, GROUND_COLOR, ROPE_COLOR, EYE_COLOR, MUSTARD_COLOR,
    CLAY_COLOR, CLAY_DARK_COLOR, CLAY_SHADE_COLOR,
)


def ellipse_points(cx, cy, rx, ry, steps=28):
    """Returns points around an ellipse (so that we can rotate it later)."""
    points = []
    for i in range(steps):
        angle = 2 * math.pi * i / steps
        points.append((cx + rx * math.cos(angle), cy + ry * math.sin(angle)))
    return points


def rounded_points(x1, y1, x2, y2, r):
    """Returns points of a rectangle with rounded corners (use with smooth=True)."""
    return [
        (x1 + r, y1), (x1 + r, y1), (x2 - r, y1), (x2 - r, y1),
        (x2, y1), (x2, y1 + r), (x2, y1 + r),
        (x2, y2 - r), (x2, y2 - r), (x2, y2),
        (x2 - r, y2), (x2 - r, y2), (x1 + r, y2), (x1 + r, y2),
        (x1, y2), (x1, y2 - r), (x1, y2 - r),
        (x1, y1 + r), (x1, y1 + r), (x1, y1),
    ]


class HangmanDrawing:
    """Draws the gallows and the clay cowboy, one stage per wrong guess.
    When the game is lost, the cowboy swings on the rope."""

    WIDTH = 220     # size of the basic drawing board
    HEIGHT = 200
    ANCHOR = (140, 20)    # the place where the rope is tied to the beam

    # Which body parts appear with each wrong guess (6 guesses in total)
    # Part numbers: 0 rope, 1 hat, 2 head, 3 torso, 4/5 arms, 6/7 legs
    STAGES = [
        [0, 1],   # 1st wrong guess: rope and hat
        [2],      # 2nd: head
        [3],      # 3rd: torso
        [4, 5],   # 4th: both arms
        [6],      # 5th: left leg
        [7],      # 6th: right leg
    ]

    # The order in which parts are painted (back to front)
    PAINT_ORDER = [6, 7, 3, 4, 5, 2, 1, 0]

    # The joints that arms and legs swing around
    JOINTS = {4: (127, 96), 5: (153, 96), 6: (133, 132), 7: (147, 132)}

    # How late each arm and leg follows the body (in seconds)
    LAGS = {4: 0.16, 5: 0.22, 6: 0.20, 7: 0.28}

    def __init__(self, parent, bg_color, scale=1.4):
        self.scale = scale
        self.job = None          # the swing animation that is waiting to run
        self.swing_frame = 0
        self.canvas = tk.Canvas(
            parent,
            width=int(self.WIDTH * scale), height=int(self.HEIGHT * scale),
            bg=bg_color, highlightthickness=0,
        )

    # =================================================
    #  Normal drawing
    # =================================================
    def draw(self, wrong_attempts):
        """Draws the gallows and as many stages as wrong guesses."""
        self.cancel()            # stop any old animation
        self.canvas.delete("all")
        self.draw_gallows()
        self.draw_man(wrong_attempts)

    def draw_gallows(self):
        c = self.canvas
        s = self.scale

        # Ground
        c.create_rectangle(
            0, 187 * s, self.WIDTH * s, self.HEIGHT * s,
            fill=GROUND_COLOR, outline="",
        )

        # Wooden gallows
        for x1, y1, x2, y2, width in [
            (20, 185, 120, 185, 8),    # base
            (50, 185, 50, 14, 8),      # pole
            (50, 18, 160, 18, 8),      # top beam
            (50, 62, 94, 18, 5),       # diagonal support
        ]:
            c.create_line(
                x1 * s, y1 * s, x2 * s, y2 * s,
                width=width, fill=WOOD_COLOR, capstyle="round",
            )

    def draw_man(self, count, angle=0.0, lag_angles=None, dead=False):
        """Draws the body parts of the first 'count' wrong guesses.
        angle: how much the whole body is swung (degrees).
        lag_angles: the late angles of arms and legs, so they trail behind."""
        self.canvas.delete("man")

        # Which body parts are visible after 'count' wrong guesses?
        visible = []
        for stage in self.STAGES[:count]:
            visible.extend(stage)

        for index in self.PAINT_ORDER:
            if index not in visible:
                continue

            # Arms and legs swing a little extra around their joints
            extra = 0.0
            if lag_angles is not None and index in self.JOINTS:
                extra = (lag_angles[index] - angle) * 1.5

            for kind, points, options in self.part_shapes(index, dead):
                if extra != 0:
                    points = self.rotate(points, extra, self.JOINTS[index])
                points = self.rotate(points, angle, self.ANCHOR)
                self.add_shape(kind, points, options)

    # =================================================
    #  The shapes of each body part
    # =================================================
    def part_shapes(self, index, dead):
        """Returns the shapes of one body part (basic 220 x 200 board).
        Each shape is: (kind, points, options)."""
        clay = {"fill": CLAY_COLOR, "outline": CLAY_DARK_COLOR, "width": 2}
        shade = {"fill": CLAY_SHADE_COLOR, "outline": CLAY_DARK_COLOR, "width": 2}

        if index == 0:   # the rope
            shapes = [("line", [(140, 20), (140, 42)], {"fill": ROPE_COLOR, "width": 5})]
            for y in (24, 30, 36):   # small marks, like a twisted rope
                shapes.append(
                    ("line", [(137, y), (143, y + 3)], {"fill": CLAY_SHADE_COLOR, "width": 1})
                )
            return shapes

        if index == 1:   # the hat
            crown = [(129, 62), (131, 44), (140, 40), (149, 44), (151, 62)]
            return [
                ("polygon", crown, clay),
                ("line", [(130, 54), (150, 54)], {"fill": CLAY_SHADE_COLOR, "width": 4}),
                ("polygon", ellipse_points(140, 62, 25, 6), clay),
            ]

        if index == 2:   # the head
            shapes = [
                ("polygon", ellipse_points(127, 77, 3, 4, 12), clay),    # ears
                ("polygon", ellipse_points(153, 77, 3, 4, 12), clay),
                ("polygon", ellipse_points(140, 76, 13, 14), clay),      # face
                ("polygon", ellipse_points(140, 79, 2, 2.5, 10),
                 {"fill": CLAY_DARK_COLOR, "outline": ""}),              # nose
            ]
            if dead:   # X eyes
                for eye_x in (135, 145):
                    shapes.append(("line", [(eye_x - 3, 72), (eye_x + 3, 78)],
                                   {"fill": EYE_COLOR, "width": 2}))
                    shapes.append(("line", [(eye_x + 3, 72), (eye_x - 3, 78)],
                                   {"fill": EYE_COLOR, "width": 2}))
            else:      # normal eyes
                for eye_x in (135, 145):
                    shapes.append(("polygon", ellipse_points(eye_x, 75, 1.8, 1.8, 8),
                                   {"fill": EYE_COLOR, "outline": ""}))
            mustache = [(132, 83), (140, 81), (148, 83), (145, 86), (140, 84), (135, 86)]
            shapes.append(("polygon", mustache,
                           {"fill": CLAY_SHADE_COLOR, "outline": "", "smooth": True}))
            return shapes

        if index == 3:   # the torso
            return [
                ("polygon", rounded_points(126, 90, 154, 132, 7),
                 {"fill": CLAY_COLOR, "outline": CLAY_DARK_COLOR, "width": 2, "smooth": True}),
                ("line", [(127, 122), (153, 122)], {"fill": CLAY_SHADE_COLOR, "width": 5}),   # belt
                ("polygon", [(137, 119), (143, 119), (143, 125), (137, 125)],
                 {"fill": MUSTARD_COLOR, "outline": CLAY_DARK_COLOR, "width": 1}),            # buckle
                ("polygon", ellipse_points(140, 100, 1.8, 1.8, 8),
                 {"fill": CLAY_SHADE_COLOR, "outline": ""}),                                  # buttons
                ("polygon", ellipse_points(140, 109, 1.8, 1.8, 8),
                 {"fill": CLAY_SHADE_COLOR, "outline": ""}),
            ]

        if index in (4, 5):   # left arm, right arm
            if index == 4:
                shoulder, hand = (127, 96), (118, 126)
            else:
                shoulder, hand = (153, 96), (162, 126)
            return [
                ("line", [shoulder, hand], {"fill": CLAY_DARK_COLOR, "width": 14}),
                ("line", [shoulder, hand], {"fill": CLAY_COLOR, "width": 10}),
                ("polygon", ellipse_points(hand[0], hand[1] + 2, 5, 5), clay),
            ]

        if index in (6, 7):   # left leg, right leg
            if index == 6:
                hip, ankle, boot_x = (133, 132), (130, 166), 124
            else:
                hip, ankle, boot_x = (147, 132), (150, 166), 156
            return [
                ("line", [hip, ankle], {"fill": CLAY_DARK_COLOR, "width": 15}),
                ("line", [hip, ankle], {"fill": CLAY_COLOR, "width": 11}),
                ("polygon", ellipse_points(boot_x, 171, 10, 6), shade),   # boot
            ]

        return []

    # =================================================
    #  Helpers: rotating and drawing shapes
    # =================================================
    def rotate(self, points, degrees, pivot):
        """Turns points around a pivot point by some degrees."""
        radians = math.radians(degrees)
        cos_a = math.cos(radians)
        sin_a = math.sin(radians)
        pivot_x, pivot_y = pivot

        turned = []
        for x, y in points:
            dx = x - pivot_x
            dy = y - pivot_y
            turned.append((
                pivot_x + dx * cos_a - dy * sin_a,
                pivot_y + dx * sin_a + dy * cos_a,
            ))
        return turned

    def add_shape(self, kind, points, options):
        """Draws one shape on the canvas (and makes it bigger by 'scale')."""
        coords = []
        for x, y in points:
            coords.append(x * self.scale)
            coords.append(y * self.scale)

        if kind == "polygon":
            self.canvas.create_polygon(coords, tags="man", **options)
        else:
            self.canvas.create_line(
                coords, tags="man", capstyle="round", joinstyle="round", **options
            )

    # =================================================
    #  The swinging animation (when the game is lost)
    # =================================================
    def swing_angle(self, t):
        """The angle of the body (in degrees) after t seconds.
        It swings left and right, and slowly gets smaller."""
        return 16 * math.exp(-t / 3.0) * math.sin(2 * math.pi * t / 2.6)

    def start_swing(self):
        """The man swings on the rope, like a lifeless puppet."""
        self.cancel()
        self.swing_frame = 0
        self.swing_step()

    def swing_step(self):
        t = self.swing_frame * 0.04          # time in seconds
        if t > 12:                            # after 12 seconds he stops
            self.job = None
            return

        angle = self.swing_angle(t)
        lag_angles = {}
        for index, lag in self.LAGS.items():
            lag_angles[index] = self.swing_angle(max(0, t - lag))

        self.draw_man(len(self.STAGES), angle, lag_angles, dead=True)

        self.swing_frame += 1
        self.job = self.canvas.after(40, self.swing_step)

    def cancel(self):
        """Stops an animation that is waiting to run."""
        if self.job is not None:
            self.canvas.after_cancel(self.job)
            self.job = None