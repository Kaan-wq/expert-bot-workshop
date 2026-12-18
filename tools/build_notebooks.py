"""
Builds the workshop notebooks (student + solution versions) from ONE source: this file.

Edit the cells here, then run:   python tools/build_notebooks.py
Never edit the .ipynb files by hand: they are regenerated.
"""
import os
import sys
import nbformat as nbf

KIT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL = os.path.join(KIT, "solutions")
os.makedirs(SOL, exist_ok=True)

IMPORT_STUDENT = "from workshop_helpers import *\nimport math\nprint(\"✅ Ready!\")"
IMPORT_SOLUTION = ("import sys; sys.path.insert(0, '..')  # solutions live one folder down\n"
                   "from workshop_helpers import *\nimport math\nprint(\"✅ Ready!\")")


def md(t):
    return ("md", t.strip("\n"))


def code(student, solution=None):
    return ("code", student.strip("\n"), (solution if solution is not None else student).strip("\n"))


def build(name, cells):
    for variant, folder in (("student", KIT), ("solution", SOL)):
        nb = nbf.v4.new_notebook()
        nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
        for c in cells:
            if c[0] == "md":
                text = c[1]
                if variant == "solution" and text.startswith("# "):
                    text = text.replace("\n", "\n\n> 🔑 **Solution version** — try the normal notebook first!\n", 1)
                if variant == "solution":
                    text = text.replace("](assets/", "](../assets/")
                nb.cells.append(nbf.v4.new_markdown_cell(text))
            else:
                src = c[1] if variant == "student" else c[2]
                src = src.replace("__IMPORT__", IMPORT_STUDENT if variant == "student" else IMPORT_SOLUTION)
                if variant == "solution":
                    src = src.replace('load_cards("my_facts.txt")', 'load_cards("../my_facts.txt")')
                nb.cells.append(nbf.v4.new_code_cell(src))
        stem = name.split("_")[0]
        for i, cell in enumerate(nb.cells):
            cell["id"] = f"{stem}-{i:02d}"  # fixed ids: rebuilding gives identical files
        nbf.write(nb, os.path.join(folder, name))


