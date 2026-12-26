import json
import numpy as np

def save(embedded, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(embedded, f, ensure_ascii=False)

def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def cosine(a, b):
    a = np.array(a)
    b = np.array(b)
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def search(query_vector, chunks, k=3):
    scored = []
    for chunk in chunks:
        score = cosine(query_vector, chunk["vector"])
        scored.append((score, chunk))
    scored.sort(reverse=True)
    return [chunk for score, chunk in scored[:k]]

if __name__ == "__main__":
    import loader, chunker, embedder
    docs = loader.load_documents(loader.folder)
    chunks = chunker.chunk_documents(docs)
    embedded = embedder.embed_chunks(chunks)
    q = embedder.model.encode("Pazar günü açık mısınız?")
    results = search(q, embedded)
    for r in results:
        print(r["source"], "|", r["text"][:80])