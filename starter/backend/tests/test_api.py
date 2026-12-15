from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_chat_streams_events_in_order_in_mock_mode():
    with client.stream("POST", "/api/chat", json={"message": "hello"}) as r:
        body = r.read().decode()
    kinds = [line.split(": ", 1)[1] for line in body.splitlines() if line.startswith("event: ")]
    assert kinds[0] == "thread" and kinds[-1] == "done" and "token" in kinds
    assert "hello" in body


def test_chat_rejects_empty_message():
    assert client.post("/api/chat", json={"message": ""}).status_code == 422
