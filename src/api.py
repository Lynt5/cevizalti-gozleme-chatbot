from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from pydantic import BaseModel
from pathlib import Path
from dotenv import load_dotenv
import os, httpx
import main, rag, config

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

embedded = main.build_knowledge_base()

VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "changeme")
IG_ID = config.INSTAGRAM_ID

class Question(BaseModel):
    question: str
    session_id: str = "web"

@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "index.html")

@app.post("/ask")
def ask(q: Question):
    reply = rag.answer(q.question, embedded, q.session_id)
    return {"answer": reply}

@app.get("/webhook")
def verify(request: Request):
    p = request.query_params
    if p.get("hub.mode") == "subscribe" and p.get("hub.verify_token") == VERIFY_TOKEN:
        return PlainTextResponse(p.get("hub.challenge"))
    return PlainTextResponse("Forbidden", status_code=403)

@app.post("/webhook")
async def receive(request: Request):
    data = await request.json()
    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):
            msg = event.get("message", {})
            if msg.get("is_echo"):
                continue
            text = msg.get("text")
            sender = event.get("sender", {}).get("id")
            if text and sender:
                try:
                    reply = rag.answer(text, embedded, sender)
                    send_message(sender, reply)
                except Exception as e:
                    print("webhook error:", e)
    return {"status": "ok"}

def send_message(recipient_id, text):
    r = httpx.post(
        f"https://graph.facebook.com/v21.0/{IG_ID}/messages",
        params={"access_token": os.environ.get("IG_ACCESS_TOKEN", "")},
        json={"recipient": {"id": recipient_id}, "message": {"text": text}},
    )
    print("SEND:", r.status_code, r.text)