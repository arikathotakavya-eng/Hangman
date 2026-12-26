import tkinter as tk
from hangman_game import HangmanGame
from hangman_drawing import HangmanDrawing
from word_display import WordDisplay
from desert_scene import DesertScene
from celebration import WinPopup
from sounds import SoundPlayer
from word_bank import WordBank, EasyWordBank, HardWordBank

# ---------- Colors (they come from theme.py) ----------
from theme import (
    SKY_BOTTOM_COLOR, PARCHMENT_COLOR, PARCHMENT_DARK_COLOR, PAPER_COLOR,
    WOOD_COLOR, WOOD_DARK_COLOR, INK_COLOR,
    BRICK_COLOR, MUSTARD_COLOR, GREEN_COLOR,
)

FONT = "Georgia"

# Level name -> word bank class
LEVELS = {
    "Easy": EasyWordBank,
    "Medium": WordBank,
    "Hard": HardWordBank,
}

# The on-screen keyboard (same layout as a real keyboard)
KEYBOARD_ROWS = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]


# =====================================================
#  Helper functions for nice flat buttons and cards
# =====================================================
def lighten(color, amount=35):
    """Returns a lighter version of a color like '#4D96FF'."""
    red = min(255, int(color[1:3], 16) + amount)
    green = min(255, int(color[3:5], 16) + amount)
    blue = min(255, int(color[5:7], 16) + amount)
    return "#{:02x}{:02x}{:02x}".format(red, green, blue)


def make_button(parent, text, color, command, width=12, size=12,
                fg=INK_COLOR, disabled_fg="#7A6A55"):
    """Creates a flat colored button that gets lighter on hover."""
    button = tk.Button(
        parent, text=text, command=command,
        width=width, pady=5,
        font=(FONT, size, "bold"),
        bg=color, fg=fg,
        activebackground=lighten(color), activeforeground=fg,
        disabledforeground=disabled_fg,
        relief="flat", bd=0, cursor="hand2",
    )

    def on_enter(event):
        if str(button["state"]) == "normal":
            button.config(bg=lighten(color))

    def on_leave(event):
        if str(button["state"]) == "normal":
            button.config(bg=color)

    button.bind("<Enter>", on_enter)
    button.bind("<Leave>", on_leave)
    return button


def make_card(parent, padx=15, pady=15):
    """A parchment card with a wooden border."""
    return tk.Frame(
        parent, bg=PARCHMENT_COLOR, padx=padx, pady=pady,
        highlightbackground=WOOD_DARK_COLOR, highlightthickness=4,
    )


def make_sound_button(parent, sounds):
    """A small button that switches the sound on and off."""
    button = make_button(parent, "", MUSTARD_COLOR, None, width=10, size=10)

    def refresh():
        button.config(text="Sound: ON" if sounds.enabled else "Sound: OFF")

    def toggle():
        sounds.toggle()
        refresh()

    button.config(command=toggle)
    refresh()
    return button


