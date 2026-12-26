import math
import random
import tkinter as tk

# Colors (they come from theme.py)
from theme import (
    PARCHMENT_COLOR, WOOD_DARK_COLOR, INK_COLOR,
    GREEN_COLOR, MUSTARD_COLOR,
)

FONT = "Georgia"
NIGHT_COLOR = "#231A33"      # dark night sky, so the fireworks shine

# Colors of the emoji
FACE_COLOR = "#FFD23F"
FACE_OUTLINE = "#C98A1B"
CHEEK_COLOR = "#FF9E8A"
MOUTH_COLOR = "#7A2E1D"
TONGUE_COLOR = "#E8707A"
SLEEVE_COLOR = "#2E5E8C"
SHADOW_COLOR = "#DCC89A"

CONFETTI_COLORS = [
    "#FF4D6D", "#FFD23F", "#4CC9F0", "#6BCB77",
    "#F72585", "#B5179E", "#FF9F1C", "#FFFFFF",
]


def rounded_polygon(canvas, x1, y1, x2, y2, radius, **options):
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


# =====================================================
#  1. The animated emoji (it works like a GIF)
# =====================================================
class AnimatedEmoji:
    """An animated emoji, drawn with shapes and moved by a timer.

    mode "wink":   the face pops in, winks ONE time, and then smiles.
    mode "thumbs": the face pops in and gives a thumbs up again and again."""

    FRAME_MS = 40            # one picture every 40 milliseconds

    def __init__(self, canvas, x, y, mode):
        self.canvas = canvas
        self.x = x           # the center of the emoji
        self.y = y
        self.mode = mode
        self.frame = 0
        self.job = None

    def start(self):
        self.cancel()
        self.frame = 0
        self.step()

    def cancel(self):
        if self.job is not None:
            self.canvas.after_cancel(self.job)
            self.job = None

    def step(self):
        t = self.frame * self.FRAME_MS / 1000.0       # time in seconds
        self.canvas.delete("emoji")

        if self.mode == "wink":
            self.draw_wink(t)
        else:
            self.draw_thumbs(t)

        self.canvas.tag_raise("confetti")             # confetti stays on top
        self.frame += 1
        self.job = self.canvas.after(self.FRAME_MS, self.step)

    # ----- the two animations -----
    def pop_scale(self, t):
        """The emoji grows bigger than normal, then settles (a 'pop')."""
        if t < 0.45:
            p = t / 0.45
            return 1.15 * (1 - (1 - p) ** 3)
        if t < 0.70:
            return 1.15 - 0.15 * (t - 0.45) / 0.25
        return 1.0

    def draw_wink(self, t):
        k = self.pop_scale(t)
        bob = 0.0
        if t > 0.7:
            bob = -4 * abs(math.sin(math.pi * (t - 0.7) / 0.9))   # a small float

        cx = self.x
        cy = self.y + bob
        winking = 1.0 <= t <= 1.45                   # ONE wink only

        self.draw_shadow(cx, self.y + 58, 34 * k + bob)
        self.draw_face(cx, cy, k, wink=winking, grin=winking)

        # a big sparkle while winking, which then fades away
        if winking:
            sparkle = 10
        elif 1.45 < t < 1.95:
            sparkle = 10 * (1 - (t - 1.45) / 0.5)
        else:
            sparkle = 3 + 1.5 * math.sin(t * 6)
        self.draw_star(cx + 62 * k, cy - 30 * k, sparkle * k)
        self.draw_star(cx - 64 * k, cy - 22 * k, 3 + 1.5 * math.sin(t * 5 + 1))

    def draw_thumbs(self, t):
        k = self.pop_scale(t)
        bob = 0.0
        thumb_move = 0.0
        laugh = False
        if t > 0.7:
            bob = -5 * abs(math.sin(math.pi * t / 1.1))
            thumb_move = -10 * abs(math.sin(math.pi * t / 1.1 + 0.9))
            laugh = int(t * 2.5) % 3 == 2            # now and then: happy ^ ^ eyes

        face_x = self.x - 34
        self.draw_shadow(face_x, self.y + 58, 32 * k + bob)
        self.draw_face(face_x, self.y + bob, k * 0.95, laugh=laugh, grin=True)
        self.draw_thumb(self.x + 44, self.y + 4 + thumb_move, k)

        self.draw_star(self.x - 80 * k, self.y - 44 * k, 4 + 2 * math.sin(t * 6))
        self.draw_star(self.x + 76 * k, self.y - 46 * k, 4 + 2 * math.sin(t * 6 + 2))

    # ----- drawing the parts -----
    def draw_face(self, cx, cy, k, wink=False, laugh=False, grin=False):
        c = self.canvas
        r = 46 * k
        c.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            fill=FACE_COLOR, outline=FACE_OUTLINE, width=max(1, 3 * k), tags="emoji",
        )

        for side in (-1, 1):                          # pink cheeks
            x = cx + side * 29 * k
            y = cy + 12 * k
            c.create_oval(
                x - 8 * k, y - 5.5 * k, x + 8 * k, y + 5.5 * k,
                fill=CHEEK_COLOR, outline="", tags="emoji",
            )

        # left eye
        if laugh:
            self.eye_happy(cx - 16 * k, cy - 10 * k, k)
        else:
            self.eye_open(cx - 16 * k, cy - 10 * k, k)

        # right eye
        if wink:
            self.eye_wink(cx + 16 * k, cy - 10 * k, k)
        elif laugh:
            self.eye_happy(cx + 16 * k, cy - 10 * k, k)
        else:
            self.eye_open(cx + 16 * k, cy - 10 * k, k)

        # mouth
        if grin:
            c.create_arc(                             # open mouth
                cx - 24 * k, cy - 2 * k, cx + 24 * k, cy + 30 * k,
                start=180, extent=180, style="chord",
                fill=MOUTH_COLOR, outline=INK_COLOR, width=2, tags="emoji",
            )
            c.create_rectangle(                       # teeth
                cx - 16 * k, cy + 14 * k, cx + 16 * k, cy + 19 * k,
                fill="white", outline="", tags="emoji",
            )
            c.create_oval(                            # tongue
                cx - 7 * k, cy + 21 * k, cx + 7 * k, cy + 28 * k,
                fill=TONGUE_COLOR, outline="", tags="emoji",
            )
        else:
            c.create_arc(                             # simple smile
                cx - 24 * k, cy - 4 * k, cx + 24 * k, cy + 28 * k,
                start=200, extent=140, style="arc",
                width=max(1, 4 * k), outline=INK_COLOR, tags="emoji",
            )

    def eye_open(self, x, y, k):
        c = self.canvas
        c.create_oval(x - 5 * k, y - 7 * k, x + 5 * k, y + 7 * k,
                      fill=INK_COLOR, outline="", tags="emoji")
        c.create_oval(x - 3.3 * k, y - 5 * k, x - 0.3 * k, y - 2 * k,
                      fill="white", outline="", tags="emoji")      # a little shine

    def eye_wink(self, x, y, k):
        c = self.canvas
        c.create_line(x - 9 * k, y - 4 * k, x, y + 2 * k, x + 9 * k, y - 4 * k,
                      smooth=True, width=max(1, 4 * k), fill=INK_COLOR,
                      capstyle="round", tags="emoji")              # closed eye
        c.create_line(x - 8 * k, y - 14 * k, x, y - 19 * k, x + 8 * k, y - 14 * k,
                      smooth=True, width=max(1, 3 * k), fill=INK_COLOR,
                      capstyle="round", tags="emoji")              # raised eyebrow

    def eye_happy(self, x, y, k):
        self.canvas.create_line(
            x - 9 * k, y + 3 * k, x, y - 4 * k, x + 9 * k, y + 3 * k,
            smooth=True, width=max(1, 4 * k), fill=INK_COLOR,
            capstyle="round", tags="emoji",
        )

    def draw_thumb(self, cx, cy, k):
        """A hand with the thumb up. (cx, cy) is the center of the hand."""
        c = self.canvas
        m = 1.15 * k

        # the thumb
        rounded_polygon(c, cx - 9 * m, cy - 28 * m, cx + 9 * m, cy + 6 * m, 8 * m,
                        fill=FACE_COLOR, outline=FACE_OUTLINE, width=2, tags="emoji")
        # the sleeve
        c.create_rectangle(cx - 29 * m, cy, cx - 15 * m, cy + 30 * m,
                           fill=SLEEVE_COLOR, outline=INK_COLOR, width=2, tags="emoji")
        # the fist
        rounded_polygon(c, cx - 15 * m, cy - 4 * m, cx + 29 * m, cy + 30 * m, 8 * m,
                        fill=FACE_COLOR, outline=FACE_OUTLINE, width=2, tags="emoji")
        # lines between the fingers
        for line_y in (6, 13, 20):
            c.create_line(cx + 11 * m, cy + line_y * m, cx + 27 * m, cy + line_y * m,
                          fill=FACE_OUTLINE, width=2, capstyle="round", tags="emoji")

    def draw_star(self, x, y, size):
        if size < 1:
            return
        points = []
        for number in range(8):
            angle = math.pi / 4 * number - math.pi / 2
            radius = size if number % 2 == 0 else size * 0.38
            points.append(x + radius * math.cos(angle))
            points.append(y + radius * math.sin(angle))
        self.canvas.create_polygon(points, fill="white", outline=FACE_OUTLINE,
                                   tags="emoji")

    def draw_shadow(self, x, y, width):
        if width < 1:
            return
        self.canvas.create_oval(x - width, y - 5, x + width, y + 5,
                                fill=SHADOW_COLOR, outline="", tags="emoji")


