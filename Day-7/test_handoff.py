import json

import pytest

from handoff import HandoffQueue


def test_handoff_ticket_persists_only_topic_and_status(tmp_path):
    path = tmp_path / "tickets.json"
    queue = HandoffQueue(path)

    ticket = queue.create("eligibility")
    saved = json.loads(path.read_text(encoding="utf-8"))

    assert ticket in queue.list_tickets("pending")
    assert set(saved[0]) == {"ticket_id", "topic", "created_at", "status"}
    assert "customer" not in str(saved).lower()


def test_handoff_ticket_status_can_only_change_once(tmp_path):
    queue = HandoffQueue(tmp_path / "tickets.json")
    ticket = queue.create("claims")

    updated = queue.update_status(ticket.ticket_id, "accepted")

    assert updated.status == "accepted"
    with pytest.raises(ValueError, match="already accepted"):
        queue.update_status(ticket.ticket_id, "closed")


def test_unknown_ticket_is_reported(tmp_path):
    queue = HandoffQueue(tmp_path / "tickets.json")

    with pytest.raises(ValueError, match="No hand-off ticket"):
        queue.update_status("LIC-UNKNOWN", "closed")


def test_invalid_topic_is_rejected(tmp_path):
    queue = HandoffQueue(tmp_path / "tickets.json")

    with pytest.raises(ValueError):
        queue.create("policy-sale")
