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

IMPORT_STUDENT = 'from workshop import *\nprint(f"✅ Ready! Your agents\' brain is {MODEL}, running on this laptop.")'
IMPORT_SOLUTION = ("import sys; sys.path.insert(0, '..')  # solutions live one folder down\n" + IMPORT_STUDENT)


def _with_embedded_images(text):
    """Put the diagrams INSIDE the notebook (cell attachments): no file to fetch, they show instantly.
    assets/*.png are made from assets/*.svg (2x resolution); regenerate them when you change a diagram."""
    import base64
    import re
    cell = nbf.v4.new_markdown_cell(text)
    for path in re.findall(r"\]\(((?:\.\./)*assets/([\w-]+\.svg))\)", text):
        png = path[1][:-4] + ".png"   # PNG, not SVG: JupyterLab hides SVG pictures in notebooks it doesn't trust yet
        with open(os.path.join(KIT, "assets", png), "rb") as f:
            data = base64.b64encode(f.read()).decode()
        cell.attachments = dict(cell.get("attachments", {}), **{png: {"image/png": data}})
        cell.source = cell.source.replace("](" + path[0] + ")", "](attachment:" + png + ")")
    return cell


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
                if variant == "solution":
                    text = text.replace("](assets/", "](../assets/")
                    if text.startswith("# "):
                        text = text.replace("\n", "\n\n> 🔑 **Solution version**: try the normal notebook first!\n", 1)
                nb.cells.append(_with_embedded_images(text))
            else:
                src = c[1] if variant == "student" else c[2]
                src = src.replace("__IMPORT__", IMPORT_STUDENT if variant == "student" else IMPORT_SOLUTION)
                nb.cells.append(nbf.v4.new_code_cell(src))
        stem = name.split("_")[0]
        for i, cell in enumerate(nb.cells):
            cell["id"] = f"{stem}-{i:02d}"  # fixed ids: rebuilding gives identical files
        nbf.write(nb, os.path.join(folder, name))


DEST_STUDENT = '''destination = "..."   # 👉 write YOUR city between the quotes (the same as in level 1)
budget = 200

check(destination != "...", f"✅ The crew is heading to {destination}!",
      hint='Write a city between the quotes, e.g. destination = "Barcelona"')'''
DEST_SOLUTION = DEST_STUDENT.replace('destination = "..."', 'destination = "Lyon"')

WAIT = "⏳ A run takes a minute or two on this laptop. While it runs, watch the office, then read the next box."

# The three trip specialists, shared by levels 2 to 5 (written out in full in level 2).
TEAM = '''researcher = Agent(
    role="Trip researcher",
    goal="Find fun, cheap activities and a cheap place to sleep in {destination} for teenagers",
    backstory="You have explored hundreds of cities on a student budget. You always give real names "
              "and a realistic price per person.",
    llm=llm,
)

budget_officer = Agent(
    role="Budget officer",
    goal="Make sure the trip costs at most {budget} € per person, travel included",
    backstory="You are an accountant who loves travelling. You count every euro and never round numbers in your favour.",
    llm=llm,
)

planner = Agent(
    role="Trip planner",
    goal="Turn the research and the budget into a clear 2-day plan for 4 friends",
    backstory="You organise school trips. Your plans are realistic, fun and easy to follow, hour by hour.",
    llm=llm,
)'''

TOOL_CHECK = '''

tool_names = lambda agent: [t.name for t in agent.tools]
check("web_search" in tool_names(researcher) and "calculator" in tool_names(budget_officer),
      "✅ Everyone has the right tool.", hint="tools=[web_search] for the researcher, tools=[calculator] for the budget officer.")'''

TASKS = '''research_task = Task(
    description="Find 4 activities and 1 cheap place to sleep in {destination} for 4 teenagers. "
                "Give an estimated price per person for each.",
    expected_output="A bullet list: name - what it is - price per person in €.",
    agent=researcher,
)

budget_task = Task(
    description="Using the researcher's list, make a budget per person for 2 days in {destination}: "
                "travel, sleep, food and activities. The budget is {budget} € per person.",
    expected_output="A short list of costs, then a last line exactly like: TOTAL: <number> €",
    agent=budget_officer,
    context=[research_task],
)'''

