#!/usr/bin/env python3
"""Offline customer support for Paper Lane, a fictional stationery shop."""

import re

HELP = ("Ask about opening hours, products, prices, colours, delivery, "
        "returns or payment. Type 'quit' to leave.")
FAQ = {
    r"hi|hey|hello|salam|good morning|good evening": "Hello! How can I help?",
    r"help|menu|faq|options": HELP,
    r"hours?|timings?|open|opening|close|closed|closing|weekends?|(?:mon|tues|wednes|thurs|fri|satur|sun)days?":
        "We open Monday to Saturday from 10 am to 7 pm Pakistan time. Sunday is closed.",
    r"products?|catalogue|catalog|what do you sell|what do you have":
        "We sell A5 notebooks and refillable pens.",
    r"delivery|deliver|shipping|ship|postage":
        "Delivery within Pakistan costs PKR 200 and takes 3 to 5 business days.",
    r"returns?|refunds?|exchange|exchanges":
        "Return unused items within 14 days with your receipt for a refund or exchange.",
    r"payment|pay|cash|card|cards|cod":
        "We accept cards and cash on delivery.",
    r"thanks|thank you": "You're welcome!",
}
PRODUCTS = {
    "notebook": {"price": "PKR 650", "colour": "navy or green", "details": "A5, 120 lined pages"},
    "pen": {"price": "PKR 250", "colour": "black or blue", "details": "refillable, 0.5 mm tip"},
}
QUESTIONS = {
    "price": r"prices?|pricing|how much|costs?",
    "colour": r"colou?rs?|shades?",
    "details": r"details|features?|specs|size|pages|tip|refillable",
}


def matches(pattern, text):
    # Whole words keep "hi" from matching inside "shipping".
    return re.search(r"\b(?:" + pattern + r")\b", text)


class Chatbot:
    def __init__(self):
        self.products = []
        self.questions = []
        self.waiting = False
        self.finished = False

    def reply(self, message):
        text = " ".join(re.findall(r"\w+", message.lower()))
        if not text:
            return "Please enter a question. " + HELP
        if re.fullmatch(r"(?:(?:thanks|thank you) )?(?:bye|goodbye|quit|exit)(?: please)?", text):
            self.finished = True
            return "Goodbye! Thanks for visiting Paper Lane."

        # Collect every matching FAQ once, even if the user asks several questions.
        answers = [answer for pattern, answer in FAQ.items() if matches(pattern, text)]
        named = [name for name in PRODUCTS if matches(name + "s?", text)]
        # A delivery cost is a shipping question, not a request for an item price.
        shipping = r"(?:delivery|shipping|postage)"
        query = re.sub(r"\bhow much (?:does )?" + shipping + r" costs?\b", "", text)
        query = re.sub(r"\bhow much (?:is |for )?(?:the )?" + shipping + r"\b", "", query)
        query = re.sub(r"\b(?:price|cost) of (?:the )?" + shipping + r"\b", "", query)
        query = re.sub(r"\b" + shipping + r" (?:costs?|prices?)\b", "", query)
        fields = [key for key, pattern in QUESTIONS.items() if matches(pattern, query)]
        if fields:
            self.questions = fields
        if named:
            self.products = named
        if named or fields:
            if not self.products:
                self.waiting = True
                answers.append("Which product do you mean, a notebook or a pen?")
            else:
                # Reuse the last question for follow-ups such as "And the pen?"
                if not fields and not self.waiting and not matches(r"and|about|instead|also", text):
                    self.questions = []
                for name in self.products:
                    info = PRODUCTS[name]
                    values = [info[key] for key in self.questions or info.keys()]
                    answers.append(name.title() + " — " + ", ".join(values) + ".")
                self.waiting = False
        return "\n".join(answers) or "I didn't understand that. " + HELP


def main():
    bot = Chatbot()
    print("Paper Lane | Demo stationery shop\nWelcome! " + HELP)
    while not bot.finished:
        try:
            message = input("\nYou > ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        print("Shop >", bot.reply(message))


if __name__ == "__main__":
    main()
