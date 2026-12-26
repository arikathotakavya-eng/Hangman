import tkinter as tk
from theme import (
    SKY_TOP_COLOR, SKY_BOTTOM_COLOR, CLOUD_COLOR,
    MESA_FAR_COLOR, MESA_NEAR_COLOR,
    SAND_LIGHT_COLOR, SAND_MID_COLOR, SAND_DARK_COLOR,
    ROCK_DARK_COLOR, ROCK_LIGHT_COLOR, TREE_COLOR,
    CACTUS_COLOR, CACTUS_DARK_COLOR, CACTUS_LIGHT_COLOR,
    GRASS_COLOR, BIRD_COLOR,
    WOOD_COLOR, WOOD_DARK_COLOR, ROPE_COLOR, ROPE_DARK_COLOR, SHADOW_COLOR,
    PARCHMENT_COLOR, INK_COLOR, BRICK_COLOR,
)

FONT_TITLE = "Rockwell"


def blend(color1, color2, fraction):
    """Mixes two colors. fraction 0 gives color1 and 1 gives color2."""
    red1, green1, blue1 = int(color1[1:3], 16), int(color1[3:5], 16), int(color1[5:7], 16)
    red2, green2, blue2 = int(color2[1:3], 16), int(color2[3:5], 16), int(color2[5:7], 16)
    red = int(red1 + (red2 - red1) * fraction)
    green = int(green1 + (green2 - green1) * fraction)
    blue = int(blue1 + (blue2 - blue1) * fraction)
    return "#{:02x}{:02x}{:02x}".format(red, green, blue)


def flatten(points):
    """Turns [(x1, y1), (x2, y2)] into [x1, y1, x2, y2]."""
    flat = []
    for x, y in points:
        flat.append(x)
        flat.append(y)
    return flat