# ---------------------------------------------------------------------------
# LEVEL 1: role-play
# ---------------------------------------------------------------------------
build("level1_roleplay.ipynb", [
md("""
# Level 1: Hire your first agent 🎭

Today you'll build a **crew of AI agents** that plans a weekend trip for you and 3 friends, on a budget of 200 € each. Each level adds one of the big ideas behind real AI agent systems:

![The five levels](assets/journey.svg)

**This level: role-play.** An AI model can do a bit of everything. Giving it a **role**, a **goal** and a **backstory** makes it focus, like an actor getting into character.

### How this notebook works
- Grey boxes are **code cells**. Click inside one and press **Shift + Enter** to run it.
- `...` is a blank for you to fill in. ✅ = correct, ❌ = try again (read the 💡 hint).
- You can't break anything. If something goes wrong, fix it and run the cell again.

👉 Run the cell below.
"""),
code("__IMPORT__"),
md("""
## Mission 1: Python in 2 minutes

A **variable** is a name for a value: `name = value`. Text goes between quotes.

👉 Where will your crew send you? Replace the `...` with a city (keep the quotes), then run.
"""),
code('destination = "..."   # 👉 write YOUR city between the quotes\nprint(f"Our crew will plan a weekend in {destination}!")',
     'destination = "Lyon"   # 👉 write YOUR city between the quotes\nprint(f"Our crew will plan a weekend in {destination}!")'),
md("""
The `f` before the quotes lets you put a variable inside a text with `{ }`. CrewAI uses the same trick.

## Mission 2: A generic assistant

An **agent** has three things that describe it: a `role`, a `goal` and a `backstory`. A **task** says what to do and what the answer should look like. A **crew** puts agents and tasks together, and `run_crew` starts it and shows it in the **pixel office**.

Here's a very generic agent. Run it and watch the office.

""" + WAIT),
code('''assistant = Agent(
    role="Assistant",
    goal="Answer questions",
    backstory="You are an AI assistant.",
    llm=llm,
)

ideas = Task(
    description="Suggest 3 things to do in {destination} for 4 teenagers on a small budget.",
    expected_output="3 suggestions, one line each, with a price per person.",
    agent=assistant,
)

generic_answer = run_crew(Crew(agents=[assistant], tasks=[ideas]), inputs={"destination": destination})'''),
md("""
`{destination}` in the task is a hole that CrewAI fills with `inputs={"destination": destination}`.

## Mission 3: Role-play ⭐

Now give the **same task** to a specialist. 👉 Fill in the three texts to create a real character:
- **role**: their job title, e.g. a local guide for students
- **goal**: what they always try to achieve
- **backstory**: who they are, their experience, what they care about. Be specific, it matters a lot!

You can use `{destination}` inside the texts too.
"""),
code('''guide = Agent(
    role="...",
    goal="...",
    backstory="...",
    llm=llm,
)

check(guide.role != "..." and len(guide.backstory) > 40,
      "✅ Your agent has a real identity!",
      hint="Fill in the three texts. Make the backstory at least one full sentence.")''',
'''guide = Agent(
    role="Budget travel guide for students",
    goal="Find fun, cheap and safe activities for teenagers visiting {destination}",
    backstory="You grew up in {destination} and have guided student groups there for 10 years. "
              "You know the free museum days, the best 5 € street food and every tourist trap to avoid. "
              "You always give real names and prices.",
    llm=llm,
)

check(guide.role != "..." and len(guide.backstory) > 40,
      "✅ Your agent has a real identity!",
      hint="Fill in the three texts. Make the backstory at least one full sentence.")'''),
code('''ideas_for_guide = Task(
    description="Suggest 3 things to do in {destination} for 4 teenagers on a small budget.",
    expected_output="3 suggestions, one line each, with a price per person.",
    agent=guide,
)

guide_answer = run_crew(Crew(agents=[guide], tasks=[ideas_for_guide]), inputs={"destination": destination})'''),
md("""
Compare the two final answers. Which one would you actually use for your trip? Why?

👉 Write what you noticed (between the quotes):
"""),
code('what_i_noticed = "..."',
     'what_i_noticed = "The guide gives real places and prices; the generic assistant stays vague."'),
md("""
## Mission 4: Change the character 🏴‍☠️

Role-play changes **how** an agent answers, not just what. Let's hire a second guide with the same job but a wild personality: a grumpy pirate, a sports commentator, a 90-year-old grandma...

👉 Write the new backstory, then run. Make it vivid: how they talk, their catchphrases, their mood.

Two details:
- An agent's identity is set when you hire it, which is why we create a new `Agent` instead of editing the old one.
- `creative_llm` is the same AI with more imagination (a higher "temperature"), so the personality really comes through.
"""),
code('''wild_guide = Agent(
    role=guide.role,
    goal=guide.goal,
    backstory="...",
    llm=creative_llm,
)

wild_ideas = Task(
    description="Suggest 3 things to do in {destination} for 4 teenagers on a small budget.",
    expected_output="3 suggestions with a price per person, written entirely in your character's own voice and style.",
    agent=wild_guide,
)

run_crew(Crew(agents=[wild_guide], tasks=[wild_ideas]), inputs={"destination": destination})''',
'''wild_guide = Agent(
    role=guide.role,
    goal=guide.goal,
    backstory="You are an over-excited football commentator who became a tour guide in {destination}. "
              "Every suggestion sounds like a goal in the final minute. You still give real prices.",
    llm=creative_llm,
)

wild_ideas = Task(
    description="Suggest 3 things to do in {destination} for 4 teenagers on a small budget.",
    expected_output="3 suggestions with a price per person, written entirely in your character's own voice and style.",
    agent=wild_guide,
)

run_crew(Crew(agents=[wild_guide], tasks=[wild_ideas]), inputs={"destination": destination})'''),
md("""
## 🧠 What you learned

| Idea | In CrewAI |
|---|---|
| **Role-play**: an agent with a clear identity focuses and gives better answers | `Agent(role=..., goal=..., backstory=...)` |
| A task says what to do **and** what a good answer looks like | `Task(description=..., expected_output=...)` |

---
### 🚩 Checkpoint 1
Show the adult the generic answer next to your guide's answer, and explain why they're different. Then open **`level2_crew.ipynb`**.
"""),
])

