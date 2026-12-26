# Datheon Python Programming Internship

Naqash Naveed · Tasks 1 and 2

Both programs run in a terminal using Python 3.8 or later. They use only the Python standard library and work offline. Download and extract the repository or clone it, then open a terminal in the project folder. On Windows, you can replace `python3` with `py`.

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

Each completed run replaces [portfolio_summary.csv](task_2_portfolio/portfolio_summary.csv) beside the script. The included report uses the example above. An empty run leaves the file unchanged. Each run also appends a timestamped copy to a local `portfolio_history.csv` file, which Git ignores. Use sample holdings if you plan to publish the report.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

The [tests](tests/test_tasks.py) cover both game outcomes, all seven drawing stages, repeated guesses, invalid inputs, repeated purchases, portfolio totals and CSV output. They write reports to temporary folders.
