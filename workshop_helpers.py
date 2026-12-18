"""
workshop_helpers.py
===================
The "engine room" of the workshop. You don't need to read this file to do the
levels — the notebooks tell you everything. But if you're curious how
something works, it's all here, in plain Python.

Everything runs on THIS laptop. Nothing is sent to the internet.
"""

import json
import math
import os
import urllib.error
import urllib.request

import numpy as np
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# Settings (the adult can change these if they installed other models)
# ---------------------------------------------------------------------------
EMBED_MODEL = os.environ.get("WORKSHOP_EMBED_MODEL", "all-MiniLM-L6-v2")
LLM_MODEL = os.environ.get("WORKSHOP_LLM_MODEL", "llama3.2:3b")
OLLAMA_URL = os.environ.get("WORKSHOP_OLLAMA_URL", "http://localhost:11434")

plt.rcParams["figure.figsize"] = (7, 7)
plt.rcParams["font.size"] = 12


# ---------------------------------------------------------------------------
# Little checker used in every level
# ---------------------------------------------------------------------------
def check(your_answer, expected, tolerance=0.01, hint=""):
    """Compare your answer with the expected one and print a friendly verdict."""
    if your_answer is Ellipsis or your_answer is None:
        print("✋ You haven't filled in the blank yet (replace the ... with your answer).")
        return False
    try:
        ok = abs(float(your_answer) - float(expected)) <= tolerance
    except (TypeError, ValueError):
        ok = your_answer == expected
    if ok:
        print(f"✅ Correct! ({your_answer})")
    else:
        print(f"❌ Not quite: you got {your_answer}. Try again!")
        if hint:
            print(f"   💡 Hint: {hint}")
    return ok


# ---------------------------------------------------------------------------
# LEVEL 1 — words as arrows (2D, by hand)
# ---------------------------------------------------------------------------
def plot_words(words, title="My words as arrows", xlabel="x", ylabel="y"):
    """Draw each word as an arrow from (0, 0) to its (x, y) position."""
    fig, ax = plt.subplots()
    colors = plt.cm.tab10.colors
    max_val = 1
    for i, (name, (x, y)) in enumerate(words.items()):
        c = colors[i % len(colors)]
        ax.annotate("", xy=(x, y), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="->", color=c, lw=2))
        ax.text(x, y, f" {name}", color=c, fontsize=13, fontweight="bold", va="center", zorder=5,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
        max_val = max(max_val, abs(x), abs(y))
    lim = max_val * 1.25
    ax.set_xlim(-lim * 0.1 if all(v[0] >= 0 for v in words.values()) else -lim, lim)
    ax.set_ylim(-lim * 0.1 if all(v[1] >= 0 for v in words.values()) else -lim, lim)
    ax.axhline(0, color="#999", lw=0.8)
    ax.axvline(0, color="#999", lw=0.8)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(alpha=0.3)
    plt.show()


def _draw_two_arrows(angle_degrees, length, ax=None):
    rad = math.radians(angle_degrees)
    a = (1.0, 0.0)
    b = (length * math.cos(rad), length * math.sin(rad))
    own = ax is None
    if own:
        fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.annotate("", xy=a, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="#E9A23B", lw=4))
    ax.annotate("", xy=b, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="#2A6F97", lw=4))
    lim = max(1.2, length * 1.15)
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-0.25 * lim, lim)
    ax.set_aspect("equal")
    ax.axhline(0, color="#ccc", lw=0.8)
    ax.axvline(0, color="#ccc", lw=0.8)
    c = cosine(a, b)
    ax.set_title(f"angle {angle_degrees}°  →  cosine = {c:+.2f}", fontsize=14, fontweight="bold")
    ax.set_xticks([])
    ax.set_yticks([])
    if own:
        plt.show()


def arrow_playground():
    """Two arrows you can rotate and stretch. Watch what changes the cosine (and what doesn't!)."""
    try:
        import ipywidgets as w
    except ImportError:
        print("(Sliders not available here, so here are a few fixed angles instead.)")
        fig, axes = plt.subplots(1, 4, figsize=(16, 4.5))
        for ax, ang in zip(axes, (0, 45, 90, 180)):
            _draw_two_arrows(ang, 1.0, ax=ax)
        plt.tight_layout()
        plt.show()
        return
    def draw(angle_degrees, length):
        _draw_two_arrows(angle_degrees, length)

    w.interact(
        draw,
        angle_degrees=w.IntSlider(value=45, min=0, max=180, step=5, description="angle"),
        length=w.FloatSlider(value=1.0, min=0.3, max=3.0, step=0.1, description="blue length"),
    )


def angle_between(a, b):
    """Angle in degrees between two arrows."""
    cos = cosine(a, b)
    return math.degrees(math.acos(max(-1.0, min(1.0, cos))))


