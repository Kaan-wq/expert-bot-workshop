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

## Setup (once, with internet: about 30 min and 5 to 7 GB)

Use a laptop with **16 GB of RAM if possible** (8 GB works with the smaller model, see below) and about 10 GB free.

**Everything goes inside the workshop folder**, on Mac and on Windows: Python (`.uv/`), the packages (`.venv/`), and Ollama with the AI model (`.ollama/`). Nothing needs to be installed first: if uv or Ollama aren't on the computer, the setup downloads portable copies into the folder (if they are, it uses them). Nothing starts at login, and cleaning up means deleting folders.

1. **Get the workshop:** on GitHub, **Code → Download ZIP**, then unzip it (or `git clone https://github.com/Kaan-wq/expert-bot-workshop.git`).
2. **Run the setup**, in a terminal opened in the workshop folder:
   - **Mac:** open Terminal, type `cd ` (with a space), drag the folder into the window, press Enter, then:
     ```bash
     bash setup/setup_mac_linux.sh
     ```
   - **Windows:** in the folder, Shift + right-click → **Open PowerShell window here** (or type `powershell` in the address bar), then:
     ```powershell
     powershell -ExecutionPolicy Bypass -File setup\setup_windows.ps1
     ```
   It downloads uv (15 MB), Python 3.12, the packages, Ollama (200 MB on Mac, 1.8 GB on Windows, mostly graphics-card support) and the model (4.7 GB). If the Ollama app is already running on that computer, the setup asks you to quit it first, so the model goes into the folder.
3. **Do the dry run** (a few minutes). It starts Ollama by itself and stops it at the end:
   - Mac: `.venv/bin/python setup/check_setup.py`
   - Windows: `.venv\Scripts\python.exe setup\check_setup.py`

   It checks the install, then runs real mini-crews to measure **how fast the model is**, whether it **actually uses tools**, and whether the **AI guardrail** works. It ends with a verdict and advice.
4. **Move `solutions/` off his laptop.** It holds the solved version of every notebook.
5. Print [`docs/student_guide.md`](docs/student_guide.md).

**On the day**, double-click the start button: **`start_workshop.command`** on a Mac, **`start_workshop.bat`** on Windows. It starts Ollama with the model from the folder, opens JupyterLab, and stops Ollama when you close its window. The first time on a Mac, macOS may refuse to open it: right-click → **Open** (or run `bash start_workshop.command` in Terminal). On Windows, SmartScreen may warn: **More info → Run anyway**.

### 🇫🇷 French mode

The whole workshop also exists in French, in the `fr/` folder (`niveau1_jeu_de_role.ipynb` … `niveau6_boss.ipynb`, solutions in `fr/solutions/`). To start in French, double-click **`demarrer_atelier.command`** (Mac) or **`demarrer_atelier.bat`** (Windows) instead of the English start button: it starts Ollama the same way and opens the French level 1. In French mode the office, the trip card, the certificate and the messages are in French, and the agents are asked to answer in French. Move `fr/solutions/` off his laptop too.

### Choosing the model

| Model | Download | Good for |
|---|---|---|
| `qwen2.5:7b` (default) | 4.7 GB | better tool use and delegation; needs ~16 GB RAM to be comfortable |
| `qwen2.5:3b` | 1.9 GB | older or 8 GB laptops; faster, but uses tools less reliably |

To switch: set `WORKSHOP_MODEL=qwen2.5:3b` and run the setup again, then set it again before starting (or edit the default in `workshop/model.py`, `start_workshop.command` and `setup/start_windows.ps1`).

## Cleaning up afterwards

From the workshop folder, after closing the start button's window:
- Mac: `bash setup/cleanup_mac_linux.sh`
- Windows: `powershell -ExecutionPolicy Bypass -File setup\cleanup_windows.ps1`

This removes everything the workshop created: `.venv`, `.uv` (Python), `.ollama` (Ollama and the model; add `--keep-model` / `-KeepModel` to keep them), CrewAI's files, the crew journal, and the small key file CrewAI keeps in the user profile. Then delete the folder. If uv or Ollama were already installed on the computer, the script reminds you they're there but leaves them alone.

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
- **Test:** `pip install -r tests/requirements.txt && pytest -q`. A fake Ollama server stands in for the model and behaves like an obedient one (it calls each tool once, asks a coworker when delegation is on, and answers with a budget line). The tests run all twelve notebooks end to end, check that every ✅ passes in the solutions, that the student versions never crash on an unfilled blank, and that the office sees tool use, delegation and guardrail events from a real CrewAI run. CI runs them on Linux, Windows and macOS. It also runs the **real setup** on fresh Windows and Mac machines (`tests/e2e_setup.ps1`, `tests/e2e_setup.sh`): portable uv and Ollama, a tiny model, the start button, the dry run, then the cleanup.
- **What the tests can't tell you:** how a real model behaves. That's what `setup/check_setup.py` is for, on the real laptop.
- **Design notes:**
  - `run_crew` starts the crew in a worker thread, because CrewAI refuses to start a crew from inside Jupyter's async event loop.
  - Memory is a visible JSON "crew journal" rather than CrewAI's `memory=True`. It's more reliable with small local models, and he can open the file and see what the crew learned.
  - CrewAI is pinned to `1.15.x` because its API moves fast.