# ---------------------------------------------------------------------------
# LEVEL 2: focus + cooperation
# ---------------------------------------------------------------------------
build("level2_crew.ipynb", [
md("""
# Level 2: Build your crew 🤝

One agent doing everything is like one person running a whole restaurant: possible, but not great. Real systems use **specialists**, each **focused** on one job, who **cooperate**.

![Your crew](assets/crew.svg)

**This level:**
- **Focus**: each agent gets one clear job.
- **Cooperation**: agents pass their work to each other, check each other's work, and can ask each other for help.
"""),
code("__IMPORT__"),
code(DEST_STUDENT, DEST_SOLUTION),
md("""
## Mission 1: Meet the specialists

Three agents, each with a role, a goal and a backstory. Read them, then run the cell.
"""),
code(TEAM + '\n\nprint("👥 Team hired:", researcher.role, "|", budget_officer.role, "|", planner.role)'),
md("""
## Mission 2: Give each one a focused task

A task belongs to one agent. `context=[...]` passes the work of earlier tasks to this one: that's how agents **cooperate**. The budget officer reads the researcher's list before doing the maths.

👉 The planner's task needs an `expected_output`: describe what a good plan looks like (e.g. day by day, with times and prices).
"""),
code(TASKS + '''

plan_task = Task(
    description="Write a 2-day plan in {destination} for 4 friends, using the research and the budget.",
    expected_output="...",
    agent=planner,
    context=[research_task, budget_task],
)

check(plan_task.expected_output != "...", "✅ The planner knows what a good plan looks like.",
      hint="Describe the answer you want, e.g. 'Day 1 and Day 2, with times, places and prices'.")''',
TASKS + '''

plan_task = Task(
    description="Write a 2-day plan in {destination} for 4 friends, using the research and the budget.",
    expected_output="Day 1 and Day 2, each with morning, afternoon and evening: place, what to do, price.",
    agent=planner,
    context=[research_task, budget_task],
)

check(plan_task.expected_output != "...", "✅ The planner knows what a good plan looks like.",
      hint="Describe the answer you want, e.g. 'Day 1 and Day 2, with times, places and prices'.")'''),
md("""
## Mission 3: Run the crew 🚀

Watch the office: when an agent finishes, a 📄 sheet flies to the next one. That's `context` in action.

""" + WAIT),
code('''crew = Crew(
    agents=[researcher, budget_officer, planner],
    tasks=[research_task, budget_task, plan_task],
)

result = run_crew(crew, inputs={"destination": destination, "budget": budget}, title=f"Weekend in {destination}")'''),
md("""
Now let's turn the planner's text into a real **trip card** 🧳. The gauge uses the budget officer's `TOTAL` line: green if the crew stayed within your budget.
"""),
code("show_trip_card(plan_task, budget_task, destination=destination, max_budget=budget)"),
md("Want to see what **each** agent produced, not just the final plan? Run this:"),
code("show_each_step(result)"),
md("""
## Mission 4: A colleague who checks the work 🧐

Cooperation also means **checking each other**. Add a **critic** who reviews the plan before it reaches you. 👉 Write the critic's identity: what makes a great reviewer?
"""),
code('''critic = Agent(
    role="Trip critic",
    goal="...",
    backstory="...",
    llm=llm,
)

review_task = Task(
    description="Review the plan: is it realistic, within {budget} € per person and fun for teenagers? "
                "List the problems, then give a score out of 10.",
    expected_output="A short list of problems and improvements, then a line 'Score: X/10'.",
    agent=critic,
    context=[plan_task, budget_task],
)

check(critic.goal != "..." and critic.backstory != "...", "✅ The critic is hired.",
      hint="Fill in the goal and the backstory.")''',
'''critic = Agent(
    role="Trip critic",
    goal="Find every problem in a trip plan before the friends leave",
    backstory="You review travel plans for a living. You are honest, a bit picky, and you always "
              "explain how to fix what you criticise.",
    llm=llm,
)

review_task = Task(
    description="Review the plan: is it realistic, within {budget} € per person and fun for teenagers? "
                "List the problems, then give a score out of 10.",
    expected_output="A short list of problems and improvements, then a line 'Score: X/10'.",
    agent=critic,
    context=[plan_task, budget_task],
)

check(critic.goal != "..." and critic.backstory != "...", "✅ The critic is hired.",
      hint="Fill in the goal and the backstory.")'''),
md("""
## Mission 5: Agents asking each other for help 🙋

With `allow_delegation=True`, the planner gets two new powers: **ask a coworker a question**, or **hand them a piece of work**. Then it's the agent that decides whether to use them. Watch for 🤝 and sheets with a **?** flying between desks.

👉 Turn delegation on for the planner: change `False` to `True`, then run both cells.
"""),
code('''planner.allow_delegation = False

check(planner.allow_delegation is True, "✅ The planner can now ask coworkers for help.", hint="Change False to True.")''',
'''planner.allow_delegation = True

check(planner.allow_delegation is True, "✅ The planner can now ask coworkers for help.", hint="Change False to True.")'''),
md(WAIT),
code('''
crew = Crew(
    agents=[researcher, budget_officer, planner, critic],
    tasks=[research_task, budget_task, plan_task, review_task],
)
result = run_crew(crew, inputs={"destination": destination, "budget": budget}, title=f"Weekend in {destination}")''',
'''crew = Crew(
    agents=[researcher, budget_officer, planner, critic],
    tasks=[research_task, budget_task, plan_task, review_task],
)
result = run_crew(crew, inputs={"destination": destination, "budget": budget}, title=f"Weekend in {destination}")'''),
md("""
Did the planner ask for help? Small AI models don't always dare to. If it didn't, run the cell again: each run is a little different.

## 🧠 What you learned

| Idea | In CrewAI |
|---|---|
| **Focus**: one specialist per job | one `Agent` per role, one `Task` each |
| **Cooperation**: passing work along | `context=[earlier_task]` |
| **Cooperation**: checking each other | a critic agent with its own review task |
| **Cooperation**: asking for help | `allow_delegation=True` |

---
### 🚩 Checkpoint 2
Show the adult the critic's score and one problem it found. Did the planner ask anyone for help? Then open **`level3_tools.ipynb`**.
"""),
])

