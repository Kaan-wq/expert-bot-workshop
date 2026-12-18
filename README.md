# Build your own expert bot 🤖

A self-guided, ~3-hour workshop that takes a complete beginner (built for a 16–17-year-old who has never written code) from **"what's a variable?"** to a **self-checking AI agent** built on his own facts.

![The four levels](assets/journey.svg)

Everything runs **offline on one laptop**: no accounts, no API keys, nothing sent anywhere.

| Level | Notebook | He learns | He builds |
|---|---|---|---|
| 1 | `level1_words_as_arrows.ipynb` | variables, vectors, dot product, **cosine similarity** | animals as arrows, a slider playground |
| 2 | `level2_meaning_machine.ipynb` | **embeddings**: sentences as 384 numbers | search by meaning, odd-one-out, a similarity map |
| 3 | `level3_build_your_expert_bot.ipynb` | **RAG**: retrieve, augment, generate | a bot that answers from his own fact cards |
| 4 | `level4_make_it_prove_it.ipynb` | **verifiers and agents** | code that checks the AI's quotes, and a retry loop |

Every exercise is fill-in-the-blank (`...`) with an instant ✅ / ❌ check and a 💡 hint. A 🚩 checkpoint ends each level: a 5-minute chat with you.

---

## Setup (once, at home, with internet: about 30–45 min, about 2.5 GB)

Use a **personal laptop** (not a work machine), with 8 GB RAM and 5 GB free.

1. Install **Python 3.10+** ([python.org](https://www.python.org/downloads/)). On Windows, tick *"Add python.exe to PATH"*.
2. Install **Ollama** ([ollama.com/download](https://ollama.com/download)) and open it once.
3. Clone this repo, then from its folder run:
   - macOS / Linux: `bash setup/setup_mac_linux.sh`
   - Windows: `powershell -ExecutionPolicy Bypass -File setup\setup_windows.ps1`
4. **Switch the Wi-Fi off** and check that everything works offline:
   - macOS / Linux: `source .venv/bin/activate && python setup/check_setup.py`
   - Windows: `.venv\Scripts\python.exe setup\check_setup.py`

   You want five ✅ lines.
5. **Move `solutions/` off his laptop.** It holds the solved version of every notebook.
6. Print [`docs/student_guide.md`](docs/student_guide.md).

**On the day:** make sure the Ollama app is running, then double-click `start_workshop.command` (Mac) or `start_workshop.bat` (Windows). JupyterLab opens at level 1.

## Running the day

| Time | Level | Checkpoint question for you to ask |
|---|---|---|
| 0:00 | 1. Words as arrows | "Why are a cat and a tiger 0.998 similar when the tiger is much bigger?" |
| 0:40 | 2. The meaning machine | "How would this help find the right page among 10,000 documents?" |
| 1:20 | Break | |
| 1:30 | 3. Build your expert bot | "Why does the AI invent answers without the cards, and not with them?" |
| 2:30 | 4. Make it prove it | "Why is the checker plain code rather than another AI?" |

Running late? Levels 1–3 already tell a complete story. Running early? There's the ⭐ bonus at the end of level 4.

| If… | Then… |
|---|---|
| "The AI model isn't answering" | Open the Ollama app and rerun the cell. |
| AI answers take over 30 s | `ollama pull qwen2.5:1.5b`, then set `LLM_MODEL = "qwen2.5:1.5b"` in `workshop_helpers.py`. |
| A notebook seems stuck | **Kernel → Restart Kernel and Run All Cells**. |
| Edits to `my_facts.txt` aren't picked up | Save the file (Ctrl/Cmd + S), then rerun the `load_cards` cell. |

---

## For reviewers and contributors

```
├── level1…level4_*.ipynb   ← generated: edit tools/build_notebooks.py instead
├── solutions/              ← generated solved copies
├── tools/build_notebooks.py← single source of truth for all notebook content
├── workshop_helpers.py     ← everything the notebooks call (plain, commented Python)
├── my_facts.txt            ← example fact cards (he replaces them in level 3)
├── assets/                 ← diagrams used in the notebooks and this README
├── docs/student_guide.md   ← printable guide for him
├── setup/                  ← setup scripts + offline check
└── tests/                  ← runs every notebook with stand-in models (no downloads)
```

- **Change the content:** edit `tools/build_notebooks.py`, then run `python tools/build_notebooks.py`.
- **Test:** `pip install -r tests/requirements.txt && pytest -q`. The tests swap in a tiny fake embedding model and a fake Ollama server. They check that the solutions run clean, that the student versions never crash on an unfilled blank, and that the helpers behave. CI runs the same tests on every push.
- **Models:** `all-MiniLM-L6-v2` for embeddings (384 dimensions, about 90 MB) and `llama3.2:3b` through Ollama (about 2 GB). Both can be changed at the top of `workshop_helpers.py` or through `WORKSHOP_EMBED_MODEL` / `WORKSHOP_LLM_MODEL`.
