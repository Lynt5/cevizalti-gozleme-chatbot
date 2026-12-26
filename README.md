# Köşe Kahve chatbot

A little RAG chatbot that answers questions about a café using only the café's own info — its menu, hours, location, that kind of thing. The whole point is that it says "I don't know, call the café" instead of making something up when it doesn't have the answer.

I built it to actually understand how RAG works, so there's no LangChain or hosted vector database here — just Python, a sentence-transformer for embeddings, and the Claude API. Everything's wired by hand. The café it's built for is [Köşe Kahve](https://www.kosekahve.com/) in Alaçatı.

## The part I care about

Most chatbots will happily answer anything, even when they're wrong. For a real business that's a problem — you don't want a bot inventing a refund policy or telling customers you're open when you're closed.

So the thing I spent the most time getting right is making it refuse. If the answer isn't in the café's content, it doesn't guess:

```
You: İade yapabilir miyim?        (Can I get a refund?)
Bot: Bu konuda bilgim yok, lütfen işletmeyle iletişime geçin.
     (I don't have info on that, please contact the business.)
```

There's no refund policy anywhere in the data, so that's the correct answer. Getting it to do that reliably, instead of helpfully inventing something, was most of the work.

## How it works

Two stages.

First, offline, I take the café's content (a few `.txt` and `.md` files), split it into small overlapping chunks, turn each chunk into a vector, and save all of that to a JSON file. That only has to happen once.

Then, when someone asks a question, I embed the question the same way, find the few chunks closest to it by cosine similarity, and hand those chunks to Claude along with a strict instruction: answer only from this, and if it's not here, say you don't know. That instruction is the whole trick.

The files roughly map to those steps:

- `loader.py` — reads the content files
- `chunker.py` — splits them into overlapping chunks
- `embedder.py` — chunks → vectors
- `store.py` — saves the vectors and does the similarity search
- `rag.py` — retrieves the chunks and makes the grounded Claude call
- `api.py` — a small FastAPI server so a website can talk to it
- `main.py` — a terminal version if you just want to chat in the console
- `web/widget.html` — a chat bubble you can drop onto any page

One thing worth mentioning: I used a *multilingual* embedding model, not the usual English one everybody reaches for. The café and its customers are Turkish, and the English model retrieved badly on Turkish questions — "are you open Sunday?" wouldn't even find the hours. Switching models fixed it.

## Running it

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# put your key in a .env file:
# ANTHROPIC_API_KEY=sk-ant-...

cd src
uvicorn api:app --reload
```

Then hit `http://127.0.0.1:8000/docs` to poke the API, or just open `web/widget.html` to use the chat bubble. For the console version, `python src/main.py`.

## Stuff I learned the hard way

- The embeddings get cached in `store.json` so startup is fast. But if you change the café's content and forget to delete that file, nothing updates — it just loads the old vectors. Spent longer than I'd like to admit on that one.
- Bad input data breaks everything downstream. The hours file originally had the opening times mashed together with no spaces, and the bot kept giving vague answers until I cleaned it up. Garbage in, garbage out is very literal with RAG.
- You don't actually need a vector database for something this small. Plain NumPy and a JSON file are completely fine.

## Where it's going

v0 was the terminal pipeline. v1 is what's here — the API and the widget. Next I want to make it handle more than one business at a time, add a way for the owner to update their own content, and capture leads from the chat. Eventually it should be something I can sell to small businesses, not just the café.
