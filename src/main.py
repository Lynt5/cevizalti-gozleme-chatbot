from pathlib import Path
import loader, chunker, embedder, store, rag

STORE_PATH = Path(__file__).parent.parent / "store.json"

def build_knowledge_base():
    docs = loader.load_documents(loader.folder)
    chunks = chunker.chunk_documents(docs)
    embedded = embedder.embed_chunks(chunks)
    print("SOURCES:", sorted(set(c["source"] for c in embedded)))
    return embedded

if __name__ == "__main__":
    embedded = build_knowledge_base()
    while True:
        question = input("\nSoru: ")
        if question.lower() in ("exit", "quit", "çık"):
            break
        print(rag.answer(question, embedded))