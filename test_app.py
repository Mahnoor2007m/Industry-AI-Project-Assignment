from types import SimpleNamespace as NS

from fastapi.testclient import TestClient

import app as server

client = TestClient(server.app)


def test_empty_message():
    assert client.post("/api/chat", json={"message": "  "}).status_code == 400


def test_missing_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    assert client.post("/api/chat", json={"message": "hi"}).status_code == 500


def test_memory_is_sent_to_model(monkeypatch):
    seen = {}

    def create(**kw):
        seen.update(kw)
        return NS(choices=[NS(message=NS(content="Your name is Ali."))])

    monkeypatch.setenv("GROQ_API_KEY", "fake")
    monkeypatch.setattr(server, "Groq", lambda **kw: NS(chat=NS(completions=NS(create=create))))
    history = [{"role": "user", "content": "I am Ali"}, {"role": "assistant", "content": "Hi Ali"}]
    r = client.post("/api/chat", json={"message": "My name?", "history": history})
    assert r.json() == {"reply": "Your name is Ali."}
    assert [m["role"] for m in seen["messages"]] == ["system", "user", "assistant", "user"]