# ---------------------------------------------------------------------------
# LEVEL 1
# ---------------------------------------------------------------------------
build("level1_words_as_arrows.ipynb", [
md("""
# Level 1 — Words as arrows 🏹

**Goal:** understand how a computer can measure that two things are *similar*. This is the secret behind every modern AI search.

**Time:** about 40 minutes. **You need:** no coding experience at all.

### How this notebook works
This page is made of **cells**. Grey boxes are **code cells**: click inside one and press **Shift + Enter** to run it. The result appears just below.

- Text boxes like this one are just for reading.
- When you see `...` in code, that's a blank for **you** to fill in.
- ✅ means you got it right, ❌ means try again (there's always a 💡 hint).
- Broke something? No stress: you can't damage anything. Fix the code and run the cell again.

👉 **Run the cell below now** (click inside it, then Shift + Enter).
"""),
code("__IMPORT__"),
md("""
## Mission 1 — Your first lines of code

Python can be used as a calculator. Run this:
"""),
code("7 * 6"),
md("""
A **variable** is a name for a value, like a labelled box. We write `name = value`.

Text goes between quotes `"like this"`. Replace the `...` with your first name (keep the quotes!), then run the cell.
"""),
code('my_name = "..."\nprint("Hello " + my_name + ", welcome to the workshop! 👋")',
     'my_name = "Alex"\nprint("Hello " + my_name + ", welcome to the workshop! 👋")'),
md("""
🎉 You just wrote code. That's the hard part done.

## Mission 2 — Turning animals into arrows

Let's describe animals with only **two numbers**, each from 0 to 10:
- **size**: how big it is
- **danger**: how dangerous it is

So a tiger is `(8, 9)`: big and very dangerous. A pair of numbers like this is called a **vector**. You can draw it as an **arrow** that starts at (0, 0).

👉 Add **two animals of your choice** to the list: remove the `#` at the start of the two `TODO` lines, change the names and numbers, then run.
"""),
code('''animals = {
    "mouse":    (1, 1),
    "cat":      (3, 3),
    "tiger":    (8, 9),
    "elephant": (10, 4),
    "shark":    (6, 10),
    "rabbit":   (3, 1),
    # "dog":    (5, 3),   # TODO: change me!
    # "wasp":   (0.5, 6), # TODO: change me!
}

plot_words(animals, title="Animals as arrows", xlabel="size", ylabel="danger")''',
'''animals = {
    "mouse":    (1, 1),
    "cat":      (3, 3),
    "tiger":    (8, 9),
    "elephant": (10, 4),
    "shark":    (6, 10),
    "rabbit":   (3, 1),
    "dog":      (5, 3),
    "wasp":     (0.5, 6),
}

plot_words(animals, title="Animals as arrows", xlabel="size", ylabel="danger")'''),
md("""
Look at the picture. 🤔 Some arrows **point in the same direction**, even if one is longer.

- The **direction** says what *kind* of thing it is (here: "big and dangerous" vs "big but calm").
- The **length** says *how much* of it there is.

So a good way to say "these two are similar" is: **their arrows point the same way**. Let's measure that with a number.

## Mission 3 — The dot product

For two arrows `a = (a1, a2)` and `b = (b1, b2)`, the **dot product** is:

> **a · b = a1 × b1 + a2 × b2**

Example with cat `(3, 3)` and tiger `(8, 9)`: `3 × 8 + 3 × 9 = 51`. In Python, `×` is written `*`:
"""),
code("dot_cat_tiger = 3 * 8 + 3 * 9\nprint(dot_cat_tiger)"),
md("👉 Your turn: compute the dot product of **mouse** `(1, 1)` and **elephant** `(10, 4)`."),
code('dot_mouse_elephant = ...\ncheck(dot_mouse_elephant, 14, hint="1 * 10 + 1 * 4")',
     'dot_mouse_elephant = 1 * 10 + 1 * 4\ncheck(dot_mouse_elephant, 14, hint="1 * 10 + 1 * 4")'),
md("""
## Mission 4 — The length of an arrow

The length of an arrow `(x, y)` comes from Pythagoras: **√(x² + y²)**.

In Python, `x**2` means x squared and `math.sqrt(...)` is the square root. Here's the tiger:
"""),
code("length_tiger = math.sqrt(8**2 + 9**2)\nprint(round(length_tiger, 2))"),
md("👉 Your turn: the length of the **cat** `(3, 3)`."),
code('length_cat = ...\ncheck(length_cat, 4.24, hint="math.sqrt(3**2 + 3**2)")',
     'length_cat = math.sqrt(3**2 + 3**2)\ncheck(length_cat, 4.24, hint="math.sqrt(3**2 + 3**2)")'),
md("""
## Mission 5 — Cosine similarity ⭐ (the big one)

Now we combine both:

> **cosine similarity = (a · b) ÷ (length of a × length of b)**

Dividing by the lengths removes the "how much" and keeps only the **direction**:

![Cosine similarity](assets/cosine.svg)

The result is always between −1 and 1:
- **1** → exactly the same direction (very similar)
- **0** → at a right angle (nothing in common)

👉 Use the three variables you already have: `dot_cat_tiger`, `length_cat` and `length_tiger`.
"""),
code('cos_cat_tiger = ...   # use dot_cat_tiger, length_cat and length_tiger\ncheck(cos_cat_tiger, 0.998, tolerance=0.002, hint="dot_cat_tiger / (length_cat * length_tiger)")',
     'cos_cat_tiger = dot_cat_tiger / (length_cat * length_tiger)\ncheck(cos_cat_tiger, 0.998, tolerance=0.002, hint="dot_cat_tiger / (length_cat * length_tiger)")'),
md("""
😮 **0.998!** For the computer, a cat and a tiger are almost the same *kind* of animal: both are as dangerous as they are big. The tiger is just "more" of it.

There's a ready-made function, `cosine`, that does all of this for you. Let's check it gives the same answer:
"""),
code('print(round(cosine(animals["cat"], animals["tiger"]), 3))\nprint("Angle between the arrows:", round(angle_between(animals["cat"], animals["tiger"]), 1), "degrees")'),
md("""
### 🎮 Play with it
Run the cell, then drag the sliders. Two questions to answer for yourself:
1. At what angle does the cosine reach **0**?
2. What happens to the cosine when you make the blue arrow **longer**? Why is that useful?
"""),
code("arrow_playground()"),
md("""
## Mission 6 — Compare everything at once (your first loop)

A `for` loop repeats something for every item in a list. This one compares **every animal** with the mouse:
"""),
code('''for name, arrow in animals.items():
    score = cosine(animals["mouse"], arrow)
    print(name, "→", round(score, 3))'''),
md("""
👉 **Challenge:** change `"mouse"` above to `"shark"`, run again, and answer below: which animal is the most similar to the shark? Why does that make sense when you look at the picture?

Write your answer between the quotes:
"""),
code('my_answer = "..."', 'my_answer = "The tiger: both arrows point almost the same way (big AND very dangerous)."'),
md("""
## 🧠 The big idea

With **2 numbers** we captured 2 features we picked ourselves (size and danger).

Real AI does the same thing with **sentences**, but with **384 numbers** each, and the features aren't chosen by a person: the AI learned them by reading huge amounts of text. Sentences with a similar **meaning** get arrows pointing the **same way**, and cosine similarity measures it.

That's how a search engine finds the right page even when you don't use the exact words. It's level 2!

---
### 🚩 Checkpoint 1
Go and see the adult. Explain **in your own words** what cosine similarity measures, and why the cat and the tiger score 0.998. Then open **`level2_meaning_machine.ipynb`**.
"""),
])

