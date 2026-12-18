# Build your own expert bot: your guide for today

## Your mission

By the end of the afternoon you'll have built your own AI bot that answers questions about a topic you love, using facts **you** wrote, and that has to **prove** every answer before anyone trusts it. No coding experience needed: you'll learn it on the way.

Everything runs on this laptop, offline. You can't break anything: if something goes wrong, just fix it and run it again.

## How the notebooks work

| You see | What it means |
|---|---|
| A grey box | A **code cell**. Click inside it and press **Shift + Enter** to run it. |
| `...` | A blank for you to fill in. Replace it, then run the cell again. |
| ✅ | Correct, move on. |
| ❌ and 💡 | Not yet. Read the hint and try again. |
| A red error message | Python didn't understand. Usually a missing quote `"` or bracket `)`. |
| 🚩 Checkpoint | Go and find the adult for 5 minutes. |

Open the levels in order from the file list on the left. Your fact cards live in **my_facts.txt**: save it with **Ctrl + S** (Mac: **Cmd + S**) after every change.

## The four levels

| Level | Time | What you'll do | 🚩 Checkpoint |
|---|---|---|---|
| 1. Words as arrows | 40 min | Write your first code, turn animals into arrows and measure how similar they are (**cosine similarity**). | Explain why a cat and a tiger score 0.998. |
| 2. The meaning machine | 40 min | Use a real AI model that turns any sentence into 384 numbers, then search by meaning. | Show your best "beat the machine" pair. |
| Break | 10 min | Stretch, snack, look out of a window. | |
| 3. Build your expert bot | 60 min | Write ~20 fact cards on your topic and give the AI a memory with **RAG**. | Demo your bot live with your secret questions. |
| 4. Make it prove it | 40 min | Write the code that checks the AI's quotes, and turn your bot into an **agent** that corrects itself. | Show your agent catching a bad answer. |

Finished early? Try the ⭐ bonus at the end of level 4.

## Mini glossary

| Word | In plain words |
|---|---|
| Variable | A name for a value, like a labelled box: `age = 17`. |
| Function | A recipe with a name: you give it something, it gives something back. |
| Vector | A list of numbers. With 2 numbers you can draw it as an arrow. |
| Cosine similarity | How much two arrows point the same way: 1 = same direction, 0 = nothing in common. |
| Embedding | The vector an AI makes from a sentence, so that similar meanings point the same way. |
| Prompt | The message you send to an AI model. |
| RAG | Retrieval-Augmented Generation: find the right notes first, then give them to the AI with the question. |
| Verifier | Plain code (not AI) that checks an AI's answer before anyone trusts it. |
| Agent | An AI that works in a loop: act, get checked, get feedback, try again. |

## If you're stuck

1. Read the 💡 hint and the error message. The last line usually says what's wrong.
2. Check your quotes and brackets: every `"` and `(` needs its partner.
3. Something weird? Menu **Kernel → Restart Kernel and Run All Cells**.
4. The AI isn't answering? The Ollama app (llama icon) must be running.
5. Still stuck after 5 minutes? Ask the adult. That's allowed.
