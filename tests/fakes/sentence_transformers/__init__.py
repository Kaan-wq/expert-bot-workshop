"""Test stand-in for sentence-transformers: hashed bag-of-words + tiny synonym map."""
import hashlib
import re
import numpy as np

__version__ = "fake-0.0"

SYN = {"starving": "food", "hungry": "food", "pizza": "food", "eat": "food", "canteen": "food",
       "vegetarian": "food", "meat": "food", "kids": "child", "children": "child", "sleeping": "sleep",
       "nap": "sleep", "match": "game", "game": "game", "seat": "ticket", "tickets": "ticket"}


class SentenceTransformer:
    def __init__(self, name, local_files_only=False):
        self.name = name

    def encode(self, text, normalize_embeddings=True):
        v = np.zeros(384)
        for w in re.findall(r"[a-z0-9]+", text.lower()):
            for tok in {w, SYN.get(w, w)}:
                h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
                v[h % 384] += 1.0
        v += 0.05
        return v / np.linalg.norm(v)
