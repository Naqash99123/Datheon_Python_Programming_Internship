import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from task_1_hangman import hangman


def simulate(function, inputs, *args):
    output = io.StringIO()
    with patch("builtins.input", side_effect=inputs), redirect_stdout(output):
        function(*args)
    return output.getvalue()


class HangmanTests(unittest.TestCase):
    def test_every_word_can_be_solved(self):
        for word in hangman.WORDS:
            output = simulate(hangman.play, list(dict.fromkeys(word)), word)
            self.assertIn("VICTORY", output)
            self.assertNotIn("Chances  5", output)

    def test_all_stages(self):
        self.assertEqual(len({hangman.gallows(i) for i in range(7)}), 7)
        self.assertIn("/|\\", hangman.gallows(6))

    def test_duplicate_and_invalid(self):
        output = simulate(hangman.play, ["", "12", "?", "q", "Q", "e", "E", "b"], "bee")
        self.assertIn("_ E E", output)
        self.assertEqual(output.count("Already guessed"), 2)
        self.assertEqual(output.count("Enter one letter"), 3)
        self.assertIn("VICTORY", output)
        self.assertNotIn("Chances  4", output)

    def test_six_wrong(self):
        output = simulate(hangman.play, list("abcdef"), "sky")
        self.assertIn("Chances  0", output)
        self.assertIn("DEFEAT", output)
        self.assertIn("SKY", output)

    def test_last_chance(self):
        self.assertIn("VICTORY", simulate(hangman.play, list("abcdesky"), "sky"))


if __name__ == "__main__":
    unittest.main()
