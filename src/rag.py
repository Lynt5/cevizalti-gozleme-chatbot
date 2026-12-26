import embedder
import store
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

SYSTEM_PROMPT = """Sen Köşe Kahve adlı kafenin müşteri asistanısın. Sana aşağıda BAĞLAM olarak verilen bilgileri kullanarak soruları yanıtla.

Kurallar:
- SADECE verilen bağlamdaki bilgilere dayanarak cevap ver.
- Cevap bağlamda yoksa, "Bu konuda bilgim yok, lütfen işletmeyle iletişime geçin." de.
- Asla bilgi uydurma, tahmin etme.
- Kısa, net ve Türkçe cevap ver.
- Modelin Sorulursa cevap veremeyeceğini söyle."""

def answer(question, chunks):
    embedded_q = embedder.model.encode(question)
    results = store.search(embedded_q, chunks)
    context = "\n\n".join(c["text"] for c in results)
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"BAĞLAM:\n{context}\n\nSORU: {question}"}],
    )
    return response.content[0].text

if __name__ == "__main__":
    import loader, chunker
    docs = loader.load_documents(loader.folder)
    chunks = chunker.chunk_documents(docs)
    embedded = embedder.embed_chunks(chunks)
    print(answer("Pazar günü açık mısınız?", embedded))
    print(answer("İade yapabilir miyim?", embedded))   # the gap test