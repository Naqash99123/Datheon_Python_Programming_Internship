import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from task_4_chatbot.chatbot import Chatbot, main


class ChatbotTests(unittest.TestCase):
    def setUp(self):
        self.bot = Chatbot()

    def test_many_questions(self):
        reply = self.bot.reply("  HELLO!  Opening hours, delivery and refunds?? ")
        for phrase in ["Hello", "10 am", "PKR 200", "14 days"]:
            self.assertIn(phrase, reply)

    def test_product_memory(self):
        self.assertIn("650", self.bot.reply("How much is a notebook?"))
        self.assertIn("green", self.bot.reply("What colors are available?"))
        self.assertIn("blue", self.bot.reply("And the pen?"))

    def test_clarification(self):
        self.assertIn("Which product", self.bot.reply("Prices?"))
        self.assertEqual(self.bot.reply("Pen"), "Pen — PKR 250.")

    def test_multiple_products_and_fields(self):
        reply = self.bot.reply("Prices and colours of pens and notebooks?")
        for phrase in ["650", "250", "navy", "black"]:
            self.assertIn(phrase, reply)

    def test_word_boundaries_and_delivery_cost(self):
        self.bot.reply("notebook")
        reply = self.bot.reply("How much is shipping?")
        self.assertNotIn("Hello", reply)
        self.assertNotIn("650", reply)
        self.assertIn("200", reply)

    def test_unknown_and_empty(self):
        for message in ["  ", "???", "weather tomorrow", "exiting"]:
            self.assertIn("Ask about", self.bot.reply(message))
            self.assertFalse(self.bot.finished)

    def test_exit_commands(self):
        for command in ["Bye!", " EXIT ", "quit", "Thanks, bye."]:
            bot = Chatbot()
            self.assertIn("Goodbye", bot.reply(command))
            self.assertTrue(bot.finished)

    def test_interrupted_input(self):
        for error in [EOFError, KeyboardInterrupt]:
            with patch("builtins.input", side_effect=error), redirect_stdout(io.StringIO()) as out:
                main()
            self.assertIn("Goodbye", out.getvalue())

    def test_price_and_delivery_follow_up(self):
        self.bot.reply("Tell me about the pen")
        reply = self.bot.reply("Price and delivery?")
        self.assertIn("250", reply)
        self.assertIn("200", reply)

    def test_delivery_after_product_question(self):
        self.bot.reply("How much is a pen?")
        for question in ["How much does delivery cost?", "How much is the shipping?",
                         "Cost of postage?", "Delivery price?"]:
            reply = self.bot.reply(question)
            self.assertIn("PKR 200", reply)
            self.assertNotIn("PKR 250", reply)
