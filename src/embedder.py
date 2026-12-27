import voyageai
from dotenv import load_dotenv
load_dotenv()

client = voyageai.Client()  # reads VOYAGE_API_KEY from .env
MODEL = "voyage-4"

def embed_texts(texts, input_type="document"):
    result = client.embed(texts, model=MODEL, input_type=input_type)
    return result.embeddings

def embed_chunks(chunks):
    vectors = embed_texts([c["text"] for c in chunks], input_type="document")
    return [{"source": c["source"], "text": c["text"], "vector": v}
            for c, v in zip(chunks, vectors)]

def embed_query(question):
    return embed_texts([question], input_type="query")[0]