# =====================================================
#  2. The blast: fireworks and confetti
# =====================================================
class Particle:
    """One small piece: a spark of a firework, or a piece of confetti."""

    def __init__(self, kind, x, y, vx, vy, color, size, life):
        self.kind = kind            # "spark" or "confetti"
        self.x = x
        self.y = y
        self.vx = vx                # speed to the right
        self.vy = vy                # speed downwards
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life
        self.angle = random.uniform(0, 360)
        self.spin = random.uniform(-12, 12)

    def update(self):
        if self.kind == "spark":
            self.vy += 0.12         # gravity pulls it down
            self.vx *= 0.985        # the air slows it down
            self.vy *= 0.985
        else:
            self.vy = min(self.vy + 0.15, 3.2)
            self.vx *= 0.985
            self.angle += self.spin
            self.x += math.sin(self.angle / 25.0) * 0.6    # sways left and right

        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def alive(self, height):
        return self.life > 0 and self.y < height + 20


class ConfettiBlast:
    """Fireworks, party poppers and falling confetti on a canvas."""

    FRAME_MS = 33          # about 30 pictures per second

    def __init__(self, canvas, width, height):
        self.canvas = canvas
        self.width = width
        self.height = height
        self.particles = []
        self.frame = 0
        self.job = None

    def start(self):
        self.cancel()
        self.frame = 0
        self.particles = []
        self.step()

    def cancel(self):
        if self.job is not None:
            self.canvas.after_cancel(self.job)
            self.job = None

    # ----- creating particles -----
    def burst(self, x, y, count):
        """A firework: sparks flying out in every direction."""
        colors = random.sample(CONFETTI_COLORS, 3)
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 7.5)
            self.particles.append(Particle(
                "spark", x, y,
                math.cos(angle) * speed, math.sin(angle) * speed,
                random.choice(colors), random.uniform(2.5, 4.5),
                random.randint(28, 48),
            ))

    def cannon(self, x, y, direction):
        """A party popper: confetti shooting up from a corner."""
        for _ in range(40):
            self.particles.append(Particle(
                "confetti", x, y,
                direction * random.uniform(1.5, 6), -random.uniform(8, 13),
                random.choice(CONFETTI_COLORS), random.uniform(3, 5), 600,
            ))

    def rain(self):
        """One piece of confetti falling from the top."""
        self.particles.append(Particle(
            "confetti", random.uniform(0, self.width), -10,
            random.uniform(-0.5, 0.5), random.uniform(0.5, 2),
            random.choice(CONFETTI_COLORS), random.uniform(3, 5), 600,
        ))

    # ----- the animation -----
    def step(self):
        f = self.frame

        if f == 0:
            self.burst(self.width / 2, self.height * 0.40, 70)
            self.cannon(0, self.height, 1)
            self.cannon(self.width, self.height, -1)

        if 0 < f <= 96 and f % 12 == 0:
            self.burst(
                random.uniform(60, self.width - 60),
                random.uniform(50, self.height * 0.55), 45,
            )

        if f < 110:
            self.rain()
            self.rain()

        for particle in self.particles:
            particle.update()
        self.particles = [p for p in self.particles if p.alive(self.height)]

        self.draw()
        self.frame += 1

        if f > 140 and len(self.particles) == 0:
            self.job = None             # everything has fallen: finished
            return
        self.job = self.canvas.after(self.FRAME_MS, self.step)

    def draw(self):
        c = self.canvas
        c.delete("confetti")

        for p in self.particles:
            if p.kind == "spark":
                r = max(0.6, p.size * p.life / p.max_life)
                c.create_oval(
                    p.x - r, p.y - r, p.x + r, p.y + r,
                    fill=p.color, outline="", tags="confetti",
                )
            else:
                # a small rectangle that turns around (it looks like it flips)
                width = p.size * 1.7
                height = p.size * (0.25 + 0.75 * abs(math.cos(math.radians(p.angle * 2))))
                a = math.radians(p.angle)
                cos_a = math.cos(a)
                sin_a = math.sin(a)
                corners = []
                for dx, dy in [(-width, -height), (width, -height), (width, height), (-width, height)]:
                    corners.append(p.x + dx * cos_a - dy * sin_a)
                    corners.append(p.y + dx * sin_a + dy * cos_a)
                c.create_polygon(corners, fill=p.color, outline="", tags="confetti")