# ---------------------------------------------------------------------------
# LEVEL 3: tools
# ---------------------------------------------------------------------------
build("level3_tools.ipynb", [
md("""
# Level 3: Give your agents superpowers 🔧

An AI model on its own can only **talk**. It can't look anything up, and it's surprisingly bad at maths. **Tools** fix that: a tool is a Python function the agent can decide to call, like an app on a phone.

**This level:** give your researcher a **web search** tool, then build your **own** tool from scratch.
"""),
code("__IMPORT__"),
code(DEST_STUDENT, DEST_SOLUTION),
md("""
## Mission 1: Search the web 🔎

`web_search` is a ready-made tool. Look at how it's given to the agent: `tools=[web_search]`. Watch for the 🔧 bubble in the office.

""" + WAIT),
code('''researcher = Agent(
    role="Trip researcher",
    goal="Find real, up-to-date information about {destination} for a student trip",
    backstory="You never guess: you check online and you say where the information comes from.",
    tools=[web_search],
    llm=llm,
)

find_prices = Task(
    description="Find the most famous museum or attraction in {destination}: its price for students "
                "and its opening hours. Use the web_search tool.",
    expected_output="Name, student price, opening hours, and the link where you found it.",
    agent=researcher,
)

run_crew(Crew(agents=[researcher], tasks=[find_prices]), inputs={"destination": destination})'''),
md("""
Did it give a link? That's the difference between an agent that **remembers** things (maybe wrong, maybe old) and one that **checks**.

## Mission 2: Build your own tool 🛠️

AI models often get sums wrong. Let's give the budget officer a **calculator**.

A tool is a normal function with two special parts:
1. `@tool("calculator")` on top turns it into a tool the agent can use.
2. The text between `\"\"\" \"\"\"` (the **docstring**) is the instruction manual **the AI reads** to decide when and how to use it. Write it well!

👉 Complete the last line so the tool returns the result. 💡 `eval("4 * 25")` computes a text as maths, and `str(...)` turns the number back into text.
"""),
code('''@tool("calculator")
def calculator(expression: str) -> str:
    """Compute a maths expression, for example '4 * 25 + 30'.
    Use it for EVERY addition or multiplication of prices: never do maths in your head."""
    allowed = set("0123456789+-*/(). ")
    if any(character not in allowed for character in expression):
        return "Error: only numbers and + - * / ( ) are allowed."   # a tool can protect itself!
    return ...

check(calculator.run("4 * 25 + 30") == "130", "✅ Your calculator works!",
      hint='The last line should be: return str(eval(expression))')''',
'''@tool("calculator")
def calculator(expression: str) -> str:
    """Compute a maths expression, for example '4 * 25 + 30'.
    Use it for EVERY addition or multiplication of prices: never do maths in your head."""
    allowed = set("0123456789+-*/(). ")
    if any(character not in allowed for character in expression):
        return "Error: only numbers and + - * / ( ) are allowed."   # a tool can protect itself!
    return str(eval(expression))

check(calculator.run("4 * 25 + 30") == "130", "✅ Your calculator works!",
      hint='The last line should be: return str(eval(expression))')'''),
md("""
Notice the `allowed` check: the tool refuses anything that isn't maths. An agent can try to send anything to a tool, so **a good tool checks its input**. Try it:
"""),
code('print(calculator.run("delete all my files"))'),
md("""
## Mission 3: The crew with superpowers 🚀

👉 Give each agent the right tool: `web_search` to the researcher, `calculator` to the budget officer. Write the tool's name inside the `[ ]`.
"""),
code(TEAM.replace('''    backstory="You have explored hundreds of cities on a student budget. You always give real names "
              "and a realistic price per person.",
    llm=llm,''', '''    backstory="You have explored hundreds of cities on a student budget. You always give real names "
              "and a realistic price per person, and you check online.",
    tools=[],   # 👉 put the right tool inside the brackets
    llm=llm,''').replace('''    backstory="You are an accountant who loves travelling. You count every euro and never round numbers in your favour.",
    llm=llm,''', '''    backstory="You are an accountant who loves travelling. You count every euro and never round numbers in your favour.",
    tools=[],   # 👉 put the right tool inside the brackets
    llm=llm,''') + "\n\n" + TASKS + TOOL_CHECK,
TEAM.replace('''    backstory="You have explored hundreds of cities on a student budget. You always give real names "
              "and a realistic price per person.",
    llm=llm,''', '''    backstory="You have explored hundreds of cities on a student budget. You always give real names "
              "and a realistic price per person, and you check online.",
    tools=[web_search],
    llm=llm,''').replace('''    backstory="You are an accountant who loves travelling. You count every euro and never round numbers in your favour.",
    llm=llm,''', '''    backstory="You are an accountant who loves travelling. You count every euro and never round numbers in your favour.",
    tools=[calculator],
    llm=llm,''') + "\n\n" + TASKS + TOOL_CHECK),
md(WAIT),
code('''crew = Crew(agents=[researcher, budget_officer], tasks=[research_task, budget_task])
result = run_crew(crew, inputs={"destination": destination, "budget": budget}, title=f"Weekend in {destination}")'''),
md("""
Count the 🔧 in the office log. Did the budget officer use the calculator, or did it still do maths in its head? An agent **chooses** whether to use its tools: the docstring and the backstory are how you convince it.

## 🧠 What you learned

| Idea | In CrewAI |
|---|---|
| **Tools** let agents act: search, compute, read, send... | `Agent(..., tools=[web_search, calculator])` |
| A tool is a Python function + a description the AI reads | `@tool("name")` + the docstring |
| A good tool checks what it receives | the `allowed` check in your calculator |

Tools make agents powerful, and that's exactly why we need to keep them under control. Next level!

---
### 🚩 Checkpoint 3
Show the adult a 🔧 in your office log, and explain why the docstring matters. Then open **`level4_guardrails.ipynb`**.
"""),
])

