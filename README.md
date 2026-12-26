# Datheon Python Programming Internship

Naqash Naveed · Task 1

Hangman runs in a terminal using Python 3.8 or later. It uses only the Python standard library and works offline. Download and extract the repository or clone it, then open a terminal in the project folder. On Windows, you can replace `python3` with `py`.

## Task 1 · [Hangman](task_1_hangman/hangman.py)

```sh
python3 task_1_hangman/hangman.py
```

Guess one English letter at a time. A correct guess reveals every occurrence of the letter. Each new wrong letter adds a part to the ASCII figure. Solve the word before the sixth mistake.

The game picks a random word from a built-in list. It stores guesses in a set, so typing a letter twice, even in a different case, costs no extra chances. Blank entries, numbers and whole words are rejected.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

The [tests](tests/test_tasks.py) cover all 18 words, the seven drawing stages, repeated guesses, invalid inputs, victory on the last chance and defeat after six incorrect guesses.