# =====================================================
#  PAGE 1: the name page
# =====================================================
class StartScreen(tk.Frame):
    """The first page: the player enters a name and chooses a level."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.level_var = tk.StringVar(value="Medium")   # remembers the chosen level
        self.create_widgets()

    def create_widgets(self):
        # The desert picture fills the whole page
        self.scene = DesertScene(self)
        self.scene.draw_start_scene()
        self.scene.canvas.place(x=0, y=0)

        # Sound on / off button (top-right)
        make_sound_button(self, self.app.sounds).place(x=770, y=16)

        # The parchment card in the middle
        card = make_card(self, padx=25, pady=18)
        card.place(x=265, y=185, width=370)

        tk.Label(
            card, text="YOUR NAME",
            font=(FONT, 10, "bold"),
            bg=PARCHMENT_COLOR, fg=WOOD_DARK_COLOR,
        ).pack(anchor="w")

        self.name_entry = tk.Entry(
            card, font=(FONT, 16), width=22,
            relief="flat", bg=PAPER_COLOR, fg=INK_COLOR,
            insertbackground=INK_COLOR,
            highlightthickness=3,
            highlightbackground=WOOD_COLOR, highlightcolor=BRICK_COLOR,
        )
        self.name_entry.pack(pady=(4, 0), ipady=5)
        self.name_entry.focus()
        self.name_entry.bind("<Return>", lambda event: self.on_start())

        # Error message (empty at first)
        self.error_label = tk.Label(
            card, text="",
            font=(FONT, 10, "bold"),
            bg=PARCHMENT_COLOR, fg=BRICK_COLOR,
        )
        self.error_label.pack(pady=(3, 0))

        tk.Label(
            card, text="CHOOSE A LEVEL",
            font=(FONT, 10, "bold"),
            bg=PARCHMENT_COLOR, fg=WOOD_DARK_COLOR,
        ).pack(anchor="w", pady=(6, 4))

        levels_frame = tk.Frame(card, bg=PARCHMENT_COLOR)
        levels_frame.pack()

        for name in LEVELS:
            tk.Radiobutton(
                levels_frame, text=name,
                value=name, variable=self.level_var,
                command=lambda: self.app.sounds.play("click"),
                indicatoron=False,
                font=(FONT, 13, "bold"),
                width=7, pady=6,
                bg=PARCHMENT_DARK_COLOR, fg=INK_COLOR,
                selectcolor=MUSTARD_COLOR,
                activebackground=lighten(PARCHMENT_DARK_COLOR, 15),
                relief="raised", bd=3, cursor="hand2",
            ).pack(side="left", padx=4)

        buttons_frame = tk.Frame(card, bg=PARCHMENT_COLOR)
        buttons_frame.pack(pady=(16, 0))

        make_button(
            buttons_frame, "Play", GREEN_COLOR,
            self.on_start, width=10, size=14, fg="white",
        ).pack(side="left", padx=8)

        make_button(
            buttons_frame, "Exit", WOOD_COLOR,
            self.app.exit_app, width=7, size=14, fg=PARCHMENT_COLOR,
        ).pack(side="left", padx=8)

        tk.Label(
            card,
            text="Guess the letters before the hangman is complete. "
                 "You have 6 attempts. You can use your keyboard too!",
            font=(FONT, 10, "italic"),
            bg=PARCHMENT_COLOR, fg=WOOD_DARK_COLOR,
            wraplength=310, justify="center",
        ).pack(pady=(14, 0))

    def on_start(self):
        """Checks the name and opens the game page."""
        name = self.name_entry.get().strip()[:12]   # at most 12 letters
        if name == "":
            self.app.sounds.play("wrong")
            self.error_label.config(text="Please enter your name first!")
            return
        self.app.sounds.play("click")
        self.app.start_game(name, self.level_var.get())


# =====================================================
#  PAGE 2: the game page
# =====================================================
class GameScreen(tk.Frame):
    """The game page with the drawing, word tiles, keyboard and hint."""

    def __init__(self, parent, app, player_name, level_name):
        super().__init__(parent)
        self.app = app
        self.player_name = player_name
        self.level_name = level_name

        bank_class = LEVELS[level_name]
        self.game = HangmanGame(player_name, word_bank=bank_class())

        self.letter_buttons = {}
        self.hint_used = False
        self.result_card = None   # the "Game over" card
        self.result_job = None    # a waiting timer for the result
        self.popup = None         # the win celebration popup

        self.create_widgets()
        self.update_screen()

        # Let the player use the real keyboard
        self.winfo_toplevel().bind("<Key>", self.on_key)

    def create_widgets(self):
        # The desert picture fills the whole page
        self.scene = DesertScene(self)
        self.scene.draw_game_scene()
        self.scene.canvas.place(x=0, y=0)

        # Player name and level on a small wooden plank (top-left)
        tk.Label(
            self, text=self.player_name + "  •  " + self.level_name,
            font=(FONT, 12, "bold"),
            bg=WOOD_COLOR, fg=PARCHMENT_COLOR,
            padx=14, pady=5, relief="raised", bd=3,
        ).place(x=30, y=18)

        # Sound on / off button (top-right)
        make_sound_button(self, self.app.sounds).place(x=770, y=16)

        # ----- Left card: the hangman and the hearts -----
        left_card = make_card(self, padx=15, pady=15)
        left_card.place(x=30, y=88)

        self.drawing = HangmanDrawing(left_card, PARCHMENT_COLOR)
        self.drawing.canvas.pack()

        self.hearts_label = tk.Label(
            left_card, text="",
            font=("Segoe UI Symbol", 22),
            bg=PARCHMENT_COLOR, fg=BRICK_COLOR,
        )
        self.hearts_label.pack(pady=(10, 0))

        # ----- Right card: category, word, hint, keyboard, buttons -----
        right_card = make_card(self, padx=10, pady=12)
        right_card.place(x=380, y=88, width=500)

        self.category_label = tk.Label(
            right_card, text="",
            font=(FONT, 12, "bold"),
            bg=MUSTARD_COLOR, fg=INK_COLOR,
            padx=14, pady=3, relief="raised", bd=2,
        )
        self.category_label.pack(pady=(2, 0))

        self.word_display = WordDisplay(right_card, PARCHMENT_COLOR, width=470)
        self.word_display.canvas.pack(pady=4)

        self.message_label = tk.Label(
            right_card, text="Guess a letter!",
            font=(FONT, 15, "bold"),
            bg=PARCHMENT_COLOR, fg=WOOD_DARK_COLOR,
        )
        self.message_label.pack(pady=4)

        # The hint sentence (hidden until the Hint button is clicked)
        self.hint_label = tk.Label(
            right_card, text="",
            font=(FONT, 11, "italic"),
            bg=PAPER_COLOR, fg=INK_COLOR,
            wraplength=430, justify="center", padx=12, pady=6,
            highlightbackground=WOOD_COLOR, highlightthickness=2,
        )

        # The on-screen keyboard (wooden keys)
        self.keyboard_frame = tk.Frame(right_card, bg=PARCHMENT_COLOR)
        self.keyboard_frame.pack(pady=4)

        for row_letters in KEYBOARD_ROWS:
            row = tk.Frame(self.keyboard_frame, bg=PARCHMENT_COLOR)
            row.pack(pady=3)
            for letter in row_letters:
                button = make_button(
                    row, letter, WOOD_COLOR,
                    lambda l=letter: self.on_letter_click(l),
                    width=3, size=13,
                    fg=PARCHMENT_COLOR, disabled_fg=PARCHMENT_COLOR,
                )
                button.pack(side="left", padx=3)
                self.letter_buttons[letter] = button

        # Bottom buttons
        bottom = tk.Frame(right_card, bg=PARCHMENT_COLOR)
        bottom.pack(pady=(10, 2))

        self.hint_button = make_button(
            bottom, "Hint", MUSTARD_COLOR, self.use_hint, width=9,
        )
        self.hint_button.pack(side="left", padx=6)

        make_button(
            bottom, "New Game", GREEN_COLOR, self.new_game,
            width=10, fg="white",
        ).pack(side="left", padx=6)

        make_button(
            bottom, "Exit to Menu", BRICK_COLOR,
            self.go_to_menu, width=12, fg="white",
        ).pack(side="left", padx=6)

    def go_to_menu(self):
        self.app.sounds.play("click")
        self.app.show_start_screen()

    def update_screen(self):
        """Refreshes the tiles, category, hearts and the drawing."""
        letters = self.game.get_display_word().split(" ")
        self.word_display.draw(letters)

        self.category_label.config(
            text="Category: " + self.game.get_category()
        )

        left = self.game.attempts_left()
        lost = self.game.max_attempts - left
        self.hearts_label.config(text=" ".join(["♥"] * left + ["♡"] * lost))

        self.drawing.draw(self.game.wrong_attempts)

    def on_letter_click(self, letter):
        """Runs when the player clicks a letter (or presses its key)."""
        if self.game.is_over():
            return

        result = self.game.guess(letter.lower())
        button = self.letter_buttons[letter]

        if result == "correct":
            button.config(bg=GREEN_COLOR, state="disabled")
            self.message_label.config(text="Correct!", fg=GREEN_COLOR)
            self.app.sounds.play("correct")
        elif result == "wrong":
            button.config(bg=BRICK_COLOR, state="disabled")
            self.message_label.config(text="Wrong!", fg=BRICK_COLOR)
            self.app.sounds.play("wrong")
        elif result == "repeat":
            self.message_label.config(
                text="You already tried " + letter + "!", fg=WOOD_DARK_COLOR
            )
            self.app.sounds.play("click")

        self.update_screen()

        if self.game.is_over():
            self.end_game()

    def on_key(self, event):
        """Runs when a key is pressed on the real keyboard."""
        letter = event.char.upper()
        if len(letter) == 1 and letter in self.letter_buttons:
            self.on_letter_click(letter)

    def use_hint(self):
        """Shows the hint sentence (only once per game)."""
        if self.hint_used or self.game.is_over():
            return

        self.hint_used = True
        self.hint_button.config(state="disabled")
        self.app.sounds.play("hint")

        self.hint_label.config(text="Hint: " + self.game.get_hint())
        self.hint_label.pack(pady=(0, 4), before=self.keyboard_frame)

    def end_game(self):
        """Stops the keyboard and shows the result."""
        for button in self.letter_buttons.values():
            button.config(state="disabled")
        self.hint_button.config(state="disabled")

        if self.game.is_won():
            if self.hint_used:
                self.message_label.config(
                    text="You won, with a little hint!", fg=GREEN_COLOR
                )
            else:
                self.message_label.config(
                    text="You won without a hint!", fg=GREEN_COLOR
                )
            self.schedule_result(700)
        else:
            secret = self.game.get_secret_word()
            missed = []
            for position, ch in enumerate(secret):
                if not self.game.player.has_guessed(ch):
                    missed.append(position)
            self.word_display.draw(list(secret), missed)   # show the answer
            self.message_label.config(text="Out of chances!", fg=BRICK_COLOR)

            # The man swings on the rope, and the result card appears
            self.app.sounds.play("lose")
            self.drawing.start_swing()
            self.schedule_result(1800)

    def schedule_result(self, delay):
        """Shows the result after a short pause (in milliseconds)."""
        self.result_job = self.after(delay, self.show_result)

    def show_result(self):
        """A win opens the celebration popup. A loss shows the Game Over card."""
        if not self.game.is_over():
            return

        if self.game.is_won():
            self.popup = WinPopup(
                self.winfo_toplevel(),
                self.player_name, self.game.get_secret_word(), self.hint_used,
                self.app.sounds,
                on_play_again=self.new_game,
                on_menu=self.app.show_start_screen,
            )
        else:
            self.show_game_over_card()

    def show_game_over_card(self):
        card = tk.Frame(
            self, bg=PARCHMENT_COLOR,
            highlightbackground=BRICK_COLOR, highlightthickness=5,
            padx=40, pady=25,
        )
        # Placed on the right side, so the swinging man stays visible
        card.place(relx=0.7, rely=0.5, anchor="center")

        tk.Label(
            card, text="Game Over",
            font=(FONT, 24, "bold"), bg=PARCHMENT_COLOR, fg=BRICK_COLOR,
        ).pack()

        tk.Label(
            card, text="The word was: " + self.game.get_secret_word().upper(),
            font=(FONT, 14), bg=PARCHMENT_COLOR, fg=INK_COLOR,
        ).pack(pady=(8, 18))

        buttons = tk.Frame(card, bg=PARCHMENT_COLOR)
        buttons.pack()

        make_button(
            buttons, "Play Again", GREEN_COLOR, self.new_game,
            width=12, fg="white",
        ).pack(side="left", padx=6)

        make_button(
            buttons, "Main Menu", MUSTARD_COLOR,
            self.go_to_menu, width=12,
        ).pack(side="left", padx=6)

        self.result_card = card

    def new_game(self):
        """Starts a fresh game with the same player and level."""
        self.app.sounds.play("click")

        if self.result_job is not None:
            self.after_cancel(self.result_job)
            self.result_job = None
        if self.result_card is not None:
            self.result_card.destroy()
            self.result_card = None

        self.game.new_game()
        self.hint_used = False
        self.hint_button.config(state="normal")
        self.hint_label.pack_forget()   # hide the old hint
        for button in self.letter_buttons.values():
            button.config(bg=WOOD_COLOR, state="normal")
        self.message_label.config(text="Guess a letter!", fg=WOOD_DARK_COLOR)
        self.update_screen()   # this also stops the swinging animation

    def destroy(self):
        """Cleans up when this page is removed."""
        if self.result_job is not None:
            self.after_cancel(self.result_job)
        if self.popup is not None:
            self.popup.close()
        self.drawing.cancel()                   # stop the animation
        self.winfo_toplevel().unbind("<Key>")   # stop listening to the keyboard
        super().destroy()


# =====================================================
#  The app: switches between the two pages
# =====================================================
class HangmanApp:
    """Owns the window and the sounds, and decides which page is shown."""

    def __init__(self, root):
        self.root = root
        self.current_screen = None
        self.sounds = SoundPlayer()      # all pages share the same sound player

        self.root.title("Hangman Game")
        self.root.config(bg=SKY_BOTTOM_COLOR)
        self.root.resizable(False, False)

        # Open the window in the center of the screen
        width, height = 900, 600
        x = (self.root.winfo_screenwidth() - width) // 2
        y = (self.root.winfo_screenheight() - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")

        self.show_start_screen()

    def show_screen(self, screen):
        """Removes the old page and shows the new one."""
        if self.current_screen is not None:
            self.current_screen.destroy()
        self.current_screen = screen
        screen.pack(fill="both", expand=True)

    def show_start_screen(self):
        self.show_screen(StartScreen(self.root, self))

    def start_game(self, player_name, level_name):
        self.show_screen(GameScreen(self.root, self, player_name, level_name))

    def exit_app(self):
        self.sounds.stop()
        self.root.destroy()


# ---------- Run the program ----------
if __name__ == "__main__":
    root = tk.Tk()
    app = HangmanApp(root)
    root.mainloop()