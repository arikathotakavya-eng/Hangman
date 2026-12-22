import random


class WordBank:
    """Stores words in categories and picks a random one.
    This is the Medium level: every word is allowed."""

    def __init__(self):
        self.words = {
            "Animals": [
                "cat", "dog", "lion", "tiger", "zebra", "monkey",
                "elephant", "giraffe", "dolphin", "kangaroo",
            ],
            "Fruits": [
                "apple", "mango", "grape", "guava", "banana",
                "orange", "papaya", "pineapple", "strawberry",
            ],
            "Technology": [
                "mouse", "python", "laptop", "program", "network",
                "internet", "keyboard", "computer", "database", "software",
            ],
            "Countries": [
                "india", "japan", "china", "nepal", "egypt", "brazil",
                "canada", "germany", "australia", "argentina", "singapore",
            ],
        }
        self.current_category = ""

    def is_allowed(self, word):
        """Medium level: every word is allowed."""
        return True

    def get_random_word(self):
        """Picks a random allowed word and remembers its category."""
        choices = []
        for category, word_list in self.words.items():
            for word in word_list:
                if self.is_allowed(word):
                    choices.append((category, word))

        category, word = random.choice(choices)
        self.current_category = category
        return word


class EasyWordBank(WordBank):
    """Easy level: only short words (5 letters or fewer)."""

    def is_allowed(self, word):
        return len(word) <= 5


class HardWordBank(WordBank):
    """Hard level: only long words (8 letters or more)."""

    def is_allowed(self, word):
        return len(word) >= 8


# This part is only for testing this file
if __name__ == "__main__":
    for bank in [EasyWordBank(), WordBank(), HardWordBank()]:
        word = bank.get_random_word()
        print(type(bank).__name__, "->", word, "| category:", bank.current_category)