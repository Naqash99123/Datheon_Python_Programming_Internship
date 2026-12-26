import csv
import io
import unittest
from contextlib import redirect_stdout
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from task_1_hangman import hangman
from task_2_portfolio import portfolio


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


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "report.csv"
        report = patch.object(portfolio, "REPORT", self.path)
        report.start()
        self.addCleanup(report.stop)

    @patch.object(portfolio, "load_prices", new=lambda path: {
        "AAPL": Decimal("200"), "MSFT": Decimal("420"), "NVDA": Decimal("125")
    })
    def test_example(self):
        simulate(portfolio.main, ["aapl", "180", "2", "MSFT", "450", "1", "NVDA", "125", "4", ""])
        with self.path.open() as file:
            rows = list(csv.DictReader(file))
        self.assertEqual([r["Return %"] for r in rows], ["11.11", "-6.67", "0.00", "0.76"])
        self.assertEqual(list(rows[-1].values())[-4:], ["1310.00", "1320.00", "10.00", "0.76"])

    def test_two_runs_preserve_history(self):
        for quantity in ["1", "3"]:
            simulate(portfolio.main, ["AAPL", "180", quantity, ""])
        with self.path.with_name("portfolio_history.csv").open() as file:
            history = list(csv.DictReader(file))
        self.assertEqual([r["Ticker"] for r in history], ["AAPL", "TOTAL"] * 2)
        self.assertEqual([history[i]["Shares"] for i in (0, 2)], ["1", "3"])
        with self.path.open() as file:
            self.assertEqual(next(csv.DictReader(file))["Shares"], "3")

    def test_repeat_purchases(self):
        rows = portfolio.summarize({"ABC": [(Decimal("1.10"), 2), (Decimal("1.40"), 1)]},
                                   {"ABC": Decimal("1.50")})
        self.assertEqual(rows[0][1:3], (3, Decimal("1.20")))
        self.assertEqual(rows[-1][-2:], (Decimal("3.60"), Decimal("4.50")))

    def test_bad_prices(self):
        for entry in ["0", "-1", "1.255", "NaN", "Inf", "", "1e10"]:
            with self.assertRaises(ValueError):
                portfolio.price(entry)

    def test_retry(self):
        output = simulate(portfolio.main, ["xyz", "AAPL", "0", "AAPL", "1", "1.5", "AAPL", "200", "1", ""])
        self.assertIn("Choose a ticker", output)
        self.assertIn("whole number", output)
        self.assertTrue(self.path.exists())

    def test_empty_keeps_report(self):
        self.path.write_text("previous")
        simulate(portfolio.main, [""])
        self.assertEqual(self.path.read_text(), "previous")

    def test_duplicate_quotes(self):
        self.path.write_text("ticker,price_usd\nABC,1\nabc,2\n")
        with self.assertRaises(ValueError):
            portfolio.load_prices(self.path)


if __name__ == "__main__":
    unittest.main()