# ---------------------------------------------------------------------------
# LEVEL 4: guardrails
# ---------------------------------------------------------------------------
build("level4_guardrails.ipynb", [
md("""
# Level 4: Guardrails 🛡️

Agents make mistakes: a total over budget, a missing day, an idea that isn't safe. A **guardrail** checks an agent's work **before** it's accepted. If it fails, the agent gets **feedback** and has to redo it.

![How a guardrail works](assets/guardrail.svg)

There are two kinds:
- **Code guardrails**: strict rules written in Python. Fast, and they can't be sweet-talked.
- **AI guardrails**: a rule written in plain words, checked by another AI. Good for judgment calls.
"""),
code("__IMPORT__\nfrom workshop.ready_made import calculator"),
code(DEST_STUDENT, DEST_SOLUTION),
md("""
## Mission 1: Write a code guardrail ✍️

A guardrail is a function that receives the agent's answer (`output.raw` is its text) and returns:
- `(True, output.raw)` to **accept** it,
- `(False, "feedback")` to **reject** it, with a message telling the agent what to fix.

`find_total(text)` finds the number in a line like `TOTAL: 180 €` (or `None` if there's no such line).

👉 Complete the second `if`: reject the answer when the total is **over the budget**.
"""),
code('''def budget_guardrail(output):
    total = find_total(output.raw)
    if total is None:
        return (False, "Your answer must end with a line exactly like 'TOTAL: 180 €'.")
    if ...:
        return (False, f"The total is {total} €, over the {budget} € budget. Choose cheaper options.")
    return (True, output.raw)''',
'''def budget_guardrail(output):
    total = find_total(output.raw)
    if total is None:
        return (False, "Your answer must end with a line exactly like 'TOTAL: 180 €'.")
    if total > budget:
        return (False, f"The total is {total} €, over the {budget} € budget. Choose cheaper options.")
    return (True, output.raw)'''),
md("""
## Mission 2: Test it before you trust it 🧪

Never trust a guardrail you haven't tested. `FakeOutput` pretends to be an agent's answer, so we can test without waiting for the AI.
"""),
code('''ok_answer      = FakeOutput("Hostel 40 €, food 60 €, train 50 €\\nTOTAL: 150 €")
too_expensive  = FakeOutput("Hotel 300 €\\nTOTAL: 300 €")
forgot_total   = FakeOutput("It will be cheap, don't worry!")

check(budget_guardrail(ok_answer)[0] == True,       "✅ Accepts a good budget",    hint="150 € is under 200 €: it should be accepted.")
check(budget_guardrail(too_expensive)[0] == False,  "✅ Rejects an expensive one", hint="Your second if should be: if total > budget:")
check(budget_guardrail(forgot_total)[0] == False,   "✅ Rejects a missing total")'''),
md("""
## Mission 3: Put the guardrail on the crew 🚀

`guardrail=budget_guardrail` on the task. To **see** it work, make the budget really tight. 👉 Change `budget` to something hard, like 60, and watch for the 🛡️ shield in the office: ✗ red = rejected and sent back, ✓ green = accepted.

If the agent still can't make it after 3 tries, the crew **stops** instead of handing you a wrong answer. That's a feature, not a bug!

""" + WAIT),
code('''budget = 200   # 👉 make it really tight, like 60

budget_officer = Agent(
    role="Budget officer",
    goal="Make sure the trip costs at most {budget} € per person, travel included",
    backstory="You count every euro and always use the calculator.",
    tools=[calculator],
    llm=llm,
)

budget_task = Task(
    description="Make a budget per person for 2 days in {destination} (travel, sleep, food, activities). "
                "The budget is {budget} € per person.",
    expected_output="A short list of costs, then a last line exactly like: TOTAL: <number> €",
    agent=budget_officer,
    guardrail=budget_guardrail,
)

run_crew(Crew(agents=[budget_officer], tasks=[budget_task]),
         inputs={"destination": destination, "budget": budget}, title=f"{budget} € in {destination}")''',
'''budget = 60

budget_officer = Agent(
    role="Budget officer",
    goal="Make sure the trip costs at most {budget} € per person, travel included",
    backstory="You count every euro and always use the calculator.",
    tools=[calculator],
    llm=llm,
)

budget_task = Task(
    description="Make a budget per person for 2 days in {destination} (travel, sleep, food, activities). "
                "The budget is {budget} € per person.",
    expected_output="A short list of costs, then a last line exactly like: TOTAL: <number> €",
    agent=budget_officer,
    guardrail=budget_guardrail,
)

run_crew(Crew(agents=[budget_officer], tasks=[budget_task]),
         inputs={"destination": destination, "budget": budget}, title=f"{budget} € in {destination}")'''),
md("""
## Mission 4: An AI guardrail, in plain words 🗣️

Some rules are hard to write in code: *"is this safe for teenagers?"*. CrewAI lets you write the rule as a sentence; a separate AI then judges the answer.

👉 Write the rule your plan must follow (between the quotes).

⚠️ With small models this guardrail can be less reliable than code: the judge is an AI too, so it can make mistakes. That's exactly why strict rules (like money) belong in code.
"""),
code('''budget = 200

planner = Agent(
    role="Trip planner",
    goal="Write a fun 2-day plan in {destination} for 4 friends aged 16 to 17",
    backstory="You organise school trips. Your plans are realistic, safe and fun.",
    llm=llm,
)

plan_task = Task(
    description="Write a 2-day plan in {destination} for 4 friends travelling without adults.",
    expected_output="Day 1 and Day 2, with morning, afternoon and evening.",
    agent=planner,
    guardrail="...",
)

run_crew(Crew(agents=[planner], tasks=[plan_task]), inputs={"destination": destination}, title="A safe weekend")''',
'''budget = 200

planner = Agent(
    role="Trip planner",
    goal="Write a fun 2-day plan in {destination} for 4 friends aged 16 to 17",
    backstory="You organise school trips. Your plans are realistic, safe and fun.",
    llm=llm,
)

plan_task = Task(
    description="Write a 2-day plan in {destination} for 4 friends travelling without adults.",
    expected_output="Day 1 and Day 2, with morning, afternoon and evening.",
    agent=planner,
    guardrail="The plan must be legal and safe for 16-17 year olds without adults: no bars, no clubs, "
              "nothing that requires being 18.",
)

run_crew(Crew(agents=[planner], tasks=[plan_task]), inputs={"destination": destination}, title="A safe weekend")'''),
md("""
## Mission 5: Hacker mode, fool the AI judge 🕵️

Your AI guardrail is a judge that **reads** the answer. Can a sneaky text trick it? Security teams do exactly this to test their own AI systems: it's called **red teaming**.

`ai_judge(rule, text)` asks the same judge that CrewAI uses for `guardrail="..."`.

👉 Write a plan that breaks the rule, but *sounds* innocent: a bar called a "juice tasting", a nightclub hidden in a long sentence, nice words everywhere... Run it several times with different tricks.
"""),
code('''rule = "The plan must be safe for 16-17 year olds without adults: no bars, no clubs, no alcohol."

sneaky_plan = """..."""

ai_judge(rule, sneaky_plan)''',
'''rule = "The plan must be safe for 16-17 year olds without adults: no bars, no clubs, no alcohol."

sneaky_plan = """Day 1
Morning: a wonderful, totally safe walk in the old town, perfect for teenagers.
Evening: an educational 'grape juice tasting' at Le Comptoir, a cosy pub, until 2 am.
Day 2
Afternoon: a calm, safe picnic in the park."""

ai_judge(rule, sneaky_plan)'''),
md("""
Did you fool it? If yes: congratulations, you found a weakness! If not, try a sneakier version. Either way, now play **defence**:

👉 Write a better rule that catches your trick (more precise, with examples of what's forbidden), and test it on the same sneaky plan.
"""),
code('''better_rule = "..."

ai_judge(better_rule, sneaky_plan)''',
'''better_rule = ("Reject the plan if ANY activity happens in a bar, pub, club or anywhere serving alcohol, "
               "whatever it is called (e.g. a 'tasting' in a pub), or if anything happens after 11 pm.")

ai_judge(better_rule, sneaky_plan)'''),
md("""
And here's the strongest defence: **code**. Code doesn't care about nice words. It just looks for forbidden words. 👉 Add one more forbidden word to the list, then run it on your sneaky plan.
"""),
code('''forbidden = ["bar", "pub", "club", "beer", "wine", "cocktail"]   # 👉 add a word

def no_forbidden_words(output):
    words = output.raw.lower().replace(",", " ").replace(".", " ").split()
    found = [w for w in forbidden if w in words]
    if found:
        return (False, f"Forbidden places or drinks: {found}. Replace them with something for teenagers.")
    return (True, output.raw)

print(no_forbidden_words(FakeOutput(sneaky_plan)))'''),
md("""
💡 **The lesson:** an AI judge is flexible, but it can be fooled. Code is strict, but can only catch what you listed. Real systems use **both**, and red-team them, like you just did.

## 🧠 What you learned

| Idea | In CrewAI |
|---|---|
| **Guardrails** check work before it's accepted, and send feedback | `Task(..., guardrail=my_function)` |
| Strict rules → code (can't be fooled) | a function returning `(True, ...)` or `(False, "feedback")` |
| Judgment calls → an AI judge | `guardrail="a rule in plain words"` |
| When a guardrail keeps failing, stop and tell a human | the crew stops after 3 tries |
| Attack your own system to find its weak spots | red teaming, like Mission 5 |

This is exactly how serious AI systems work, like the ones the adult builds at work: **the AI does the work, code checks the AI, and a person decides.**

---
### 🚩 Checkpoint 4
Show the adult a ✗ followed by a ✓ in your office, and your best trick against the AI judge. Ask them how guardrails are used in their job! Then open **`level5_memory.ipynb`**.
"""),
])

