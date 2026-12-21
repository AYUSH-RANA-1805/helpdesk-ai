"""Predict ticket priority with reusable keyword rules."""


HIGH_PRIORITY_KEYWORDS = [
    "production",
    "server down",
    "data loss",
    "security breach",
    "hacked",
]

MEDIUM_PRIORITY_KEYWORDS = ["payment", "subscription"]


def predict_priority(ticket_text: str) -> str:
    """Return a priority label based on keywords in a ticket description."""
    normalized_text = ticket_text.lower()

    for keyword in HIGH_PRIORITY_KEYWORDS:
        if keyword in normalized_text:
            return "high"

    for keyword in MEDIUM_PRIORITY_KEYWORDS:
        if keyword in normalized_text:
            return "medium"

    return "low"


def main() -> None:
    """Ask for a ticket description and display its predicted priority."""
    print("HelpDesk AI - Rule-Based Priority Checker")
    ticket_text = input("Describe the customer's issue: ").strip()

    if not ticket_text:
        print("A ticket description is required.")
        return

    priority = predict_priority(ticket_text)
    print(f"Ticket: {ticket_text}")
    print(f"Predicted priority: {priority}")


if __name__ == "__main__":
    main()