def cosine(a, b):
    """Cosine similarity between two vectors (lists or arrays of numbers)."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


# ---------------------------------------------------------------------------
# LEVEL 2 — the meaning machine (real embeddings)
# ---------------------------------------------------------------------------
_model = None
_cache = {}


def _get_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            raise RuntimeError(
                "The 'sentence-transformers' package isn't installed. "
                "Ask the adult to run the setup script again."
            )
        print("⏳ Waking up the meaning machine (only slow the first time)...")
        try:
            _model = SentenceTransformer(EMBED_MODEL, local_files_only=True)
        except Exception:
            _model = SentenceTransformer(EMBED_MODEL)
        print("✅ Ready!")
    return _model


def embed(text):
    """Turn a sentence into a vector (a list of 384 numbers)."""
    if text not in _cache:
        vec = _get_model().encode(text, normalize_embeddings=True)
        _cache[text] = np.asarray(vec, dtype=float)
    return _cache[text]


def show_vector(text, how_many=10):
    """Print the first numbers of a sentence's vector."""
    v = embed(text)
    first = ", ".join(f"{x:+.3f}" for x in v[:how_many])
    print(f'"{text}"')
    print(f"  → {len(v)} numbers. The first {how_many}: [{first}, ...]")


def similarity(text_a, text_b):
    """How close in MEANING two sentences are: 1 = same, 0 = unrelated."""
    return cosine(embed(text_a), embed(text_b))


def _bar(score, width=30):
    n = max(0, int(round(score * width)))
    return "█" * n + "·" * (width - n)


def compare(text_a, text_b):
    """Print the similarity of two sentences with a little bar."""
    s = similarity(text_a, text_b)
    print(f'{_bar(s)} {s:.2f}   "{text_a}"  vs  "{text_b}"')
    return s


def most_similar(query, candidates, top=None):
    """Rank candidate sentences by how close they are to the query."""
    scored = sorted(((similarity(query, c), c) for c in candidates), reverse=True)
    if top:
        scored = scored[:top]
    print(f'Closest to: "{query}"\n')
    for s, c in scored:
        print(f"  {_bar(s)} {s:.2f}  {c}")
    return scored


def odd_one_out(items):
    """Find the item that is least similar to all the others."""
    totals = []
    for i, a in enumerate(items):
        total = sum(similarity(a, b) for j, b in enumerate(items) if j != i)
        totals.append((total / (len(items) - 1), a))
    totals.sort()
    for s, a in totals:
        flag = "  ← odd one out!" if a == totals[0][1] else ""
        print(f"  {_bar(s)} {s:.2f}  {a}{flag}")
    return totals[0][1]


def similarity_map(items):
    """Colour grid: how similar every item is to every other item."""
    n = len(items)
    m = np.array([[similarity(a, b) for b in items] for a in items])
    fig, ax = plt.subplots(figsize=(1.1 * n + 3, 1.1 * n + 2))
    im = ax.imshow(m, cmap="YlOrRd", vmin=0, vmax=1)
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    short = [t if len(t) <= 32 else t[:30] + "…" for t in items]
    ax.set_xticklabels(short, rotation=45, ha="right")
    ax.set_yticklabels(short)
    for i in range(n):
        for j in range(n):
            ax.text(j, i, f"{m[i, j]:.2f}", ha="center", va="center", fontsize=10,
                    color="white" if m[i, j] > 0.6 else "#14181F")
    fig.colorbar(im, ax=ax, shrink=0.8, label="similarity")
    ax.set_title("Similarity map")
    plt.tight_layout()
    plt.show()


def meaning_map(items, title="Map of meaning"):
    """Squash 384 numbers down to 2 so we can SEE which sentences are neighbours."""
    vecs = np.array([embed(t) for t in items])
    centred = vecs - vecs.mean(axis=0)
    _, _, vt = np.linalg.svd(centred, full_matrices=False)
    xy = centred @ vt[:2].T
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.scatter(xy[:, 0], xy[:, 1], s=60, color="#2a6f97", zorder=3)
    # keep labels from sitting on top of each other
    xr = (xy[:, 0].max() - xy[:, 0].min()) or 1.0
    yr = (xy[:, 1].max() - xy[:, 1].min()) or 1.0
    step = 0.06 * yr
    label_y = {}
    # One pass, top to bottom: each label only ever moves DOWN below labels already
    # placed near it, so this always finishes.
    for i in sorted(range(len(items)), key=lambda k: -xy[k, 1]):
        ly = xy[i, 1]
        for j, oy in sorted(label_y.items(), key=lambda kv: -kv[1]):
            if abs(xy[i, 0] - xy[j, 0]) < 0.45 * xr and ly > oy - step:
                ly = oy - step
        label_y[i] = ly
    for i, t in enumerate(items):
        x, y = xy[i]
        ly = label_y[i]
        if abs(ly - y) > 1e-9:
            ax.plot([x, x + 0.02 * xr], [y, ly], color="#999", lw=0.8)
        ax.text(x + 0.02 * xr, ly, " " + t, fontsize=11, va="center")
    ax.set_ylim(min(min(label_y.values()), xy[:, 1].min()) - step, xy[:, 1].max() + step)
    ax.set_title(title)
    ax.set_xticks([])
    ax.set_yticks([])
    pad_x = (xy[:, 0].max() - xy[:, 0].min()) * 0.35 + 0.05
    ax.set_xlim(xy[:, 0].min() - 0.05, xy[:, 0].max() + pad_x)
    plt.tight_layout()
    plt.show()


