# Build your own AI crew 🤖🤝

A self-guided, ~3-hour workshop where a complete beginner (built for a 16–17-year-old who has never written code) builds a **crew of AI agents with CrewAI** that plans a weekend trip for 4 friends on a 200 € budget, and watches the agents work in a live **pixel-art office**.

![The six levels](assets/journey.svg)

Each level adds one of the key ideas behind real agentic systems:

| Level | Notebook | Big idea | What he builds |
|---|---|---|---|
| 1 | `level1_roleplay.ipynb` | 🎭 **Role-play** | a generic assistant vs a specialist with a real backstory |
| 2 | `level2_crew.ipynb` | 🎯 **Focus** + 🤝 **Cooperation** | researcher, budget officer, planner and critic passing work along and asking each other for help; the plan becomes a trip card |
| 3 | `level3_tools.ipynb` | 🔧 **Tools** | web search, plus his own calculator tool |
| 4 | `level4_guardrails.ipynb` | 🛡️ **Guardrails** | a budget check in code, a safety rule in plain words, then *hacker mode*: he tries to fool the AI judge and fixes the rule |
| 5 | `level5_memory.ipynb` | 🧠 **Memory** | a coach that writes lessons; trip 1 and trip 2 side by side; his certificate |
| ⭐ | `level6_boss.ipynb` | **Boss level** | he designs his own 3-agent crew for a mission he chooses (match preview, game review…) and earns the gold certificate |

Every exercise is fill-in-the-blank with an instant ✅ / ❌ check and a 💡 hint, and every crew run plays out in the pixel office (agents typing, tool bubbles, papers flying between desks, guardrail shields turning ✓ or ✗). A 🚩 checkpoint ends each level: a 5-minute chat with you.

The AI model runs **locally with Ollama**. Only the web search tool (level 3) needs internet.

---

## Setup (once, with internet: about 30 min and 5 GB)

Use a laptop with **16 GB of RAM if possible** (8 GB works with the smaller model, see below) and about 8 GB free.

### On a Mac (recommended: everything stays inside the workshop folder)

