import logging
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from groq import APIConnectionError, APIError, AuthenticationError, Groq, RateLimitError
from pydantic import BaseModel, Field

load_dotenv()
STATIC = Path(__file__).parent / "static"
SYSTEM_PROMPT = (
    "You are an enterprise customer support assistant. Be polite, professional and concise. "
    "Ask a clarifying question when a request is unclear. You have no access to company records, "
    "orders or policies, so never invent them; suggest contacting a human agent for account issues. "
    "Never ask for passwords or card numbers. Reply in the customer's language, in plain text."
)
MAX_HISTORY = 12

app = FastAPI(title="Customer Support AI Assistant")
app.mount("/static", StaticFiles(directory=STATIC), name="static")


class Message(BaseModel):
    role: Literal["user", "assistant"]  # the client cannot inject a system message
    content: str = Field(max_length=8000)


class ChatRequest(BaseModel):
    message: str = Field(max_length=2000)
    history: list[Message] = Field(default_factory=list, max_length=200)


def error(status, text):
    return JSONResponse({"error": text}, status_code=status)


@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")


@app.post("/api/chat")
def chat(req: ChatRequest):
    text = req.message.strip()
    if not text:
        return error(400, "Please type a message.")
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return error(500, "The server has no API key. Add GROQ_API_KEY to the .env file.")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += [m.model_dump() for m in req.history[-MAX_HISTORY:]]
    messages.append({"role": "user", "content": text})
    try:
        result = Groq(api_key=key, timeout=30).chat.completions.create(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
            messages=messages, temperature=0.3, max_completion_tokens=1500)
        reply = (result.choices[0].message.content or "").strip()
    except AuthenticationError:
        return error(502, "The API key was rejected. Check GROQ_API_KEY.")
    except RateLimitError:
        return error(429, "We are receiving many requests. Please try again in a minute.")
    except APIConnectionError:
        return error(503, "Could not reach the AI service. Check the connection and retry.")
    except APIError:
        logging.exception("Groq API error")
        return error(502, "The AI service returned an error. Please try again.")
    if not reply:
        return error(502, "No reply was generated. Please try again.")
    return {"reply": reply}