class DesertScene:
    """Draws a Western desert picture on a canvas, using only shapes."""

    HORIZON = 430   # where the sky meets the sand

    def __init__(self, parent, width=900, height=600):
        self.width = width
        self.height = height
        self.canvas = tk.Canvas(
            parent, width=width, height=height,
            highlightthickness=0, bd=0,
        )

    # =================================================
    #  The two complete scenes
    # =================================================
    def draw_start_scene(self):
        """The big scene for the name page."""
        self.draw_background()
        self.draw_tree()
        self.draw_rocks()
        self.cactus(238, 566, 120, 18)
        self.cactus(668, 572, 100, 16)
        self.barrel_cactus(858, 580, 24)
        for x, y in [(40, 592), (205, 596), (610, 594), (880, 596)]:
            self.grass(x, y)
        self.draw_poster(712, 318)
        self.draw_birds([(655, 105, 14), (710, 135, 11), (760, 88, 10)])
        self.draw_sign(270, 58, 360, 100, "HANGMAN", 40)

    def draw_game_scene(self):
        """A simpler scene for the game page (cards cover most of it)."""
        self.draw_background()
        self.cactus(95, 590, 105, 15)
        self.barrel_cactus(330, 588, 20)
        for x, y in [(210, 594), (440, 596), (640, 596), (830, 594)]:
            self.grass(x, y)
        self.draw_birds([(240, 38, 12), (285, 62, 9), (690, 34, 12), (735, 58, 9)])
        self.draw_sign(340, 16, 220, 56, "HANGMAN", 22)

    # =================================================
    #  Background: sky, clouds, mesas, sand
    # =================================================
    def draw_background(self):
        self.draw_sky()
        self.cloud(120, 60, 0.9)
        self.cloud(640, 50, 0.8)
        self.cloud(820, 95, 0.9)
        self.draw_mesas()
        self.draw_ground()

    def draw_sky(self):
        """A sky that slowly changes color from top to bottom."""
        c = self.canvas
        for y in range(0, self.HORIZON + 40, 4):
            fraction = min(1.0, y / self.HORIZON)
            color = blend(SKY_TOP_COLOR, SKY_BOTTOM_COLOR, fraction)
            c.create_rectangle(0, y, self.width, y + 4, fill=color, outline=color)

    def cloud(self, x, y, size=1.0):
        """A cloud made of 4 overlapping ovals."""
        puffs = [(0, 0, 55, 16), (-32, 6, 32, 13), (34, 6, 36, 14), (6, -9, 30, 15)]
        for dx, dy, rx, ry in puffs:
            cx = x + dx * size
            cy = y + dy * size
            self.canvas.create_oval(
                cx - rx * size, cy - ry * size,
                cx + rx * size, cy + ry * size,
                fill=CLOUD_COLOR, outline="",
            )

    def draw_mesas(self):
        """Flat-topped rock hills far away."""
        h = self.HORIZON
        far = [
            [(250, h), (285, h - 40), (390, h - 40), (425, h)],
            [(520, h), (545, h - 30), (660, h - 30), (700, h)],
            [(760, h), (790, h - 48), (870, h - 48), (905, h)],
            [(-5, h), (30, h - 28), (130, h - 28), (170, h)],
        ]
        near = [
            [(420, h + 6), (455, h - 18), (540, h - 18), (580, h + 6)],
            [(120, h + 6), (150, h - 14), (230, h - 14), (265, h + 6)],
        ]
        for points in far:
            self.canvas.create_polygon(flatten(points), fill=MESA_FAR_COLOR, outline="")
        for points in near:
            self.canvas.create_polygon(flatten(points), fill=MESA_NEAR_COLOR, outline="")

    def draw_ground(self):
        """Three layers of sand, getting darker towards the front."""
        c = self.canvas
        c.create_rectangle(
            0, self.HORIZON - 2, self.width, self.height,
            fill=SAND_LIGHT_COLOR, outline="",
        )
        c.create_polygon(
            flatten([(-60, 475), (150, 450), (350, 478), (600, 455),
                     (960, 485), (960, 700), (-60, 700)]),
            smooth=True, fill=SAND_MID_COLOR, outline="",
        )
        c.create_polygon(
            flatten([(-60, 545), (250, 525), (500, 550), (750, 528),
                     (960, 548), (960, 700), (-60, 700)]),
            smooth=True, fill=SAND_DARK_COLOR, outline="",
        )

    # =================================================
    #  Things in the scene
    # =================================================
    def draw_tree(self):
        """A dry tree without leaves."""
        branches = [
            ([(70, 470), (92, 330), (84, 230), (100, 150)], 18),   # trunk
            ([(90, 250), (150, 205), (225, 195)], 10),             # long branch
            ([(150, 205), (172, 150), (195, 128)], 6),
            ([(88, 270), (45, 225), (14, 205)], 8),                # left branch
            ([(195, 197), (215, 165)], 4),
        ]
        for points, width in branches:
            self.canvas.create_line(
                flatten(points), width=width, fill=TREE_COLOR,
                smooth=True, capstyle="round", joinstyle="round",
            )

    def draw_rocks(self):
        c = self.canvas
        c.create_polygon(
            flatten([(-10, 330), (50, 292), (110, 330), (150, 400),
                     (215, 450), (230, 540), (-10, 560)]),
            fill=ROCK_DARK_COLOR, outline="",
        )
        c.create_polygon(
            flatten([(-10, 345), (45, 310), (95, 345), (60, 420), (-10, 440)]),
            fill=ROCK_LIGHT_COLOR, outline="",
        )
        c.create_oval(120, 470, 260, 570, fill="#A5603B", outline="")
        c.create_oval(30, 500, 150, 580, fill=ROCK_LIGHT_COLOR, outline="")

    def cactus(self, x, base_y, height, thickness=18):
        """A tall cactus with two arms, made of thick round lines."""
        c = self.canvas
        t = thickness
        arm = t * 0.6
        top_y = base_y - height

        left_y1 = base_y - height * 0.40
        left_y2 = base_y - height * 0.72
        right_y1 = base_y - height * 0.30
        right_y2 = base_y - height * 0.58

        shapes = [
            ([(x, base_y), (x, top_y)], t),
            ([(x, left_y1), (x - t * 1.8, left_y1), (x - t * 1.8, left_y2)], arm),
            ([(x, right_y1), (x + t * 1.8, right_y1), (x + t * 1.8, right_y2)], arm),
        ]
        for points, width in shapes:      # dark outline first
            c.create_line(
                flatten(points), width=width + 5, fill=CACTUS_DARK_COLOR,
                capstyle="round", joinstyle="round",
            )
        for points, width in shapes:      # green body on top
            c.create_line(
                flatten(points), width=width, fill=CACTUS_COLOR,
                capstyle="round", joinstyle="round",
            )
        # a light stripe to look 3D
        c.create_line(
            x - t * 0.2, base_y - 6, x - t * 0.2, top_y + 6,
            width=2, fill=CACTUS_LIGHT_COLOR, capstyle="round",
        )

    def barrel_cactus(self, x, base_y, radius):
        """A round cactus with a small pink flower."""
        c = self.canvas
        top = base_y - radius * 2
        c.create_oval(
            x - radius, top, x + radius, base_y,
            fill=CACTUS_COLOR, outline=CACTUS_DARK_COLOR, width=3,
        )
        for offset in (-0.5, 0, 0.5):
            c.create_line(
                x + radius * offset, top + 5, x + radius * offset, base_y - 5,
                width=2, fill=CACTUS_DARK_COLOR,
            )
        c.create_oval(x - 5, top - 4, x + 5, top + 5, fill="#E4577B", outline="")

    def grass(self, x, base_y):
        """A small bunch of dry grass."""
        for dx, h in [(-16, 30), (-8, 42), (0, 50), (8, 40), (16, 28)]:
            self.canvas.create_line(
                x, base_y, x + dx, base_y - h,
                width=2, fill=GRASS_COLOR, capstyle="round",
            )

    def bird(self, x, y, size):
        """A flying bird, drawn as a wavy 'm' shape."""
        s = size
        self.canvas.create_line(
            x, y, x + s * 0.5, y - s * 0.45, x + s, y,
            x + s * 1.5, y - s * 0.45, x + s * 2, y,
            width=3, fill=BIRD_COLOR, smooth=True, capstyle="round",
        )

    def draw_birds(self, birds):
        for x, y, size in birds:
            self.bird(x, y, size)

    def draw_poster(self, x, y):
        """A wanted poster on a wooden post."""
        c = self.canvas

        # the post
        c.create_line(x + 55, y + 120, x + 55, y + 245, width=14, fill=WOOD_DARK_COLOR)

        # the paper
        self.rounded_rectangle(
            x, y, x + 110, y + 150, 4,
            fill=PARCHMENT_COLOR, outline=WOOD_DARK_COLOR, width=3,
        )
        c.create_text(
            x + 55, y + 22, text="WANTED",
            font=(FONT_TITLE, 16, "bold"), fill=BRICK_COLOR,
        )
        c.create_text(
            x + 55, y + 40, text="DEAD OR ALIVE",
            font=(FONT_TITLE, 7, "bold"), fill=WOOD_DARK_COLOR,
        )

        # the cowboy: hat crown, face, hat brim, bandana, eyes
        c.create_rectangle(
            x + 38, y + 34, x + 72, y + 56,
            fill=WOOD_COLOR, outline=WOOD_DARK_COLOR, width=2,
        )
        c.create_oval(
            x + 37, y + 52, x + 73, y + 92,
            fill="#E8B98A", outline=WOOD_DARK_COLOR, width=2,
        )
        c.create_oval(
            x + 22, y + 50, x + 88, y + 62,
            fill=WOOD_COLOR, outline=WOOD_DARK_COLOR, width=2,
        )
        c.create_polygon(
            flatten([(x + 38, y + 76), (x + 72, y + 76), (x + 55, y + 98)]),
            fill=BRICK_COLOR, outline=WOOD_DARK_COLOR,
        )
        c.create_oval(x + 47, y + 69, x + 51, y + 73, fill=INK_COLOR, outline="")
        c.create_oval(x + 59, y + 69, x + 63, y + 73, fill=INK_COLOR, outline="")

        c.create_text(
            x + 55, y + 126, text="$500 REWARD",
            font=(FONT_TITLE, 10, "bold"), fill=BRICK_COLOR,
        )

    def draw_sign(self, x, y, width, height, text, font_size):
        """A wooden board hanging from two ropes."""
        c = self.canvas

        # ropes (dark outline, then light rope on top)
        for rope_x in (x + 28, x + width - 28):
            c.create_line(rope_x, 0, rope_x, y + 6, width=7, fill=ROPE_DARK_COLOR)
            c.create_line(rope_x, 0, rope_x, y + 6, width=3, fill=ROPE_COLOR)

        # shadow and board
        self.rounded_rectangle(
            x + 4, y + 6, x + width + 4, y + height + 6, 10,
            fill=SHADOW_COLOR, outline="",
        )
        self.rounded_rectangle(
            x, y, x + width, y + height, 10,
            fill=WOOD_COLOR, outline=WOOD_DARK_COLOR, width=4,
        )
        # carved border inside the board
        self.rounded_rectangle(
            x + 8, y + 8, x + width - 8, y + height - 8, 6,
            fill="", outline=WOOD_DARK_COLOR, width=2,
        )

        # nails
        for nail_x, nail_y in [(x + 14, y + 14), (x + width - 14, y + 14),
                               (x + 14, y + height - 14), (x + width - 14, y + height - 14)]:
            c.create_oval(
                nail_x - 3, nail_y - 3, nail_x + 3, nail_y + 3,
                fill=WOOD_DARK_COLOR, outline="",
            )

        # text with a small shadow
        center_x = x + width / 2
        center_y = y + height / 2
        c.create_text(
            center_x + 2, center_y + 2, text=text,
            font=(FONT_TITLE, font_size, "bold"), fill=WOOD_DARK_COLOR,
        )
        c.create_text(
            center_x, center_y, text=text,
            font=(FONT_TITLE, font_size, "bold"), fill=PARCHMENT_COLOR,
        )

    def rounded_rectangle(self, x1, y1, x2, y2, radius, **options):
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
        return self.canvas.create_polygon(points, smooth=True, **options)