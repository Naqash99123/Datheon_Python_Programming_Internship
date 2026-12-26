#!/usr/bin/env python3
"""A terminal word game with six chances to make a mistake."""

import random

WORDS = [
    "bridge", "lantern", "cricket", "window", "python", "garden",
    "planet", "balloon", "breeze", "pencil", "market", "puzzle",
    "coffee", "mirror", "camera", "castle", "cloud", "rocket",
]
LIMIT = 6


def gallows(mistakes):
    # Each new mistake adds one part, from the head to the right leg.
    parts = "O|/\\/\\"
    head, body, left, right, foot1, foot2 = parts[:mistakes].ljust(LIMIT)
    return (
        "  +---+\n"
        "  |   |\n"
        f"  |   {head}\n"
        f"  |  {left}{body}{right}\n"
        f"  |  {foot1} {foot2}\n"
        "======="
    )


def play(word):
    guessed = set()
    letters = set(word)
    while True:
        # A set counts a wrong letter only once, even after a repeated guess.
        mistakes = len(guessed - letters)
        mask = " ".join(c if c in guessed else "_" for c in word)
        print("\n" + gallows(mistakes))
        print("Word    ", mask.upper())
        print("Guessed ", " ".join(sorted(guessed)).upper() or "-")
        print("Chances ", LIMIT - mistakes)

        if letters <= guessed:
            print(f"\n=== VICTORY ===\nYou solved {word.upper()}!")
            return
        if mistakes == LIMIT:
            print(f"\n=== DEFEAT ===\nThe word was {word.upper()}.")
            return

        while True:
            guess = input("Guess one letter > ").strip()
            if len(guess) != 1 or not guess.isascii() or not guess.isalpha():
                print("Enter one letter from A to Z.")
            elif guess.lower() in guessed:
                print("Already guessed. Try another letter.")
            else:
                guessed.add(guess.lower())
                break


if __name__ == "__main__":
    print("HANGMAN  |  Six wrong guesses end the round.")
    try:
        play(random.choice(WORDS))
    except (KeyboardInterrupt, EOFError):
        print("\nRound closed.")
