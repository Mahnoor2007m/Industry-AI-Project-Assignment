# Enterprise Customer Support AI Assistant

FastAPI + Groq + HTML/CSS/JavaScript.

## Features
- AI chat with a professional support persona
- Conversation memory (the last 12 messages are sent with each request; it clears on reload or New chat)
- Errors handled: empty message, missing or wrong key, rate limit, connection and API errors
- API key stays in .env, which .gitignore keeps out of GitHub

## Run
    python -m venv .venv
    .venv\Scripts\activate          (Mac/Linux: source .venv/bin/activate)
    pip install -r requirements.txt
    copy .env.example .env          (Mac/Linux: cp .env.example .env)
Put your key from console.groq.com/keys in .env, then:

    uvicorn app:app --reload
Open http://127.0.0.1:8000

## Tests
    pip install pytest httpx
    pytest

## Optional: deploy on Vercel
Push to GitHub, import the repo in Vercel, add GROQ_API_KEY under Environment Variables, then Deploy.
The public link uses your Groq quota, so share it carefully.
