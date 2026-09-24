# query.py
import faiss, json, numpy as np
from sentence_transformers import SentenceTransformer

EMB = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
index = faiss.read_index("store.faiss")
db = json.load(open("metas.json", "r", encoding="utf-8"))
chunks, metas = db["chunks"], db["metas"]

def search(q, k=5):
    qv = EMB.encode([q], convert_to_numpy=True, normalize_embeddings=True)
    D, I = index.search(qv, k)
    hits = []
    for score, idx in zip(D[0], I[0]):
        hits.append({"score": float(score), "chunk": chunks[idx], "meta": metas[idx]})
    return hits

if __name__ == "__main__":
    import sys
    
    # Get query from command line arguments or prompt user for input
    if len(sys.argv) > 1:
        q = " ".join(sys.argv[1:])
    else:
        q = input("Enter your search query: ")
    
    for h in search(q, k=5):
        print("\n— score:", round(h["score"], 3), "|", h["meta"]["doc"])
        print(h["chunk"][:600], "…")
