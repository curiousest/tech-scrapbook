# ingest.py
import os, glob, json
from uuid import uuid4
from typing import List, Dict
import faiss
import numpy as np

# Embeddings: choose one
# Option A (local, free): sentence-transformers all-MiniLM-L6-v2 via sentence_transformers
from sentence_transformers import SentenceTransformer
EMB = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
DIM = EMB.get_sentence_embedding_dimension()

CHUNK_SIZE = 700      # experiment with: 400, 700, 1200
CHUNK_OVERLAP = 120   # experiment with: 60, 120, 200

def read_docs(path="data/*.md") -> List[Dict]:
    docs = []
    for p in sorted(glob.glob(path)):
        with open(p, "r", encoding="utf-8") as f:
            docs.append({"id": str(uuid4()), "path": p, "text": f.read()})
    return docs

def chunk(text: str, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    tokens = text.split()
    i = 0
    while i < len(tokens):
        j = min(i + size, len(tokens))
        yield " ".join(tokens[i:j])
        i = j - overlap if j - overlap > i else j

docs = read_docs()
chunks, metas = [], []
for d in docs:
    for c in chunk(d["text"]):
        chunks.append(c)
        metas.append({"doc": d["path"]})

embs = EMB.encode(chunks, convert_to_numpy=True, normalize_embeddings=True)
index = faiss.IndexFlatIP(DIM)
index.add(embs)

faiss.write_index(index, "store.faiss")
with open("metas.json", "w", encoding="utf-8") as f:
    json.dump({"metas": metas, "chunks": chunks}, f)
print(f"Indexed {len(chunks)} chunks from {len(docs)} files.")
