# AI customer assistant for small businesses

A grounded chatbot that answers a business's customers — on its website **and** in its Instagram DMs — using only that business's own content. The whole point is that it says "I don't know, contact us" instead of making something up.

I built the engine from scratch to actually understand how RAG works (no LangChain, no hosted vector database — just Python, a sentence-transformer for embeddings, and the Claude API), then made it **config-driven** so the same codebase can serve any café, bar, or restaurant by swapping a config file and a content folder. The first real build is for [Cevizaltı](https://www.instagram.com/cevizaltigozlemee/), a popular village café near Gebze that had no website at all.

## The part I care about

Most chatbots will confidently answer anything, even when they're wrong. For a real business that's a liability — you don't want a bot inventing opening hours or a refund policy. So the thing I spent the most time on is making it refuse when it doesn't know:

```
Customer: İade yapabilir miyim?        (Can I get a refund?)
Bot:      Bu konuda bilgim yok, lütfen işletmeyle iletişime geçin.
          (I don't have info on that, please contact the business.)
```

There's no refund policy in the data, so that's the correct answer. Getting it to do that reliably, instead of helpfully inventing something, was most of the work.

## How it works

Two stages, one engine, two front doors.

**Ingestion (offline, once per business):** the business's content (a few `.txt` / `.md` files — hours, menu, location) gets split into overlapping chunks, each chunk turned into a vector, and the whole thing is held in memory. 

**Query (live, per message):** the question is embedded the same way, the closest chunks are found by cosine similarity, and those chunks are handed to Claude with a strict instruction — answer only from this, and if it's not here, say you don't know. That instruction is the whole trick.

**Two front doors into the same engine:**
- a **website chat widget** (a single embeddable HTML file), and
- an **Instagram DM integration** — a FastAPI webhook receives a DM, runs it through the same `answer()`, and replies in the DM automatically.

It also keeps **short per-user conversation memory**, so follow-ups work ("Pazar açık mısınız?" → "ya kaça kadar?" understands you still mean Sunday).

## The files

- `loader.py` — reads the content files
- `chunker.py` — splits them into overlapping chunks
- `embedder.py` — chunks → vectors (multilingual model, because the content is Turkish)
- `store.py` — holds the vectors, does the similarity search
- `rag.py` — retrieves the chunks, keeps conversation memory, makes the grounded Claude call
- `api.py` — FastAPI server: the website endpoint **and** the Instagram webhook
- `config.py` / `config.json` — the per-business settings (name, Instagram id)
- `index.html` — the business's website, with the chat widget built in

One deliberate choice: I used a **multilingual** embedding model, not the usual English one. The café and its customers are Turkish, and an English model retrieved badly on Turkish questions — "are you open Sunday?" wouldn't even find the hours. Switching models fixed it.

## Running it locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# .env:
# ANTHROPIC_API_KEY=sk-ant-...
# VERIFY_TOKEN=any_string          (Instagram webhook)
# IG_ACCESS_TOKEN=...              (Instagram, optional for local use)

cd src
uvicorn api:app --reload
```

Open `http://127.0.0.1:8000` for the site + widget, or `http://127.0.0.1:8000/docs` to poke the API. For the Instagram side, the webhook runs at `/webhook`.

## Onboarding a new business (the reusable part)

Because it's config-driven, setting it up for a new café/bar/restaurant is content, not code:

1. **`config.json`** — change `business_name` and `instagram_id`.
2. **`data/`** — drop in the new business's content (hours, menu, location, FAQ).
3. **`index.html`** — swap in their website.
4. **`.env`** — add their Instagram access token.
5. Deploy and point their Meta app's webhook at it.

No code changes per client. That's the difference between "a bot I built once" and "a service I set up for any business."

## Case study: Cevizaltı

A popular Instagram-famous café (13k+ followers) with **no website** and reservations handled by hand in DMs. I built:
- a full website in their rustic/green brand (they had none),
- a grounded assistant that answers hours / menu / location,
- the same assistant wired into their Instagram DMs.

Before: a business that rented its entire presence from Instagram. After: a real website that gets them on Google, plus a 24/7 assistant that handles the repetitive DMs the owner was answering by hand.

## Where it's going

- **Reservation capture** — collect a customer's request and hand it to the owner to confirm (the owner keeps control; the bot never books a table itself).
- **Public Instagram** — currently runs in Meta development mode (answers tester accounts); going public needs Meta App Review + the business's verification.
- **Permanent hosting** — currently demoed via a tunnel off my laptop; a fixed host gives it a stable link.
