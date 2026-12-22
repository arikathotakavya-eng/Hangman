import tkinter as tk

# Colors for the stand and the body parts
STAND_COLOR = "#C9B6FF"   # light purple
HEAD_COLOR = "#FFD93D"    # yellow
BODY_COLOR = "#6BCB77"    # green
ARM_COLOR = "#4D96FF"     # blue
LEG_COLOR = "#FF6B6B"     # red


class HangmanDrawing:
    """Draws the hangman on a canvas, one body part per wrong guess."""

    def __init__(self, parent, bg_color):
        self.canvas = tk.Canvas(
            parent, width=220, height=190,
            bg=bg_color, highlightthickness=0,
        )

    def draw(self, wrong_attempts):
        """Redraws the stand and as many body parts as wrong guesses."""
        c = self.canvas
        c.delete("all")   # clear the old drawing

        # The stand (always visible)
        c.create_line(20, 180, 120, 180, width=5, fill=STAND_COLOR)   # base
        c.create_line(70, 180, 70, 20, width=5, fill=STAND_COLOR)     # pole
        c.create_line(70, 20, 150, 20, width=5, fill=STAND_COLOR)     # top beam
        c.create_line(150, 20, 150, 45, width=3, fill=STAND_COLOR)    # rope

        # Body parts, added one by one
        if wrong_attempts >= 1:   # head
            c.create_oval(135, 45, 165, 75, width=4, outline=HEAD_COLOR)
        if wrong_attempts >= 2:   # body
            c.create_line(150, 75, 150, 125, width=4, fill=BODY_COLOR)
        if wrong_attempts >= 3:   # left arm
            c.create_line(150, 90, 125, 110, width=4, fill=ARM_COLOR)
        if wrong_attempts >= 4:   # right arm
            c.create_line(150, 90, 175, 110, width=4, fill=ARM_COLOR)
        if wrong_attempts >= 5:   # left leg
            c.create_line(150, 125, 130, 160, width=4, fill=LEG_COLOR)
        if wrong_attempts >= 6:   # right leg
            c.create_line(150, 125, 170, 160, width=4, fill=LEG_COLOR)