# ---------------------------------------------------------------------------
# LEVEL 2
# ---------------------------------------------------------------------------
build("level2_meaning_machine.ipynb", [
md("""
# Level 2 — The meaning machine 🧲

**Goal:** use a real AI model that turns any sentence into an arrow of 384 numbers, then play with it.

**Time:** about 40 minutes. Same rules: **Shift + Enter** to run, fill in the `...`.

The first run takes a few seconds while the model wakes up. It runs on **this laptop**: nothing goes to the internet.
"""),
code("__IMPORT__"),
code('show_vector("I love football")'),
md("""
That's what the AI "sees": 384 numbers. No human could say what each number means, but together they capture the **meaning** of the sentence.

## Mission 1 — Measure meaning

`compare(a, b)` gives the cosine similarity of two sentences (1 = same meaning). Run this:
"""),
code('''compare("I'm starving", "I would love a pizza")
compare("I'm starving", "My homework is due tomorrow")
compare("I'm starving", "I'm really hungry")'''),
md("""
Notice: *"I'm starving"* and *"I would love a pizza"* share **no word**, but the machine knows they're related.

👉 Try your own pairs. Replace the `...` text (keep the quotes) and run. Try to find:
1. two sentences that score **above 0.7**
2. two that score **below 0.1**
"""),
code('compare("...", "...")\ncompare("...", "...")',
     'compare("The match was cancelled because of the rain", "The game was called off due to bad weather")\ncompare("Penguins live in Antarctica", "My phone battery is dead")'),
md("""
### 👀 All pairs at once
A **similarity map** compares every sentence with every other one. Dark squares = close in meaning. Can you spot the two groups?
"""),
code('''similarity_map([
    "I'm starving",
    "Let's order a pizza",
    "What's for dinner?",
    "My laptop battery is dead",
    "The screen keeps freezing",
    "I need a new phone charger",
])'''),
md("""
## Mission 2 — Search by meaning 🔎

`most_similar(question, sentences)` ranks sentences from closest to furthest. This is **exactly** what a search engine for documents does.
"""),
code('''sentences = [
    "The stadium opens two hours before kick-off",
    "Tickets can be bought online or at the box office",
    "The club shop sells shirts and scarves",
    "Our striker scored twice on Saturday",
    "Parking is free for season ticket holders",
    "The canteen serves vegetarian food on Fridays",
    "The museum is closed on Mondays",
    "Training starts at 6 pm sharp",
]

most_similar("How do I get a seat for the next game?", sentences)'''),
md("👉 Change the question (keep the quotes) and see which sentence wins. Try a question that uses **none** of the words in the list."),
code('most_similar("...", sentences)', 'most_similar("Can I eat without meat there?", sentences)'),
md("""
## Mission 3 — Odd one out 🕵️
"""),
code('odd_one_out(["banana", "apple", "cherry", "laptop"])'),
md("👉 Make a **tricky** list where the odd one out is hard to spot, then run it. Can you fool the machine?"),
code('odd_one_out(["...", "...", "...", "..."])',
     'odd_one_out(["Paris", "London", "Madrid", "Mars"])'),
md("""
## Mission 4 — Beat the machine 🏆

Find **two sentences with no word in common** that still score **above 0.6**. The cell checks both rules for you.
"""),
code('''a = "..."
b = "..."

shared = set(a.lower().split()) & set(b.lower().split())
score = similarity(a, b)
print("Words in common:", shared if shared else "none 👍")
print("Similarity:", round(score, 2))
if not shared and score > 0.6:
    print("🏆 You beat the machine challenge!")
elif shared:
    print("❌ Your sentences share words. Rewrite one!")
else:
    print("❌ Not similar enough yet: get closer in meaning!")''',
'''a = "The kids are sleeping"
b = "Children taking a nap"

shared = set(a.lower().split()) & set(b.lower().split())
score = similarity(a, b)
print("Words in common:", shared if shared else "none 👍")
print("Similarity:", round(score, 2))
if not shared and score > 0.6:
    print("🏆 You beat the machine challenge!")
elif shared:
    print("❌ Your sentences share words. Rewrite one!")
else:
    print("❌ Not similar enough yet: get closer in meaning!")'''),
md("""
## Mission 5 — The map of meaning 🗺️

384 numbers can't be drawn. But we can squash them down to 2 (like a shadow of the arrows) and see which sentences are neighbours. Sentences about the same topic should form **groups**.
"""),
code('''meaning_map([
    "The goalkeeper saved a penalty",
    "Our team won the cup final",
    "The referee gave a red card",
    "I baked a chocolate cake",
    "Add two eggs and some flour",
    "The oven must be very hot",
    "The rocket reached orbit",
    "Astronauts live on the space station",
    "Mars has two small moons",
])'''),
md("👉 Make your **own map** with 3 topics you like, 3 sentences each. Do the groups appear?"),
code('''meaning_map([
    "...", "...", "...",
    "...", "...", "...",
    "...", "...", "...",
])''',
'''meaning_map([
    "Messi scored a free kick", "The match ended in a draw", "The coach changed the tactics",
    "Minecraft lets you build anything", "I found diamonds in a cave", "The creeper blew up my house",
    "The guitar solo was amazing", "The band played until midnight", "The drummer broke a stick",
])'''),
md("""
## 🧠 The big idea

The machine doesn't match **words**, it matches **meaning**. That means you can search a huge pile of text with a normal question and find the right passage, even if it's worded differently.

Now imagine 10,000 documents at a bank... or 20 facts about **your** favourite topic. Next level, you'll use this to give an AI a memory. 🤖

---
### 🚩 Checkpoint 2
Show the adult your best "beat the machine" pair and your meaning map. Question to discuss: *how could this help find the right page among thousands of documents?* Then open **`level3_build_your_expert_bot.ipynb`**.
"""),
])

