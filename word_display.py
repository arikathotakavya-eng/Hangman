import tkinter as tk

# Colors (they come from theme.py)
from theme import TILE_EMPTY, TILE_BORDER, TILE_FOUND, TILE_MISSED


class WordDisplay:
    """Shows the secret word as a row of rounded letter tiles."""

    TILE_WIDTH = 40
    TILE_HEIGHT = 52
    GAP = 6

    def __init__(self, parent, bg_color, width=480, height=80):
        self.width = width
        self.height = height
        self.canvas = tk.Canvas(
            parent, width=width, height=height,
            bg=bg_color, highlightthickness=0,
        )

    def draw(self, letters, missed_positions=None):
        """letters is a list like ['t', '_', 'g', '_', 'r'].
        missed_positions is a list of positions to show in red."""
        if missed_positions is None:
            missed_positions = []

        c = self.canvas
        c.delete("all")

        total_width = len(letters) * self.TILE_WIDTH + (len(letters) - 1) * self.GAP
        x = (self.width - total_width) / 2
        y = (self.height - self.TILE_HEIGHT) / 2

        for position, letter in enumerate(letters):
            if letter == "_":
                fill = TILE_EMPTY
            elif position in missed_positions:
                fill = TILE_MISSED
            else:
                fill = TILE_FOUND

            self.rounded_rectangle(
                x, y, x + self.TILE_WIDTH, y + self.TILE_HEIGHT,
                radius=10, fill=fill, outline=TILE_BORDER, width=2,
            )

            if letter != "_":
                c.create_text(
                    x + self.TILE_WIDTH / 2, y + self.TILE_HEIGHT / 2,
                    text=letter.upper(),
                    font=("Georgia", 22, "bold"), fill="white",
                )

            x += self.TILE_WIDTH + self.GAP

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