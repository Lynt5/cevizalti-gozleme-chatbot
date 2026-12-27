import embedder
import store
import anthropic
import config
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

SYSTEM_PROMPT = f"""Sen {config.BUSINESS_NAME} adlı işletmenin müşteri asistanısın. Sana aşağıda BAĞLAM olarak verilen bilgileri kullanarak soruları yanıtla.

Kurallar:
- SADECE verilen bağlamdaki bilgilere dayanarak cevap ver.
- Cevap bağlamda yoksa, "{config.UNKNOWN_REPLY}" de.
- Asla bilgi uydurma, tahmin etme.
- Kısa, net ve Türkçe cevap ver."""

_history = {}        # user_id -> list of {"role","content"}
MAX_MESSAGES = 6     # keep last 3 exchanges per user

def answer(question, chunks, user_id="default"):
    embedded_q = embedder.model.encode(question)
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