# ---------------------------------------------------------------------------
# LEVEL 3
# ---------------------------------------------------------------------------
PROMPT_STUDENT = '''prompt = f"""You are a helpful expert. Answer the question using ONLY the facts below.
If the facts don't contain the answer, say "I don't know".
TODO: add one more instruction here, e.g. "Answer like an excited sports commentator."

FACTS:
{numbered(found)}

QUESTION: {question}
"""

print(prompt)'''
PROMPT_SOLUTION = PROMPT_STUDENT.replace(
    'TODO: add one more instruction here, e.g. "Answer like an excited sports commentator."',
    "Answer like an excited sports commentator, in two sentences maximum.")

build("level3_build_your_expert_bot.ipynb", [
md("""
# Level 3 — Build your own expert bot 🤖📇

**Goal:** give an AI a **memory**: your own fact cards. This technique is called **RAG** (*Retrieval-Augmented Generation*), and it's used everywhere in industry.

**Time:** about 60 minutes.

### The problem
An AI model only knows what it read during its training. It doesn't know **your** facts (your club, your dog, your school), and when it doesn't know... it often **invents** an answer that sounds confident. 😬

### The fix: RAG in 3 steps
1. **Retrieve**: search your fact cards for the ones closest in meaning to the question (that's level 2!)
2. **Augment**: paste those cards into the message you send to the AI
3. **Generate**: the AI answers, using the cards

![RAG in 3 steps](assets/rag.svg)

The AI model runs **on this laptop** (it's called *Llama*). It's slower than ChatGPT, so give it a few seconds per answer.
"""),
code("__IMPORT__"),
code('print(ask_ai("In one short sentence: what are you?"))'),
md("""
## Mission 1 — Catch the AI inventing things

The file `my_facts.txt` contains example cards about an imaginary basketball club, the *Riverside Rockets*. The AI has never heard of it. Let's ask anyway:
"""),
code('print(ask_ai("What is the name of the Riverside Rockets\' mascot, and what animal is it?"))'),
md("""
Did it make something up? (The real answer is in the cards: a raccoon called Bolt.) Remember this, we'll fix it.

## Mission 2 — Write your fact cards ✍️

1. On the left, double-click **`my_facts.txt`** to open it.
2. Read the instructions at the top, then **replace the example cards** with about **20 cards** on a topic **you** know well.
3. Include at least **3 secret facts** that no AI could know.
4. Save with **Ctrl + S** (or Cmd + S on a Mac), then come back here.

💡 Short on ideas? A sports team, a video game, your school, your town, a band, your pet, a hobby. Precise facts work best (names, numbers, dates).

When you're done, run this to load your cards:
"""),
code('cards = load_cards("my_facts.txt")\nfor card in cards[:3]:\n    print("-", card)'),
md("""
## Mission 3 — Step 1: Retrieve 🔎

👉 Write a question about one of your **secret** facts, then run. The chart shows how close **every** card is to your question; the 3 orange ones are what the AI will read.
"""),
code('question = "..."\nfound = search_chart(question, cards)',
     'question = "What do the players eat before a home game?"\nfound = search_chart(question, cards)'),
md("""
## Mission 4 — Step 2: Augment 📝

Now we build the message (the **prompt**) for the AI. The text that starts with `f` and three quotes is a text with holes: `{question}` is replaced by your question and `{numbered(found)}` by the cards found.

👉 Replace the `TODO` line with an instruction of your choice to give your bot a personality. Then run and **read** what the AI will receive.
"""),
code(PROMPT_STUDENT, PROMPT_SOLUTION),
md("## Mission 5 — Step 3: Generate 🤖"),
code("answer = ask_ai(prompt)\nprint(answer)"),
md("""
🎉 **Your bot just answered using YOUR facts.** That's RAG.

## Mission 6 — Make it a real bot

A **function** packs several steps under one name, so we can reuse them. `def` creates it, and `return` gives back the result. This one does all 3 RAG steps:
"""),
code('''def ask_my_bot(question):
    found = search(question, cards, show=False)          # 1. Retrieve
    prompt = f"""You are a helpful expert. Answer the question using ONLY the facts below.
If the facts don't contain the answer, say "I don't know".

FACTS:
{numbered(found)}

QUESTION: {question}
"""                                                      # 2. Augment
    return ask_ai(prompt)                                # 3. Generate

print(ask_my_bot("..."))''',
'''def ask_my_bot(question):
    found = search(question, cards, show=False)          # 1. Retrieve
    prompt = f"""You are a helpful expert. Answer the question using ONLY the facts below.
If the facts don't contain the answer, say "I don't know".

FACTS:
{numbered(found)}

QUESTION: {question}
"""                                                      # 2. Augment
    return ask_ai(prompt)                                # 3. Generate

print(ask_my_bot("Who is the coach of the Rockets?"))'''),
md("""
## Mission 7 — The big test: with vs without memory 🥊

👉 Write 3 questions about your **secret** facts. The loop asks each one **without** your cards and **with** your cards.
"""),
code('''my_questions = [
    "...",
    "...",
    "...",
]

for q in my_questions:
    print("❓", q)
    print("   WITHOUT cards:", ask_ai(q + " Answer in one sentence."))
    print("   WITH cards:   ", ask_my_bot(q))
    print()''',
'''my_questions = [
    "What do the players eat before a home game?",
    "What does the hidden scoreboard button do?",
    "What is the record score of the Rockets?",
]

for q in my_questions:
    print("❓", q)
    print("   WITHOUT cards:", ask_ai(q + " Answer in one sentence."))
    print("   WITH cards:   ", ask_my_bot(q))
    print()'''),
md("""
## Mission 8 — The trap 🪤

A good bot says *"I don't know"* instead of inventing. Ask something that is **not** in your cards. Does it resist?
"""),
code('print(ask_my_bot("..."))', 'print(ask_my_bot("Who won the 1986 football World Cup?"))'),
md("""
## 🧠 The big idea

The AI didn't become smarter: we gave it the **right pages to read** at the right moment. That's how companies make AI answer about their own documents, without retraining the model.

But one question remains: **how do we know the bot really used the card, and didn't make it up?** That's level 4, and it's exactly what the adult works on.

---
### 🚩 Checkpoint 3
Demo your bot to the adult: ask it your secret questions live! Then open **`level4_make_it_prove_it.ipynb`**.
"""),
])

