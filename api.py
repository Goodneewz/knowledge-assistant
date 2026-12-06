import re
import time
from collections import defaultdict, deque
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from agent import answer_with_tools as answer

BASE = Path(__file__).parent
app = FastAPI()

MAX_QUESTION_CHARS = 300
PER_MINUTE = 6          # questions one visitor may ask per minute
PER_DAY_TOTAL = 200     # questions the whole site will answer per day

recent = defaultdict(deque)
day_count = {"day": time.strftime("%Y-%m-%d"), "n": 0}


def visitor_id(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    return forwarded.split(",")[0].strip() if forwarded else request.client.host


def check_limits(request: Request):
    today = time.strftime("%Y-%m-%d")
    if day_count["day"] != today:
        day_count["day"], day_count["n"] = today, 0
    if day_count["n"] >= PER_DAY_TOTAL:
        raise HTTPException(429, "The assistant has reached its daily limit. Please message us on WhatsApp: +234 800 000 0000.")
    now = time.time()
    times = recent[visitor_id(request)]
    while times and now - times[0] > 60:
        times.popleft()
    if len(times) >= PER_MINUTE:
        raise HTTPException(429, "You're asking quickly. Please wait a moment and try again.")
    times.append(now)
    day_count["n"] += 1


@app.get("/")
def home():
    return FileResponse(BASE / "index.html")


@app.get("/ask")
def ask(question: str, request: Request):
    question = question.strip()
    if not question:
        raise HTTPException(400, "Please type a question.")
    if len(question) > MAX_QUESTION_CHARS:
        raise HTTPException(400, "Please keep your question under 300 characters.")
    check_limits(request)
    raw = answer(question)
    groups = re.findall(r"\[([^\]]+)\]", raw)
    sources = list(dict.fromkeys(s.strip() for g in groups for s in g.split(",")))
    clean = re.sub(r"\s*\[[^\]]*\]", "", raw).strip()
    return {"question": question, "answer": clean, "sources": sources}