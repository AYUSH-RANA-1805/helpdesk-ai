"""Store and process multiple support tickets."""


tickets = [
    {
        "ticket_id": 101,
        "text": "Cannot log in to my account",
        "category": "technical",
        "priority": "high",
        "is_resolved": False,
    },
    {
        "ticket_id": 102,
        "text": "How can I change my plan?",
        "category": "billing",
        "priority": "low",
        "is_resolved": True,
    },
    {
        "ticket_id": 103,
        "text": "Payment failed during checkout",
        "category": "billing",
        "priority": "high",
        "is_resolved": False,
    },
]

print("HelpDesk AI - Ticket Collection")
print(f"Total tickets: {len(tickets)}")

high_priority_count = 0
open_ticket_count = 0

for ticket in tickets:
    if ticket["is_resolved"]:
        status = "resolved"
    else:
        status = "open"

    if not ticket["is_resolved"]:
        open_ticket_count = open_ticket_count + 1

    print(
        f"#{ticket['ticket_id']} | "
        f"{ticket['category']} | "
        f"{ticket['priority']} | "
        f"{status}"
    )
    print(f"  {ticket['text']}")

    if ticket["priority"] == "high":
        high_priority_count = high_priority_count + 1

print(f"High-priority tickets: {high_priority_count}")
print(f"Open tickets: {open_ticket_count}")
