from pathlib import Path
import loader, chunker, embedder, store, rag

STORE_PATH = Path(__file__).parent.parent / "store.json"

def build_knowledge_base():
    print("looking for store at:", STORE_PATH, "exists:", STORE_PATH.exists())
    if STORE_PATH.exists():
        return store.load(STORE_PATH)
    else:
        docs = loader.load_documents(loader.folder)
        chunks = chunker.chunk_documents(docs)
        embedded = embedder.embed_chunks(chunks)
        store.save(embedded, STORE_PATH)
        return embedded

if __name__ == "__main__":
    embedded = build_knowledge_base()
    while True:
        question = input("\nSoru: ")
        if question.lower() in ("exit", "quit", "çık"):
            break
        print(rag.answer(question, embedded))