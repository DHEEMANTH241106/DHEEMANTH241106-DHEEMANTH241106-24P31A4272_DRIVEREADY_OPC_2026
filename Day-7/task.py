"""Day 7: create and manage anonymous human-assistance tickets."""

from handoff import HandoffQueue, HandoffTopic

TOPICS: tuple[HandoffTopic, ...] = ("benefits", "eligibility", "premium", "claims", "tax", "other")


def main() -> None:
    queue = HandoffQueue()
    while True:
        print("\nDay 7 — LIC representative hand-off")
        print("1) Create anonymous ticket  2) List pending  3) Accept/close ticket  4) Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            print("Topics:", ", ".join(TOPICS))
            topic = input("Topic: ").strip().lower()
            if topic not in TOPICS:
                print("Choose one of the listed topics.")
                continue
            ticket = queue.create(topic)
            print(f"Ticket created: {ticket.ticket_id} ({ticket.topic}).")
            print("No customer name, message, contact, or policy details were stored.")
        elif choice == "2":
            tickets = queue.list_tickets("pending")
            if not tickets:
                print("No pending tickets.")
            for ticket in tickets:
                print(f"{ticket.ticket_id} | {ticket.topic} | {ticket.created_at}")
        elif choice == "3":
            ticket_id = input("Ticket ID: ").strip()
            status = input("Accept or close? [a/c]: ").strip().lower()
            if status not in {"a", "c"}:
                print("Choose 'a' or 'c'.")
                continue
            try:
                ticket = queue.update_status(
                    ticket_id,
                    status="accepted" if status == "a" else "closed",
                )
            except ValueError as error:
                print(error)
            else:
                print(f"{ticket.ticket_id}: {ticket.status}")
        elif choice == "4":
            break
        else:
            print("Choose a number from 1 to 4.")


if __name__ == "__main__":
    main()
