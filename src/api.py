from fastapi import FastAPI
from pydantic import BaseModel
import main, rag

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # dev only — lock this down before real deployment
    allow_methods=["*"],
    allow_headers=["*"],
)
embedded = main.build_knowledge_base()

class Question(BaseModel):
    question: str

@app.post("/ask")
def ask(q: Question):
    answer = rag.answer(q.question, embedded)
    return {"answer": answer}