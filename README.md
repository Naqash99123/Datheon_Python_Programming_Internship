# Datheon Python Programming Internship

Naqash Naveed · Tasks 1, 2, 3 and 4

All four programs run in a terminal using Python 3.8 or later. They use only the Python standard library and work offline. Download and extract the repository or clone it, then open a terminal in the project folder. On Windows, you can replace `python3` with `py`.

| Task | Start here | Output |
| --- | --- | --- |
| 1 · Hangman | [hangman.py](task_1_hangman/hangman.py) | A terminal game with six chances |
| 2 · Portfolio | [portfolio.py](task_2_portfolio/portfolio.py) | [Sample CSV report](task_2_portfolio/portfolio_summary.csv) and local history |
| 3 · File organizer | [organizer.py](task_3_organizer/organizer.py) | Preview by default, file moves with `--apply` |
| 4 · Support chatbot | [chatbot.py](task_4_chatbot/chatbot.py) | A conversation with a fictional shop |

## Task 1 · [Hangman](task_1_hangman/hangman.py)

```sh
python3 task_1_hangman/hangman.py
```

Guess one English letter at a time. A correct guess reveals every occurrence of the letter. Each new wrong letter adds a part to the ASCII figure. Solve the word before the sixth mistake.

The game picks a random word from a built-in list. It stores guesses in a set, so typing a letter twice, even in a different case, costs no extra chances. Blank entries, numbers and whole words are rejected.

## Task 2 · [Stock portfolio performance tracker](task_2_portfolio/portfolio.py)

```sh
python3 task_2_portfolio/portfolio.py
```

Enter a listed ticker, the price paid per share in USD and the number of whole shares. Repeat for each purchase. Press Enter at the next ticker prompt to calculate the results.

The tracker uses illustrative quotes from [prices.csv](task_2_portfolio/prices.csv). To try different prices, edit the CSV before running the script. It does not fetch live market data.

### Example run

| Ticker | Buy price | Shares | Sample quote | Profit or loss | Return |
|---|---:|---:|---:|---:|---:|
| AAPL | $180 | 2 | $200 | +$40 | +11.11% |
| MSFT | $450 | 1 | $420 | −$30 | −6.67% |
| NVDA | $125 | 4 | $125 | $0 | 0.00% |

The sample portfolio cost **$1,310** and is worth **$1,320** at the sample prices. The $10 gain divided by the $1,310 invested gives a **0.76%** return.

The program groups purchases by ticker in a dictionary and uses decimal arithmetic. It adds the cost of each purchase before calculating the average buy price. It calculates each return as profit or loss divided by invested capital, multiplied by 100. Fees and dividends are excluded.

Each completed run replaces [portfolio_summary.csv](task_2_portfolio/portfolio_summary.csv) beside the script. The included report uses the example above. An empty run leaves the file unchanged. Each completed run also appends a timestamped copy to a local `portfolio_history.csv` file, which Git ignores. Use sample holdings if you plan to publish the report.

## Task 3 · [Automated file organizer](task_3_organizer/organizer.py)

Start with a test folder containing copies of a few files. On macOS, the following command previews a folder named `SortDemo` on your Desktop. Replace the path with your own folder if needed.

```sh
python3 task_3_organizer/organizer.py "$HOME/Desktop/SortDemo"
```

Review the source and destination printed for each file. To move the files, run the same command with `--apply`.

```sh
python3 task_3_organizer/organizer.py "$HOME/Desktop/SortDemo" --apply
```

| Folder | Example extensions |
| --- | --- |
| Documents | .pdf, .docx, .csv |
| Images | .jpg, .png, .heic |
| Videos | .mp4, .mov |
| Archives | .zip, .tar, .gz |
| Code | .py, .cpp, .js |
| Other | Unrecognized extensions and files without an extension |

The organizer scans one folder by default. Add `--recursive` to both commands to sort nested folders in place. Each folder gets its own categories as needed. Avoid sorting project folders or installed apps because moving files can break their internal paths.

The script skips category folders, hidden entries, symbolic links, common unfinished downloads and itself. Recursive mode also skips common Mac packages such as apps and Photos libraries. If a destination already contains `photo.jpg`, the next copy becomes `photo (1).jpg`. Permission errors appear in the terminal and other files continue processing. The final line counts planned or completed moves, skipped entries and errors.

## Task 4 · [Rule-based support chatbot](task_4_chatbot/chatbot.py)

```sh
python3 task_4_chatbot/chatbot.py
```

Paper Lane is a fictional stationery shop. Its prices, products and policies are examples stored in Python dictionaries. The chatbot uses regular expressions to match keywords, answers multiple questions in one message and remembers products within a session.

Try these messages in sequence.

| You type | What happens |
| --- | --- |
| What are your hours and return policy? | The bot answers both questions. |
| How much is a notebook? | It quotes PKR 650. |
| What colours does it come in? | It remembers the notebook and offers navy or green. |
| And the pen? | It switches to the pen and offers black or blue. |
| bye | The session ends. |

Type `help` for topics. Unknown questions bring up suggestions. Use `bye`, `exit` or `quit` to leave. The program runs offline and keeps no chat log.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

The [tests](tests/test_tasks.py) cover both game outcomes, all seven drawing stages, repeated guesses, invalid inputs, repeated purchases, portfolio totals and CSV output. They write reports to temporary folders.

[Organizer tests](tests/test_organizer.py) use temporary folders to check preview mode, sorting, duplicate names, recursion, permission failures and blocked destinations.

[Chatbot tests](tests/test_chatbot.py) check combined questions, follow-ups, clarification, unrecognized input and clean exits.