# ---------------------------------------------------------------------------
# LEVEL 3 — your expert bot (RAG)
# ---------------------------------------------------------------------------
def load_cards(path="my_facts.txt"):
    """Read your fact cards. Cards are separated by an empty line. Lines starting with # are ignored."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    cards = []
    for block in text.split("\n\n"):
        lines = [l for l in block.strip().splitlines() if not l.strip().startswith("#")]
        card = " ".join(l.strip() for l in lines).strip()
        if card:
            cards.append(card)
    print(f"📇 Loaded {len(cards)} fact cards from {path}")
    return cards


def search(question, cards, top=3, show=True):
    """Find the cards whose MEANING is closest to the question."""
    scored = sorted(((similarity(question, c), c) for c in cards), reverse=True)[:top]
    if show:
        print(f'🔎 Best cards for: "{question}"\n')
        for rank, (s, c) in enumerate(scored, 1):
            print(f"  #{rank}  {_bar(s, 20)} {s:.2f}  {c}")
    return [c for _, c in scored]


def search_chart(question, cards, top=3):
    """Bar chart: how close EVERY card is to the question. The top ones are what the AI will read."""
    scored = sorted(((similarity(question, c), c) for c in cards), reverse=True)
    scores = [s for s, _ in scored][::-1]
    labels = [(c if len(c) <= 60 else c[:57] + "…") for _, c in scored][::-1]
    colors = ["#E9A23B" if i >= len(scored) - top else "#C9C3B6" for i in range(len(scored))]
    fig, ax = plt.subplots(figsize=(11, 0.42 * len(scored) + 1.4))
    ax.barh(range(len(scored)), scores, color=colors)
    ax.set_yticks(range(len(scored)))
    ax.set_yticklabels(labels, fontsize=10)
    ax.set_xlim(0, 1)
    ax.set_xlabel("similarity to the question")
    ax.set_title(f'"{question}"\nOrange = the {top} cards the AI will read', fontsize=12)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    plt.tight_layout()
    plt.show()
    return [c for _, c in scored[:top]]


def ask_ai(prompt, as_json=False, temperature=0.2):
    """Send a prompt to the AI model running on this laptop and return its answer."""
    body = {
        "model": LLM_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperature},
    }
    if as_json:
        body["format"] = "json"
    req = urllib.request.Request(
        OLLAMA_URL + "/api/generate",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            answer = json.loads(resp.read().decode("utf-8"))["response"]
    except urllib.error.URLError:
        raise RuntimeError(
            "🤖 The AI model isn't answering. Is the Ollama app running? "
            "(Ask the adult — it should show a little llama icon.)"
        )
    if as_json:
        try:
            return json.loads(answer)
        except json.JSONDecodeError:
            return {"answer": answer, "quote": "", "card": None}
    return answer.strip()


def numbered(cards):
    """Turn a list of cards into numbered text for a prompt."""
    return "\n".join(f"[{i}] {c}" for i, c in enumerate(cards, 1))


# ---------------------------------------------------------------------------
# LEVEL 4 — make it prove it (a mini agent with a verifier)
# ---------------------------------------------------------------------------
def run_agent(question, cards, verifier, max_tries=3, top=3):
    """
    A tiny agent loop, the same idea as the big systems at work:
      1. search the cards
      2. ask the AI for an answer AND the exact quote it relies on
      3. run YOUR verifier on it
      4. if the verifier says no, send the feedback back and try again
    """
    found = search(question, cards, top=top, show=False)
    feedback = ""
    print(f"❓ {question}\n")
    for attempt in range(1, max_tries + 1):
        prompt = (
            "You answer questions using ONLY the numbered fact cards below.\n"
            "Reply in JSON with three keys:\n"
            '  "answer": a short answer,\n'
            '  "card": the number of the card you used,\n'
            '  "quote": the exact words from that card that prove your answer, copied word for word.\n'
            'If the cards do not contain the answer, reply {"answer": "I don\'t know", "card": null, "quote": ""}.\n\n'
            f"CARDS:\n{numbered(found)}\n\n"
            f"QUESTION: {question}\n"
        )
        if feedback:
            prompt += f"\nYOUR PREVIOUS ANSWER WAS REJECTED: {feedback}\nFix it.\n"
        reply = ask_ai(prompt, as_json=True)
        print(f"🤖 Try {attempt}: {reply.get('answer')!r}")
        print(f"   card: {reply.get('card')}   quote: {reply.get('quote')!r}")
        ok, feedback = verifier(reply, found)
        if ok:
            print(f"   ✅ Verifier: OK — answer accepted.\n")
            return reply
        print(f"   ❌ Verifier: {feedback}\n")
    print("🙋 Not proven after all tries → flagged for a human to check. Never hidden!")
    return None
