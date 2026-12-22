import tkinter as tk
from hangman_game import HangmanGame
from hangman_drawing import HangmanDrawing
from word_bank import WordBank, EasyWordBank, HardWordBank

# ---------- Colors ----------
BG_COLOR = "#2D1B69"       # deep purple background
CANVAS_COLOR = "#3D2B7A"   # slightly lighter purple for the drawing board
TITLE_COLOR = "#FFD93D"    # yellow
BUTTON_COLOR = "#4D96FF"   # sky blue
HOVER_COLOR = "#7DB3FF"    # lighter blue when the mouse is over a button
CORRECT_COLOR = "#6BCB77"  # green
WRONG_COLOR = "#FF6B6B"    # red
TEXT_COLOR = "white"

# Which word bank belongs to which level
LEVELS = {
    "Easy": EasyWordBank,
    "Medium": WordBank,
    "Hard": HardWordBank,
}


# =====================================================
#  PAGE 1: the name page
# =====================================================
class StartScreen(tk.Frame):
    """The first page: the player enters a name and chooses a level."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=BG_COLOR)
        self.app = app
        self.level_var = tk.StringVar(value="Medium")   # remembers the chosen level
        self.create_widgets()

    def create_widgets(self):
        tk.Label(
            self, text="HANGMAN",
            font=("Arial", 44, "bold"),
            bg=BG_COLOR, fg=TITLE_COLOR,
        ).pack(pady=(70, 5))

        tk.Label(
            self, text="Guess the word before the hangman is complete!",
            font=("Arial", 13),
            bg=BG_COLOR, fg=TEXT_COLOR,
        ).pack(pady=(0, 40))

        # Name
        tk.Label(
            self, text="Enter your name:",
            font=("Arial", 16, "bold"),
            bg=BG_COLOR, fg=TEXT_COLOR,
        ).pack()

        self.name_entry = tk.Entry(
            self, font=("Arial", 18), justify="center", width=20,
        )
        self.name_entry.pack(pady=10)
        self.name_entry.focus()
        self.name_entry.bind("<Return>", lambda event: self.on_start())

        # Level
        tk.Label(
            self, text="Choose a level:",
            font=("Arial", 16, "bold"),
            bg=BG_COLOR, fg=TEXT_COLOR,
        ).pack(pady=(25, 10))

        levels_frame = tk.Frame(self, bg=BG_COLOR)
        levels_frame.pack()

        for name in LEVELS:
            tk.Radiobutton(
                levels_frame, text=name,
                value=name, variable=self.level_var,
                indicatoron=False,
                font=("Arial", 13, "bold"),
                width=10, pady=8,
                bg=BUTTON_COLOR, fg="black",
                selectcolor=TITLE_COLOR,
                activebackground=HOVER_COLOR,
            ).pack(side="left", padx=6)

        tk.Label(
            self, text="Easy: short words   •   Medium: any word   •   Hard: long words",
            font=("Arial", 10),
            bg=BG_COLOR, fg=HOVER_COLOR,
        ).pack(pady=10)

        # Error message (empty at first)
        self.error_label = tk.Label(
            self, text="",
            font=("Arial", 12, "bold"),
            bg=BG_COLOR, fg=WRONG_COLOR,
        )
        self.error_label.pack(pady=5)

        # Buttons
        buttons_frame = tk.Frame(self, bg=BG_COLOR)
        buttons_frame.pack(pady=15)

        tk.Button(
            buttons_frame, text="Start Game",
            font=("Arial", 14, "bold"),
            bg=CORRECT_COLOR, fg="black",
            width=14, pady=6, command=self.on_start,
        ).grid(row=0, column=0, padx=10)

        tk.Button(
            buttons_frame, text="Exit",
            font=("Arial", 14, "bold"),
            bg=WRONG_COLOR, fg="black",
            width=10, pady=6, command=self.app.exit_app,
        ).grid(row=0, column=1, padx=10)

    def on_start(self):
        """Checks the name and opens the game page."""
        name = self.name_entry.get().strip()
        if name == "":
            self.error_label.config(text="Please enter your name first!")
            return
        self.app.start_game(name, self.level_var.get())


# =====================================================
#  PAGE 2: the game page
# =====================================================
class GameScreen(tk.Frame):
    """The game page with the word, drawing, letters and hint."""

    def __init__(self, parent, app, player_name, level_name):
        super().__init__(parent, bg=BG_COLOR)
        self.app = app
        self.player_name = player_name
        self.level_name = level_name

        bank_class = LEVELS[level_name]
        self.game = HangmanGame(player_name, word_bank=bank_class())

        self.letter_buttons = {}
        self.hint_used = False

        self.create_widgets()
        self.update_screen()

    def create_widgets(self):
        # Title
        tk.Label(
            self, text="HANGMAN",
            font=("Arial", 32, "bold"),
            bg=BG_COLOR, fg=TITLE_COLOR,
        ).pack(pady=5)

        # The hangman drawing
        self.drawing = HangmanDrawing(self, CANVAS_COLOR)
        self.drawing.canvas.pack(pady=5)

        # The word with blanks
        self.word_label = tk.Label(
            self, text="",
            font=("Courier", 32, "bold"),
            bg=BG_COLOR, fg=TEXT_COLOR,
        )
        self.word_label.pack(pady=5)

        # Player, level and category (the hint)
        self.info_label = tk.Label(
            self, text="",
            font=("Arial", 14, "italic"),
            bg=BG_COLOR, fg=HOVER_COLOR,
        )
        self.info_label.pack()

        # Chances left
        self.attempts_label = tk.Label(
            self, text="",
            font=("Arial", 16),
            bg=BG_COLOR, fg=TEXT_COLOR,
        )
        self.attempts_label.pack()

        # Message ("Correct!", "Wrong!", ...)
        self.message_label = tk.Label(
            self, text="Guess a letter!",
            font=("Arial", 16, "bold"),
            bg=BG_COLOR, fg=TITLE_COLOR,
        )
        self.message_label.pack(pady=5)

        # Frame holding the A-Z buttons
        letters_frame = tk.Frame(self, bg=BG_COLOR)
        letters_frame.pack(pady=5)

        for index, letter in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
            button = tk.Button(
                letters_frame, text=letter,
                width=4, height=1,
                font=("Arial", 12, "bold"),
                bg=BUTTON_COLOR, fg="white",
                disabledforeground="white",
                command=lambda l=letter: self.on_letter_click(l),
            )
            button.grid(row=index // 9, column=index % 9, padx=3, pady=3)

            # Hover effect
            button.bind("<Enter>", self.on_hover_enter)
            button.bind("<Leave>", self.on_hover_leave)

            self.letter_buttons[letter] = button

        # Frame for Hint, New Game and Exit buttons
        bottom_frame = tk.Frame(self, bg=BG_COLOR)
        bottom_frame.pack(pady=10)

        self.hint_button = tk.Button(
            bottom_frame, text="Hint",
            font=("Arial", 12, "bold"),
            bg=TITLE_COLOR, fg="black",
            disabledforeground="gray",
            width=10, command=self.use_hint,
        )
        self.hint_button.grid(row=0, column=0, padx=8)

        tk.Button(
            bottom_frame, text="New Game",
            font=("Arial", 12, "bold"),
            bg=CORRECT_COLOR, fg="black",
            width=10, command=self.new_game,
        ).grid(row=0, column=1, padx=8)

        tk.Button(
            bottom_frame, text="Exit to Menu",
            font=("Arial", 12, "bold"),
            bg=WRONG_COLOR, fg="black",
            width=12, command=self.app.show_start_screen,
        ).grid(row=0, column=2, padx=8)

    def on_hover_enter(self, event):
        """Mouse moves onto a button: make it lighter."""
        if str(event.widget["state"]) == "normal":
            event.widget.config(bg=HOVER_COLOR)

    def on_hover_leave(self, event):
        """Mouse leaves a button: back to normal color."""
        if str(event.widget["state"]) == "normal":
            event.widget.config(bg=BUTTON_COLOR)

    def update_screen(self):
        """Refreshes the word, info, chances and the drawing."""
        self.word_label.config(text=self.game.get_display_word())
        self.info_label.config(
            text="Player: " + self.player_name
            + "   |   Level: " + self.level_name
            + "   |   Category: " + self.game.get_category()
        )
        self.attempts_label.config(
            text="Chances left: " + str(self.game.attempts_left())
        )
        self.drawing.draw(self.game.wrong_attempts)

    def on_letter_click(self, letter):
        """Runs when the player clicks a letter button."""
        result = self.game.guess(letter.lower())
        button = self.letter_buttons[letter]

        if result == "correct":
            button.config(bg=CORRECT_COLOR, state="disabled")
            self.message_label.config(text="Correct!", fg=CORRECT_COLOR)
        elif result == "wrong":
            button.config(bg=WRONG_COLOR, state="disabled")
            self.message_label.config(text="Wrong!", fg=WRONG_COLOR)

        self.update_screen()

        if self.game.is_over():
            self.end_game()

    def use_hint(self):
        """Reveals one letter of the word (only once per game)."""
        if self.hint_used or self.game.is_over():
            return

        letter = self.game.get_hint_letter()
        if letter is None:
            return

        self.hint_used = True
        self.hint_button.config(state="disabled")

        self.on_letter_click(letter.upper())   # reveals the letter in green

        if not self.game.is_over():
            self.message_label.config(
                text="Hint: the word has the letter " + letter.upper(),
                fg=TITLE_COLOR,
            )

    def end_game(self):
        """Shows the win or lose message and stops the buttons."""
        for button in self.letter_buttons.values():
            button.config(state="disabled")
        self.hint_button.config(state="disabled")

        secret = self.game.get_secret_word()
        if self.game.is_won():
            self.message_label.config(
                text="You Won, " + self.player_name + "!", fg=CORRECT_COLOR
            )
        else:
            self.message_label.config(
                text="You Lost! The word was: " + secret, fg=WRONG_COLOR
            )
            self.word_label.config(text=" ".join(secret))

    def new_game(self):
        """Starts a fresh game with the same player and level."""
        self.game.new_game()
        self.hint_used = False
        self.hint_button.config(state="normal")
        for button in self.letter_buttons.values():
            button.config(bg=BUTTON_COLOR, state="normal")
        self.message_label.config(text="Guess a letter!", fg=TITLE_COLOR)
        self.update_screen()


# =====================================================
#  The app: switches between the two pages
# =====================================================
class HangmanApp:
    """Owns the window and decides which page is shown."""

    def __init__(self, root):
        self.root = root
        self.current_screen = None

        self.root.title("Hangman Game")
        self.root.geometry("640x700")
        self.root.config(bg=BG_COLOR)
        self.root.resizable(False, False)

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
        self.root.destroy()


# ---------- Run the program ----------
if __name__ == "__main__":
    root = tk.Tk()
    app = HangmanApp(root)
    root.mainloop()