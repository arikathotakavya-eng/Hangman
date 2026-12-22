class Player:
    """Stores the player's name and the letters they have guessed."""

    def __init__(self, name="Player"):
        self.name = name
        self.guessed_letters = []

    def has_guessed(self, letter):
        """Returns True if the letter was already guessed."""
        return letter in self.guessed_letters

    def add_guess(self, letter):
        """Remembers a new guessed letter."""
        self.guessed_letters.append(letter)


# This part is only for testing this file
if __name__ == "__main__":
    p = Player("Kavya")
    print("Name:", p.name)

    p.add_guess("a")
    p.add_guess("e")
    print("Guessed so far:", p.guessed_letters)

    print("Did I guess 'a'?", p.has_guessed("a"))
    print("Did I guess 'z'?", p.has_guessed("z"))