from models import Observer, BorrowTransaction


# ── Observer Pattern: NotificationService (publisher) ────────────────────────

class NotificationService:
    def __init__(self):
        self._subscribers: list[Observer] = []

    def subscribe(self, observer: Observer) -> None:
        if observer not in self._subscribers:
            self._subscribers.append(observer)

    def unsubscribe(self, observer: Observer) -> None:
        self._subscribers.remove(observer)

    def notify_all(self, message: str) -> None:
        for observer in self._subscribers:
            observer.notify(message)

    def check_overdue(self, transactions: list[BorrowTransaction]) -> None:
        for tx in transactions:
            if tx.is_overdue:
                msg = (
                    f"Overdue alert: '{tx.book.title}' was due on {tx.due_date}. "
                    f"Please return it as soon as possible."
                )
                tx.user.notify(msg)
