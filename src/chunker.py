import loader
import os
import math
def chunk_documents(documents, size = 500, overlap = 50):
    chunk = []
    for doc in documents:
        text = doc["text"]
        i = 0
        while i < len(text):
            piece = text[i:i+ size]
            chunk.append({"source": doc["source"], "text": piece})
            i += size - overlap
    return chunk
if __name__ == "__main__":
    docs = loader.load_documents(loader.folder)
    chunks = chunk_documents(docs)
    print(len(chunks))
    print(chunks[0])
    print(chunks[1])