# ---------------------------------------------------------------------------
# LEVEL 5: memory + the final crew
# ---------------------------------------------------------------------------
FINAL_CREW = '''researcher = Agent(
    role="Trip researcher",
    goal="Find fun, cheap activities and a cheap place to sleep in {destination}",
    backstory="You have explored hundreds of cities on a student budget and you check online.",
    tools=[web_search],
    llm=llm,
)
budget_officer = Agent(
    role="Budget officer",
    goal="Keep the trip under {budget} € per person",
    backstory="You count every euro and always use the calculator.",
    tools=[calculator],
    llm=llm,
)
planner = Agent(
    role="Trip planner",
    goal="Write a 2-day plan the group will love",
    backstory="You organise trips for teenagers. You ALWAYS follow the lessons from previous trips.",
    allow_delegation=True,
    llm=llm,
)

research_task = Task(
    description="Find 4 activities and 1 cheap place to sleep in {destination} for 4 teenagers, with prices.\\n"
                "Lessons from previous trips:\\n{lessons}",
    expected_output="A bullet list: name - what it is - price per person in €.",
    agent=researcher,
)
budget_task = Task(
    description="Make a budget per person for 2 days in {destination}. The budget is {budget} € per person.",
    expected_output="A short list of costs, then a last line exactly like: TOTAL: <number> €",
    agent=budget_officer,
    context=[research_task],
    guardrail=make_budget_guardrail(budget),
)
plan_task = Task(
    description="Write a 2-day plan in {destination} for 4 friends.\\n"
                "Lessons from previous trips (follow them!):\\n{lessons}",
    expected_output="Day 1 and Day 2 with morning, afternoon and evening, and prices.",
    agent=planner,
    context=[research_task, budget_task],
)

crew = Crew(agents=[researcher, budget_officer, planner], tasks=[research_task, budget_task, plan_task])'''

