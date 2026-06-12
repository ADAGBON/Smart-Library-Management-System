from abc import ABC, abstractmethod
from datetime import date


# ── Observer Pattern: Subscriber interface ───────────────────────────────────

class Observer(ABC):
    @abstractmethod
    def notify(self, message: str) -> None:
        pass


# ── User hierarchy ───────────────────────────────────────────────────────────

class User(Observer):
    def __init__(self, user_id: str, name: str, email: str):
        self.user_id = user_id
        self.name = name
        self.email = email
        self._borrowed_books: list["BorrowTransaction"] = []

    @property
    @abstractmethod
    def max_borrow_limit(self) -> int:
        pass

    @property
    @abstractmethod
    def role(self) -> str:
        pass

    def notify(self, message: str) -> None:
        print(f"[Notification >> {self.name}] {message}")

    def can_borrow(self) -> bool:
        active = [t for t in self._borrowed_books if not t.returned]
        return len(active) < self.max_borrow_limit

    def add_transaction(self, transaction: "BorrowTransaction") -> None:
        self._borrowed_books.append(transaction)

    def active_transactions(self) -> list["BorrowTransaction"]:
        return [t for t in self._borrowed_books if not t.returned]

    def __repr__(self) -> str:
        return f"{self.role}(id={self.user_id}, name={self.name!r})"


class Student(User):
    max_borrow_limit = 3
    role = "Student"


class Teacher(User):
    max_borrow_limit = 10
    role = "Teacher"


# ── Book ─────────────────────────────────────────────────────────────────────

class Book:
    def __init__(self, isbn: str, title: str, author: str, copies: int = 1):
        self.isbn = isbn
        self.title = title
        self.author = author
        self.total_copies = copies
        self.available_copies = copies

    @property
    def is_available(self) -> bool:
        return self.available_copies > 0

    def checkout(self) -> None:
        if not self.is_available:
            raise ValueError(f"No copies of '{self.title}' available.")
        self.available_copies -= 1

    def checkin(self) -> None:
        if self.available_copies >= self.total_copies:
            raise ValueError(f"All copies of '{self.title}' are already returned.")
        self.available_copies += 1

    def __repr__(self) -> str:
        return f"Book(isbn={self.isbn!r}, title={self.title!r}, available={self.available_copies}/{self.total_copies})"


# ── BorrowTransaction ─────────────────────────────────────────────────────────

class BorrowTransaction:
    def __init__(self, transaction_id: str, user: User, book: Book, due_date: date):
        self.transaction_id = transaction_id
        self.user = user
        self.book = book
        self.borrow_date: date = date.today()
        self.due_date: date = due_date
        self.return_date: date | None = None
        self.returned: bool = False

    @property
    def is_overdue(self) -> bool:
        if self.returned:
            return False
        return date.today() > self.due_date

    def mark_returned(self) -> None:
        self.returned = True
        self.return_date = date.today()

    def __repr__(self) -> str:
        status = "returned" if self.returned else ("OVERDUE" if self.is_overdue else "active")
        return (
            f"Transaction(id={self.transaction_id!r}, user={self.user.name!r}, "
            f"book={self.book.title!r}, due={self.due_date}, status={status})"
        )
