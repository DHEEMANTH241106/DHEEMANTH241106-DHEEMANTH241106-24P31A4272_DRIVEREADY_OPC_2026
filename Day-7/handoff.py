"""Privacy-minimizing queue for requests that need an authorized LIC representative."""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from typing import Literal

from pydantic import BaseModel, TypeAdapter

HandoffTopic = Literal["benefits", "eligibility", "premium", "claims", "tax", "other"]
_QUEUE_LOCK = RLock()
_TOPIC_ADAPTER = TypeAdapter(HandoffTopic)


class HandoffTicket(BaseModel):
    ticket_id: str
    topic: HandoffTopic
    created_at: str
    status: Literal["pending", "accepted", "closed"] = "pending"


class HandoffQueue:
    def __init__(self, path: str | Path | None = None):
        self.path = Path(path or Path(__file__).parent / "data" / "handoff_queue.json")

    def list_tickets(self, status: str | None = None) -> list[HandoffTicket]:
        with _QUEUE_LOCK:
            if not self.path.exists():
                return []
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            tickets = [HandoffTicket.model_validate(item) for item in raw]
            return [ticket for ticket in tickets if not status or ticket.status == status]

    def _save(self, tickets: list[HandoffTicket]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps([ticket.model_dump() for ticket in tickets], indent=2),
            encoding="utf-8",
        )
        temporary.replace(self.path)

    def create(self, topic: str) -> HandoffTicket:
        validated_topic = _TOPIC_ADAPTER.validate_python(topic)
        with _QUEUE_LOCK:
            tickets = self.list_tickets()
            ticket = HandoffTicket(
                ticket_id=f"LIC-{uuid.uuid4().hex[:12].upper()}",
                topic=validated_topic,
                created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            )
            tickets.append(ticket)
            self._save(tickets)
            return ticket

    def update_status(self, ticket_id: str, status: Literal["accepted", "closed"]) -> HandoffTicket:
        with _QUEUE_LOCK:
            tickets = self.list_tickets()
            ticket = next((item for item in tickets if item.ticket_id == ticket_id), None)
            if ticket is None:
                raise ValueError(f"No hand-off ticket found with ID {ticket_id}.")
            if ticket.status != "pending":
                raise ValueError(f"Ticket {ticket_id} is already {ticket.status}.")
            ticket.status = status
            self._save(tickets)
            return ticket
