import loader
import chunker
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

def embed_chunks(chunks):
    texts = [chunk["text"] for chunk in chunks]
    vectors = model.encode(texts)
    embedded = []
    for chunk, vector in zip(chunks, vectors):
        embedded.append({
            "source": chunk["source"],
            "text": chunk["text"],
            "vector": vector.tolist(),
        })
    return embedded

if __name__ == "__main__":
    docs = loader.load_documents(loader.folder)
    chunks = chunker.chunk_documents(docs)
    embedded = embed_chunks(chunks)
    print(len(embedded))
    print(len(embedded[0]["vector"]))