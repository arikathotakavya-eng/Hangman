import random


class WordBank:
    """Stores words in categories, each word with a hint sentence.
    This is the Medium level: every word is allowed."""

    def __init__(self):
        # category -> {word: hint sentence}
        self.words = {
            "Animals": {
                "cat": "A small furry pet that purrs and loves to chase mice.",
                "dog": "A loyal pet that barks and is called man's best friend.",
                "lion": "The king of the jungle, with a big mane.",
                "tiger": "A big wild cat with orange fur and black stripes.",
                "zebra": "A horse-like animal with black and white stripes.",
                "monkey": "A playful animal that climbs trees and loves bananas.",
                "elephant": "The biggest land animal, with a long trunk and big ears.",
                "giraffe": "The tallest animal in the world, with a very long neck.",
                "dolphin": "A smart sea animal that jumps out of the water and makes clicking sounds.",
                "kangaroo": "An Australian animal that hops and carries its baby in a pouch.",
            },
            "Fruits": {
                "apple": "A round fruit, often red or green. One a day keeps the doctor away!",
                "mango": "The king of fruits: sweet, yellow and juicy in summer.",
                "grape": "Small round fruits that grow in bunches and are used to make raisins.",
                "guava": "A green fruit with pink or white inside and many small seeds.",
                "banana": "A long yellow fruit that monkeys love, with a peel you must remove.",
                "orange": "A round citrus fruit full of vitamin C, and also the name of a color.",
                "papaya": "A soft fruit with black seeds that grows on a tall tree and is good for digestion.",
                "pineapple": "A tropical fruit with a spiky skin and a crown of leaves on top.",
                "strawberry": "A small red heart-shaped fruit with tiny seeds on the outside.",
            },
            "Technology": {
                "mouse": "A small device you move and click to control the cursor on a computer.",
                "python": "The programming language you are using to build this game.",
                "laptop": "A portable computer that you can carry in a bag.",
                "program": "A set of instructions written by a coder to make a computer do a task.",
                "network": "A group of computers connected together to share information.",
                "internet": "The worldwide system that connects computers so we can browse websites.",
                "keyboard": "You press its keys to type letters and numbers on a computer.",
                "computer": "An electronic machine that follows instructions to process information.",
                "database": "A place where large amounts of data are stored in an organized way.",
                "software": "Programs and apps that run on a device, unlike its physical parts.",
            },
            "Countries": {
                "india": "A South Asian country famous for the Taj Mahal, cricket and Bollywood.",
                "japan": "An island country in Asia known for sushi, cherry blossoms and bullet trains.",
                "china": "A big Asian country famous for the Great Wall and pandas.",
                "nepal": "A mountain country north of India that is home to Mount Everest.",
                "egypt": "A country in Africa famous for the pyramids and the river Nile.",
                "brazil": "The largest country in South America, famous for football and the Amazon forest.",
                "canada": "A huge, cold country in North America with a maple leaf on its flag.",
                "germany": "A European country whose capital is Berlin, famous for its cars.",
                "australia": "A country and continent with koalas and the Sydney Opera House.",
                "argentina": "A South American country famous for football, tango and its capital Buenos Aires.",
                "singapore": "A small island city-state in Asia, very clean, with a famous Merlion statue.",
            },
        }
        self.current_category = ""
        self.current_hint = ""

    def is_allowed(self, word):
        """Medium level: every word is allowed."""
        return True

    def get_random_word(self):
        """Picks a random allowed word and remembers its category and hint."""
        choices = []
        for category, word_clues in self.words.items():
            for word, clue in word_clues.items():
                if self.is_allowed(word):
                    choices.append((category, word, clue))

        category, word, clue = random.choice(choices)
        self.current_category = category
        self.current_hint = clue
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
        print(type(bank).__name__, "->", word, "|", bank.current_category)
        print("   Hint:", bank.current_hint)