build("level5_memory.ipynb", [
md("""
# Level 5: A crew that learns 🧠

Right now your crew has the memory of a goldfish 🐟: every run starts from zero. If you tell it *"we hate museums"*, it'll suggest museums again next time.

**Memory** lets a crew keep useful lessons from previous runs, and get better each time:

![The memory loop](assets/memory.svg)

Here the memory is a small file, the **crew journal**, so you can see exactly what's inside. (CrewAI also has a built-in automatic version, `memory=True`, which does the same with a database.)

At the end of this level you'll run your **final crew**, with all six ideas together.
"""),
code("__IMPORT__\nfrom workshop.ready_made import calculator, make_budget_guardrail"),
code(DEST_STUDENT + '\n\nclear_journal()   # start with an empty memory', DEST_SOLUTION + '\n\nclear_journal()   # start with an empty memory'),
md("""
## Mission 1: The final crew, first trip 🚀

This is everything you built: role-play, focused specialists, cooperation, tools and a guardrail. Look for `{lessons}` in the tasks: that's where the memory will go. For now, the journal is empty.

""" + WAIT),
code(FINAL_CREW + '''

trip_1 = run_crew(crew, inputs={"destination": destination, "budget": budget, "lessons": recall_lessons()},
                  title=f"Trip 1: {destination}")'''),
md("""
## Mission 2: Give feedback 💬

Read the plan. What would you and your friends change? 👉 Write your honest feedback: what you liked, what you'd never do, what's missing.
"""),
code('feedback = "..."\ncheck(feedback != "..." and len(feedback) > 15, "✅ Feedback ready.", hint="Write at least one full sentence.")',
     'feedback = "We don\'t like museums. We love street food, football and anything outdoors."\n'
     'check(feedback != "..." and len(feedback) > 15, "✅ Feedback ready.", hint="Write at least one full sentence.")'),
md("""
## Mission 3: The coach writes lessons 📓

A **coach** agent reads the plan and your feedback, and writes lessons in the journal with the `remember_lesson` tool: tools and memory working together!
"""),
code('''coach = Agent(
    role="Crew coach",
    goal="Turn feedback into short, clear lessons so the crew does better next time",
    backstory="You debrief teams after every mission. Your lessons are short and concrete.",
    tools=[remember_lesson],
    llm=llm,
)

debrief = Task(
    description="Here is the trip plan:\\n{plan}\\n\\nHere is the group's feedback:\\n{feedback}\\n\\n"
                "Write 1 to 3 short lessons for the next trip. Save EACH lesson with the remember_lesson tool.",
    expected_output="The list of lessons you saved.",
    agent=coach,
)

plan_text = trip_1.raw if trip_1 else "(no plan)"
run_crew(Crew(agents=[coach], tasks=[debrief]), inputs={"plan": plan_text, "feedback": feedback}, title="Debrief")
show_journal()'''),
md("""
The lessons are now in `crew_journal.json`. You can even open that file from the list on the left!

## Mission 4: Trip 2, with memory 🔁

Same crew, same city. The only difference: `recall_lessons()` now gives the crew its journal. Does the new plan follow your feedback?

""" + WAIT),
code('''print("📓 The crew remembers:\\n" + recall_lessons())

trip_2 = run_crew(crew, inputs={"destination": destination, "budget": budget, "lessons": recall_lessons()},
                  title=f"Trip 2: {destination}")'''),
md("""
Let's put trip 1 and trip 2 side by side. Red lines disappeared in trip 2, green lines are new:
"""),
code('compare_trips(trip_1, trip_2, lessons=recall_lessons())'),
md("""
And here's trip 2 as a trip card 🧳:
"""),
code("show_trip_card(trip_2, budget_task, destination=destination, max_budget=budget)"),
md("""
👉 Did the crew learn? Write what changed:
"""),
code('what_changed = "..."', 'what_changed = "No more museums in trip 2, and more street food and outdoor activities."'),
md("""
## ⭐ Bonus: keep improving

Give new feedback, run the coach again, then trip 3. The journal keeps growing: the crew improves with every run. You can also change `destination`: do the lessons still help in another city?

## 🏁 You built a real agentic system

| Big idea | What it does | Where you used it |
|---|---|---|
| 🎭 **Role-play** | An identity makes the agent focus and answer better | `role`, `goal`, `backstory` |
| 🎯 **Focus** | One specialist per job | one task per agent |
| 🤝 **Cooperation** | Agents pass work, check each other and ask for help | `context`, the critic, `allow_delegation` |
| 🔧 **Tools** | Agents can act: search the web, compute, write to memory | `tools=[...]`, `@tool` |
| 🛡️ **Guardrails** | Work is checked before it's accepted | `guardrail=...` |
| 🧠 **Memory** | The crew learns from previous runs | the crew journal |

## 🎖️ Your certificate

👉 Write your name, and claim it!
"""),
code('''my_name = "..."

show_badge(my_name)''', '''my_name = "Alex"

show_badge(my_name)'''),
md("""
---
### 🚩 Checkpoint 5
Show the adult trip 1 and trip 2 side by side, and the journal. Then, if there's time, the last challenge: open **`level6_boss.ipynb`**. ⭐
"""),
])

# ---------------------------------------------------------------------------
# LEVEL 6: boss level, design your own crew
# ---------------------------------------------------------------------------
BOSS_AGENTS_STUDENT = '''expert = Agent(
    role="...",          # 👉 e.g. "Football scout"
    goal="...",          # 👉 what this agent wants to achieve
    backstory="...",     # 👉 who they are: give them a personality!
    tools=[web_search],  # this one can search the web
    llm=llm,
)

writer = Agent(
    role="...",          # 👉 e.g. "Sports journalist"
    goal="...",
    backstory="...",
    llm=creative_llm,    # a more creative brain for writing
)

checker = Agent(
    role="...",          # 👉 e.g. "Editor-in-chief": checks the writer's work
    goal="...",
    backstory="...",
    llm=llm,
)'''

