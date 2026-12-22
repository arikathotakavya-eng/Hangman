import random

from word_bank import WordBank
from player import Player


class HangmanGame:
    """Contains all the rules of the Hangman game."""

    def __init__(self, player_name="Player", max_attempts=6, word_bank=None):
        self.word_bank = word_bank if word_bank is not None else WordBank()
        self.player = Player(player_name)
        self.max_attempts = max_attempts
        self.wrong_attempts = 0
        self.__secret_word = ""
        self.new_game()

    def new_game(self):
        """Starts a fresh game with a new secret word."""
        self.__secret_word = self.word_bank.get_random_word()
        self.player.guessed_letters = []
        self.wrong_attempts = 0

    def guess(self, letter):
        """Checks a guess. Returns 'invalid', 'repeat', 'correct' or 'wrong'."""
        letter = letter.lower()

        if len(letter) != 1 or not letter.isalpha():
            return "invalid"

        if self.player.has_guessed(letter):
            return "repeat"

        self.player.add_guess(letter)

        if letter in self.__secret_word:
            return "correct"

        self.wrong_attempts += 1
        return "wrong"

    def get_display_word(self):
        """Returns the word with blanks, like 'p _ t _ _ n'."""
        shown = ""
        for ch in self.__secret_word:
            if self.player.has_guessed(ch):
                shown += ch + " "
            else:
                shown += "_ "
        return shown.strip()

    def get_hint_letter(self):
        """Returns a random letter of the secret word that is not guessed yet."""
        hidden_letters = []
        for ch in self.__secret_word:
            if not self.player.has_guessed(ch) and ch not in hidden_letters:
                hidden_letters.append(ch)

        if len(hidden_letters) == 0:
            return None
        return random.choice(hidden_letters)

    def attempts_left(self):
        return self.max_attempts - self.wrong_attempts

    def is_won(self):
        """True if every letter of the word has been guessed."""
        for ch in self.__secret_word:
            if not self.player.has_guessed(ch):
                return False
        return True

    def is_lost(self):
        return self.wrong_attempts >= self.max_attempts

    def is_over(self):
        return self.is_won() or self.is_lost()

    def get_secret_word(self):
        return self.__secret_word

    def get_category(self):
        """Returns the category of the secret word (our hint)."""
        return self.word_bank.current_category

    def set_word_bank(self, word_bank):
        """Changes the word bank (used when the level changes)."""
        self.word_bank = word_bank


# This part is only for testing in the terminal
if __name__ == "__main__":
    game = HangmanGame("Ravi")

    while not game.is_over():
        print()
        print("Category:", game.get_category())
        print("Word:", game.get_display_word())
        print("Chances left:", game.attempts_left())
        letter = input("Guess a letter: ")

        result = game.guess(letter)
        if result == "invalid":
            print("Please type one letter only.")
        elif result == "repeat":
            print("You already guessed that letter.")
        elif result == "correct":
            print("Correct!")
        else:
            print("Wrong!")

    print()
    if game.is_won():
        print("You won! The word was:", game.get_secret_word())
    else:
        print("You lost! The word was:", game.get_secret_word())