1. Install the two tools with [Homebrew](https://brew.sh) (install Homebrew first if `brew` isn't found):
   ```bash
   brew install uv ollama
   ```
   `uv` brings its own Python 3.12, so the Mac's Python doesn't matter. Homebrew's Ollama does **not** start at login.
2. Get the workshop: `git clone https://github.com/Kaan-wq/expert-bot-workshop.git` (or on GitHub: **Code → Download ZIP**, then unzip), and open a Terminal in that folder (`cd expert-bot-workshop`).
3. Run the setup:
   ```bash
   bash setup/setup_mac_linux.sh
   ```
   It puts Python in `.uv/`, the packages in `.venv/` and the AI model (4.7 GB) in `.ollama/`, all inside the folder.
4. **Do the dry run** (a few minutes). Ollama must be running, so open a **second** Terminal tab in the same folder and run:
   ```bash
   OLLAMA_MODELS="$PWD/.ollama" ollama serve
   ```
   Then, in the first tab:
   ```bash
   source .venv/bin/activate && python setup/check_setup.py
   ```
   It checks the install, then runs real mini-crews to measure **how fast the model is**, whether it **actually uses tools**, and whether the **AI guardrail** works. It ends with a verdict and advice. Afterwards, stop Ollama with Ctrl+C in the second tab.

### On Windows

1. Install **Python 3.12** ([python.org](https://www.python.org/downloads/)), ticking *"Add python.exe to PATH"*. CrewAI supports 3.10 to 3.13, **not 3.14**.
2. Install **Ollama** ([ollama.com/download](https://ollama.com/download)) and open it once.
3. Download the workshop (**Code → Download ZIP** on GitHub, then unzip), open PowerShell in the folder and run:
   `powershell -ExecutionPolicy Bypass -File setup\setup_windows.ps1`
4. **Do the dry run** (Ollama open): `.venv\Scripts\python.exe setup\check_setup.py`

On Windows, Python and Ollama are installed system-wide and the model goes to Ollama's usual folder: the cleanup script lists what to uninstall afterwards.

### Then, on any computer

- **Move `solutions/` off his laptop.** It holds the solved version of every notebook.
- Print [`docs/student_guide.md`](docs/student_guide.md).

**On the day:**
- **Mac:** double-click `start_workshop.command` (the first time, macOS may refuse to open it: right-click → **Open**, or run `bash start_workshop.command` in a Terminal). It starts Ollama with the model from the folder, opens JupyterLab, and stops Ollama when you're done (Ctrl+C twice in its window, or close the window).
- **Windows:** open the Ollama app, then double-click `start_workshop.bat`.

### Choosing the model

| Model | Download | Good for |
|---|---|---|
| `qwen2.5:7b` (default) | 4.7 GB | better tool use and delegation; needs ~16 GB RAM to be comfortable |
| `qwen2.5:3b` | 1.9 GB | older or 8 GB laptops; faster, but uses tools less reliably |

To switch: `ollama pull qwen2.5:3b`, then set `WORKSHOP_MODEL=qwen2.5:3b` before starting (or edit `workshop/model.py`).

## Cleaning up afterwards

From the repo folder, after closing JupyterLab:
- macOS / Linux: `bash setup/cleanup_mac_linux.sh`
- Windows: `powershell -ExecutionPolicy Bypass -File setup\cleanup_windows.ps1`

This removes everything the workshop created: `.venv`, `.uv`, `.ollama`, CrewAI's files, the crew journal, the small key file CrewAI keeps in the user profile, and the AI model (add `--keep-model` / `-KeepModel` to keep it). It then lists what's left and how to remove it: the Ollama app (which starts at login), pip's cache, Python, and the folder itself.

## Running the day

| Time | Level | Checkpoint question |
|---|---|---|
| 0:00 | 1. Role-play | "Why is the specialist's answer better than the generic one?" |
| 0:30 | 2. Crew | "What did the critic catch? Did the planner ask anyone for help?" |
| 1:10 | Break | |
| 1:20 | 3. Tools | "Why does the docstring matter? Why does the calculator check its input?" |
| 1:55 | 4. Guardrails | "Why are money rules in code, and safety rules in words? How did you fool the AI judge?" (a good moment to show your Lynx slide) |
| 2:35 | 5. Memory | "What did the crew learn between trip 1 and trip 2?" |
| 3:10 | ⭐ Boss level | "Explain the six ideas on your certificate" (optional: only if there's time) |

Crew runs take **1 to 3 minutes** on a laptop CPU: the office keeps it watchable, and each notebook tells him to read ahead while it runs. Running late? Levels 1–4 already cover five of the six ideas, and the boss level is a bonus.

| If… | Then… |
|---|---|
| "The crew stopped with an error" | Is Ollama open? Then rerun the cell: small models sometimes stumble. |
| A guardrail stops the crew | That's expected with a very tight budget: the message explains it. |
| The planner never delegates / an agent ignores its tool | Normal with small models: rerun once, or switch to `qwen2.5:7b`. |
| Everything is very slow | Switch to `qwen2.5:3b` (see above). |
| A notebook seems stuck | **Kernel → Restart Kernel**, then run the cells from the top. |

---

## For reviewers and contributors

```
├── level1…level6_*.ipynb   ← generated: edit tools/build_notebooks.py instead
├── start_workshop.command  ← the one-click start (Mac/Linux)
├── solutions/              ← generated solved copies
├── tools/build_notebooks.py← single source of truth for all notebook content
├── workshop/               ← what `from workshop import *` gives the notebooks
│   ├── office.py           ← listens to CrewAI events, drives the pixel office, run_crew()
│   ├── pixel_office.js     ← the pixel-art office (anywidget, plain canvas)
│   ├── tools.py            ← web_search (DuckDuckGo, no API key)
│   ├── journal.py          ← the crew journal: remember_lesson tool + recall_lessons()
│   ├── ready_made.py       ← calculator, budget guardrail… so each level can start fresh
│   └── model.py            ← which Ollama model the agents use
├── assets/                 ← diagrams used in the notebooks and this README
├── docs/student_guide.md   ← printable guide for him
├── setup/                  ← setup scripts + check_setup.py (install check + real dry run)
└── tests/                  ← runs everything against a fake Ollama server (no downloads)
```

- **Change the content:** edit `tools/build_notebooks.py`, then run `python tools/build_notebooks.py`.
- **Test:** `pip install -r tests/requirements.txt && pytest -q`. A fake Ollama server stands in for the model and behaves like an obedient one (it calls each tool once, asks a coworker when delegation is on, and answers with a budget line). The tests run all twelve notebooks end to end, check that every ✅ passes in the solutions, that the student versions never crash on an unfilled blank, and that the office sees tool use, delegation and guardrail events from a real CrewAI run. CI runs them on Linux, Windows and macOS.
- **What the tests can't tell you:** how a real model behaves. That's what `setup/check_setup.py` is for, on the real laptop.
- **Design notes:**
  - `run_crew` starts the crew in a worker thread, because CrewAI refuses to start a crew from inside Jupyter's async event loop.
  - Memory is a visible JSON "crew journal" rather than CrewAI's `memory=True`. It's more reliable with small local models, and he can open the file and see what the crew learned.
  - CrewAI is pinned to `1.15.x` because its API moves fast.