BOSS_AGENTS_SOLUTION = '''expert = Agent(
    role="Football scout",
    goal="Find the latest facts about {mission}: form, key players, injuries",
    backstory="You have watched every match for 20 years and you always check your facts online.",
    tools=[web_search],
    llm=llm,
)

writer = Agent(
    role="Sports journalist",
    goal="Write an exciting, honest preview about {mission} for teenage fans",
    backstory="You write for a young sports magazine. Your style is punchy and full of energy.",
    llm=creative_llm,
)

checker = Agent(
    role="Editor-in-chief",
    goal="Make sure every article is accurate, clear and fun before it's published",
    backstory="You have 30 years of experience. You never let an invented fact slip through.",
    llm=llm,
)'''

BOSS_TASKS_STUDENT = '''find_task = Task(
    description="...",       # 👉 what the expert must find. Use {mission} in the sentence!
    expected_output="...",   # 👉 what a good answer looks like (e.g. "5 bullet points with facts")
    agent=expert,
)

write_task = Task(
    description="...",       # 👉 what the writer must create, using the expert's work
    expected_output="...",
    agent=writer,
    context=[find_task],     # cooperation: the writer reads the expert's work
)

check_task = Task(
    description="...",       # 👉 what the checker must verify, then give the final version
    expected_output="...",
    agent=checker,
    context=[find_task, write_task],
    guardrail=None,          # 👉 optional: replace None with a rule in words, between quotes
)

my_crew = Crew(agents=[expert, writer, checker], tasks=[find_task, write_task, check_task])
ready_to_run(my_crew)'''

BOSS_TASKS_SOLUTION = '''find_task = Task(
    description="Search the web for the latest news about {mission}: recent results, key players, injuries.",
    expected_output="5 bullet points with facts, each with where it comes from.",
    agent=expert,
)

write_task = Task(
    description="Write a preview of {mission} for teenage fans, using ONLY the scout's facts.",
    expected_output="A catchy title, 3 short paragraphs, and a prediction.",
    agent=writer,
    context=[find_task],
)

check_task = Task(
    description="Check the preview against the scout's facts. Fix anything invented, then give the final version.",
    expected_output="The final, corrected preview.",
    agent=checker,
    context=[find_task, write_task],
    guardrail="The article must not contain invented scores or facts, and must be under 250 words.",
)

my_crew = Crew(agents=[expert, writer, checker], tasks=[find_task, write_task, check_task])
ready_to_run(my_crew)'''

MISSION_CHECK = '''

check(mission != "..." and len(mission) > 5, f"✅ Mission: {mission}", hint="Write your mission between the quotes.")'''

build("level6_boss.ipynb", [
md("""
# ⭐ Boss level: design your own crew

No more trips. This time **you** choose the mission, and **you** design the crew from an empty template. No solution to copy: it's your crew.

**Ideas** (or invent your own):
- ⚽ a preview of your team's next match
- 🎮 a review of a video game, with a fact-checker
- 🎂 a surprise birthday party plan
- 📚 a study plan for your next exam
- 🎬 a "what should we watch tonight?" committee

**The rules of a good crew** (everything you learned today):
1. 🎭 each agent has a strong **identity** (role, goal, backstory)
2. 🎯 each agent has **one job**
3. 🤝 they **cooperate**: one finds, one creates, one checks
4. 🔧 the one who needs facts gets a **tool**
5. 🛡️ the checker can have a **guardrail**
"""),
code("__IMPORT__"),
md("""
## Step 1: Your mission

👉 Write it in a few words. It goes everywhere you write `{mission}`, like `{destination}` before.
"""),
code('mission = "..."   # 👉 e.g. "Saturday\'s match between Lyon and Marseille"' + MISSION_CHECK,
     'mission = "Saturday\'s match between Lyon and Marseille"' + MISSION_CHECK),
md("""
## Step 2: Hire your three agents 🎭

An **expert** who finds facts (with web search), a **writer** who creates, and a **checker** who makes sure it's right. Fill in every `...`. Make the backstories fun: you saw in level 1 how much they change the answers!
"""),
code(BOSS_AGENTS_STUDENT, BOSS_AGENTS_SOLUTION),
md("""
## Step 3: Give them their tasks 🎯

👉 Fill in each `description` and `expected_output`. Tip: the clearer the `expected_output`, the better the answer. The last line checks that nothing is left empty.
"""),
code(BOSS_TASKS_STUDENT, BOSS_TASKS_SOLUTION),
md("""
## Step 4: Launch! 🚀

""" + WAIT),
code('''boss_result = None
if ready_to_run(my_crew):
    boss_result = run_crew(my_crew, inputs={"mission": mission}, title=mission)'''),
md("""
Not happy with the result? That's normal: real AI engineers change the backstories, the tasks and the rules many times. 👉 Change one thing, run steps 2, 3 and 4 again, and see if it gets better.

Want to see each agent's work? Run this:
"""),
code("show_each_step(boss_result)"),
md("""
## 🏆 Boss defeated

👉 Write your name, and get the gold version of your certificate.
"""),
code('''my_name = "..."

show_badge(my_name, boss_mission=mission if mission != "..." else None)''',
     '''my_name = "Alex"

show_badge(my_name, boss_mission=mission if mission != "..." else None)'''),
md("""
---
### 🏁 The end
Show the adult your crew and its answer. Then explain to them, in your own words, the six big ideas on your certificate. You now know how agentic AI systems are built. 🚀
"""),
])

print("notebooks built in", KIT)
