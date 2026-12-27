import embedder
import store
import anthropic
import config
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

SYSTEM_PROMPT = f"""You are the customer assistant for a business called {config.BUSINESS_NAME}. Answer questions using only the information given to you as CONTEXT below.

Rules:
- Answer ONLY based on the information in the context.
- If the answer is not in the context, say you don't have that information and the customer should contact the business directly. Never guess or make things up.
- Reply in the SAME language the customer used — a Turkish question gets a Turkish answer, an English question gets an English answer.
- Keep answers short and clear."""

_history = {}        # user_id -> list of {"role","content"}
MAX_MESSAGES = 6     # keep last 3 exchanges per user

def answer(question, chunks, user_id="default"):
    embedded_q = embedder.embed_query(question)
    results = store.search(embedded_q, chunks, k=6)
    context = "\n\n".join(c["text"] for c in results)

    past = _history.get(user_id, [])
    messages = past + [
        {"role": "user", "content": f"BAĞLAM:\n{context}\n\nSORU: {question}"}
    ]

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=messages,
    )
    reply = response.content[0].text

    updated = past + [
        {"role": "user", "content": question},
        {"role": "assistant", "content": reply},
    ]
    _history[user_id] = updated[-MAX_MESSAGES:]

    return reply

if __name__ == "__main__":
    import loader, chunker
    docs = loader.load_documents(loader.folder)
    chunks = chunker.chunk_documents(docs)
    embedded = embedder.embed_chunks(chunks)
    print(answer("mekanın ismi ne?", embedded, "test"))
    print(answer("Peki saat kaça kadar?", embedded, "test"))   # follow-up, same user