# =====================================================
#  3. The pop-up window
# =====================================================
def popup_button(parent, text, color, command, fg="black"):
    """A flat colored button for the popup."""
    return tk.Button(
        parent, text=text, command=command, width=12, pady=5,
        font=(FONT, 12, "bold"), bg=color, fg=fg,
        activebackground=color, activeforeground=fg,
        relief="flat", bd=0, cursor="hand2",
    )


class WinPopup:
    """A pop-up window that celebrates a win:
    an animated emoji, a blast of fireworks and confetti, and a celebration sound."""

    WIDTH = 520
    HEIGHT = 470

    def __init__(self, parent, player_name, secret_word, used_hint,
                 sounds, on_play_again, on_menu):
        self.on_play_again = on_play_again
        self.on_menu = on_menu
        self.closed = False

        self.window = tk.Toplevel(parent)
        self.window.title("You Won!")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.protocol("WM_DELETE_WINDOW", self.close)

        # open in the middle of the game window
        parent.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.WIDTH) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.HEIGHT) // 2
        self.window.geometry("{}x{}+{}+{}".format(
            self.WIDTH, self.HEIGHT, max(0, x), max(0, y)
        ))

        self.canvas = tk.Canvas(
            self.window, width=self.WIDTH, height=self.HEIGHT,
            bg=NIGHT_COLOR, highlightthickness=0,
        )
        self.canvas.pack()

        # wink if a hint was used, thumbs up if the player won alone
        mode = "wink" if used_hint else "thumbs"
        self.emoji = AnimatedEmoji(self.canvas, self.WIDTH / 2, 125, mode)
        self.blast = ConfettiBlast(self.canvas, self.WIDTH, self.HEIGHT)

        self.draw_content(player_name, secret_word, used_hint)

        # a different celebration sound, depending on the hint
        sounds.play("win_hint" if used_hint else "win")

        self.emoji.start()
        self.blast.start()

        try:
            self.window.grab_set()      # the player must use the popup first
        except tk.TclError:
            pass
        self.window.focus_set()

    def draw_content(self, player_name, secret_word, used_hint):
        c = self.canvas
        center_x = self.WIDTH / 2

        # a few stars in the night sky
        for _ in range(45):
            sx = random.uniform(5, self.WIDTH - 5)
            sy = random.uniform(5, self.HEIGHT - 5)
            size = random.choice([1, 1, 1.5, 2])
            c.create_oval(sx - size, sy - size, sx + size, sy + size,
                          fill="#E8E2FF", outline="")

        # the parchment card
        rounded_polygon(
            c, 50, 40, self.WIDTH - 50, self.HEIGHT - 30, 22,
            fill=PARCHMENT_COLOR, outline=GREEN_COLOR, width=5,
        )

        if used_hint:
            title = "You Won, " + player_name + "!"
            subtitle = "You won with a little help from the hint!"
        else:
            title = "Perfect, " + player_name + "!"
            subtitle = "You won without using any hint!"

        c.create_text(center_x, 224, text=title,
                      font=(FONT, 26, "bold"), fill=GREEN_COLOR)
        c.create_text(center_x, 258, text=subtitle,
                      font=(FONT, 12, "italic"), fill=WOOD_DARK_COLOR)
        c.create_text(center_x, 294, text="The word was: " + secret_word.upper(),
                      font=(FONT, 14), fill=INK_COLOR)

        # the two buttons
        play_again = popup_button(c, "Play Again", GREEN_COLOR, self.play_again, fg="white")
        c.create_window(170, 366, window=play_again)

        menu = popup_button(c, "Main Menu", MUSTARD_COLOR, self.go_to_menu)
        c.create_window(350, 366, window=menu)

    # ----- closing -----
    def play_again(self):
        self.close()
        self.on_play_again()

    def go_to_menu(self):
        self.close()
        self.on_menu()

    def close(self):
        """Stops the animations and removes the popup."""
        if self.closed:
            return
        self.closed = True

        self.blast.cancel()
        self.emoji.cancel()

        try:
            self.window.grab_release()
        except tk.TclError:
            pass
        self.window.destroy()