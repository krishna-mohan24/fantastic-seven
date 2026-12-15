import os

import pytest

from agents.graph import make_model, run


def test_request_follows_opus_5_5_rules():
    payload = make_model()._get_request_payload([("human", "hi")])
    assert payload["model"] == "claude-opus-5-5"
    assert payload["thinking"] == {"type": "adaptive"}
    assert "temperature" not in payload


@pytest.mark.skipif(not os.getenv("ANTHROPIC_API_KEY"), reason="needs ANTHROPIC_API_KEY")
async def test_streams_a_real_reply():
    events = [e async for e in run("t1", {"message": "Reply with the word ok."})]
    assert events[-1] == {"type": "done"}
    assert any(e["type"] == "token" for e in events)
