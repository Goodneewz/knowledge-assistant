import re
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from rag import answer

BASE = Path(__file__).parent
app = FastAPI()


@app.get("/")
def home():
    return FileResponse(BASE / "index.html")


@app.get("/ask")
def ask(question: str):
    raw = answer(question)
    groups = re.findall(r"\[([^\]]+)\]", raw)
    sources = list(dict.fromkeys(s.strip() for g in groups for s in g.split(",")))
    clean = re.sub(r"\s*\[[^\]]*\]", "", raw).strip()
    return {"question": question, "answer": clean, "sources": sources}