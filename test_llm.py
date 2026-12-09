import json
from unittest.mock import MagicMock

import llm


def fake_reply(data):
    reply = MagicMock()
    reply.choices[0].message.content = json.dumps(data)
    return reply


def test_parse_command_returns_dict_and_sends_todays_date(monkeypatch):
    sent = {}

    def fake_create(**kwargs):
        sent.update(kwargs)
        return fake_reply({"description": "Dentist", "date": "2026-12-14", "time": "09:00",
                           "task_type": "appointment", "subtasks": []})

    monkeypatch.setattr(llm.client.chat.completions, "create", fake_create)
    result = llm.parse_command("Dentist Monday at 9am")

    assert result["task_type"] == "appointment"
    assert result["date"] == "2026-12-14"
    # the rules sent to the AI must include today's date
    assert "Today is" in sent["messages"][0]["content"]


def test_parse_med_log_returns_dict(monkeypatch):
    monkeypatch.setattr(
        llm.client.chat.completions, "create",
        lambda **kwargs: fake_reply({"medicine": "Tylenol", "amount": "5 ml", "given_at": "2026-12-09 13:00"}),
    )
    result = llm.parse_med_log("gave Tylenol 5 ml at 1pm")
    assert result["medicine"] == "Tylenol"