# ---------------------------------------------------------------------------
# LEVEL 4
# ---------------------------------------------------------------------------
VERIFIER_STUDENT = '''def my_verifier(reply, cards):
    quote = str(reply.get("quote") or "")

    # Rule 1: there must be a quote
    if quote == "":
        return False, "You gave no quote. Copy the exact words from a card."

    # Rule 2: the card number must exist
    try:
        card_number = int(reply.get("card"))
    except (TypeError, ValueError):
        return False, "You didn't say which card you used."
    if card_number < 1 or card_number > len(cards):
        return False, f"Card {card_number} doesn't exist. Use a number between 1 and {len(cards)}."
    card = cards[card_number - 1]

    # Rule 3 (YOUR JOB): the quote must really be in the card
    if ...:
        return False, "This quote is not in that card. Copy the words exactly."

    return True, "ok"'''
VERIFIER_SOLUTION = VERIFIER_STUDENT.replace(
    "    if ...:\n        return False, \"This quote is not in that card.",
    "    if quote.lower() not in card.lower():\n        return False, \"This quote is not in that card.")

build("level4_make_it_prove_it.ipynb", [
md("""
# Level 4 — Make it prove it 🔍✅

**Goal:** stop the AI from bluffing. It must **quote** the exact words it relies on, and **your code** checks the quote. If the check fails, the AI gets feedback and tries again.

That loop (AI answers → code checks → feedback → retry) is what makes an **agent**. It's how the systems the adult builds at work stay trustworthy:

![The agent loop](assets/agent.svg)

**Time:** about 30–40 minutes.
"""),
code('__IMPORT__\ncards = load_cards("my_facts.txt")'),
md("""
## Mission 1 — Read an AI reply

We'll ask the AI to answer in a structured way, as a **dictionary** (`dict`): labels with values. You read a value with `reply["label"]`.
"""),
code('''example_reply = {
    "answer": "A raccoon called Bolt",
    "card": 4,
    "quote": "mascot is a raccoon called Bolt",
}

print(example_reply["answer"])
print(example_reply["quote"])'''),
md("""
## Mission 2 — Write the verifier 🛡️

A **verifier** is plain code, not AI: it can't be fooled by a confident tone. It returns two things: `True`/`False` (accepted or not) and a **feedback message** for the AI.

Rules 1 and 2 are written for you. 👉 **Rule 3 is your job:** reject the reply if the quote is **not in** the card.

💡 In Python, `"cat" in "the cat sleeps"` is `True`, and `"dog" not in "the cat sleeps"` is also `True`. Use `.lower()` on both texts so capital letters don't matter.
"""),
code(VERIFIER_STUDENT, VERIFIER_SOLUTION),
md("""
## Mission 3 — Test your verifier 🧪

Before trusting a checker, we test it. Here are three fake AI replies: one honest, one with an **invented quote**, one citing a card that **doesn't exist**. Your verifier should accept only the first.
"""),
code('''honest     = {"answer": "test", "card": 1, "quote": cards[0][:25]}
invented   = {"answer": "test", "card": 1, "quote": "The moon is made of cheese"}
wrong_card = {"answer": "test", "card": 99, "quote": cards[0][:25]}

check(my_verifier(honest, cards)[0], True, hint="An honest quote must be accepted.")
check(my_verifier(invented, cards)[0], False, hint="Rule 3: an invented quote must be rejected.")
check(my_verifier(wrong_card, cards)[0], False, hint="Rule 2 should reject card 99.")'''),
md("""
Three ✅? Your verifier works. 🎉

## Mission 4 — Run the agent 🔁

`run_agent` does the full loop:
1. searches your cards,
2. asks the AI for an answer **plus** the card number **plus** the exact quote,
3. runs **your** verifier,
4. if it's rejected, sends your feedback back to the AI and tries again (3 tries max).

If nothing can be proven, it's **flagged for a human**, never hidden.
"""),
code('run_agent("...", cards, my_verifier)',
     'run_agent("What do the players eat before a home game?", cards, my_verifier)'),
md("👉 Try your other secret questions, and one question that isn't in your cards. What happens?"),
code('run_agent("...", cards, my_verifier)', 'run_agent("Who won the 1986 World Cup?", cards, my_verifier)'),
md("""
## ⭐ Bonus mission — A stricter verifier

At work, one check is: *does the value match the quote?* Let's do a mini version: **every number in the answer must also appear in the quote**. (If the bot says "131 points", the quote had better contain 131!)

💡 `re.findall(r"\\d+", text)` gives the list of all numbers in a text. Complete Rule 4, then rerun Mission 3 and Mission 4 with `strict_verifier`.
"""),
code('''import re

def strict_verifier(reply, cards):
    ok, feedback = my_verifier(reply, cards)   # rules 1, 2 and 3 first
    if not ok:
        return ok, feedback

    # Rule 4 (YOUR JOB): every number in the answer must be in the quote
    numbers_in_answer = re.findall(r"\\d+", str(reply.get("answer")))
    numbers_in_quote = re.findall(r"\\d+", str(reply.get("quote")))
    for number in numbers_in_answer:
        if ...:
            return False, f"The number {number} is in your answer but not in your quote."

    return True, "ok"

run_agent("What is the record score?", cards, strict_verifier)''',
'''import re

def strict_verifier(reply, cards):
    ok, feedback = my_verifier(reply, cards)   # rules 1, 2 and 3 first
    if not ok:
        return ok, feedback

    # Rule 4 (YOUR JOB): every number in the answer must be in the quote
    numbers_in_answer = re.findall(r"\\d+", str(reply.get("answer")))
    numbers_in_quote = re.findall(r"\\d+", str(reply.get("quote")))
    for number in numbers_in_answer:
        if number not in numbers_in_quote:
            return False, f"The number {number} is in your answer but not in your quote."

    return True, "ok"

run_agent("What is the record score?", cards, strict_verifier)'''),
md("""
## 🏁 You did it!

In one afternoon, starting from zero, you:

1. turned words into **vectors** and measured similarity with **cosine similarity**,
2. used a real **embedding model** to search by meaning,
3. built a **RAG** bot that answers from your own facts,
4. made it an **agent** whose answers are **checked by code** before anyone trusts them.

That's the same architecture used by real AI systems in banks and tech companies. Seriously.

---
### 🚩 Final checkpoint
Show the adult your agent catching a bad answer. Then tell them which part was the most surprising, and what you'd build next with this. 🚀
"""),
])

print("notebooks built in", KIT)
