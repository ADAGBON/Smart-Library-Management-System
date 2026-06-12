from datetime import date, timedelta
from models import User, Book, BorrowTransaction
from notification import NotificationService


# ── Singleton Pattern: LibrarySystem ─────────────────────────────────────────

class LibrarySystem:
    _instance: "LibrarySystem | None" = None

    def __new__(cls) -> "LibrarySystem":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._users: dict[str, User] = {}
        self._books: dict[str, Book] = {}
        self._transactions: dict[str, BorrowTransaction] = {}
        self._tx_counter: int = 0
        self.notifications = NotificationService()
        self._initialized = True

    # ── User management ───────────────────────────────────────────────────────

    def add_user(self, user: User) -> None:
        if user.user_id in self._users:
            raise ValueError(f"User '{user.user_id}' already exists.")
        self._users[user.user_id] = user
        self.notifications.subscribe(user)
        print(f"[Library] Added {user}")

    def get_user(self, user_id: str) -> User:
        user = self._users.get(user_id)
        if user is None:
            raise KeyError(f"No user with id '{user_id}'.")
        return user

    def list_users(self) -> list[User]:
        return list(self._users.values())

    # ── Book management ───────────────────────────────────────────────────────

    def add_book(self, book: Book) -> None:
        if book.isbn in self._books:
            # Treat as adding copies to an existing entry
            self._books[book.isbn].total_copies += book.total_copies
            self._books[book.isbn].available_copies += book.total_copies
            print(f"[Library] Added {book.total_copies} copy/copies to existing '{book.title}'.")
        else:
            self._books[book.isbn] = book
            print(f"[Library] Added {book}")

    def get_book(self, isbn: str) -> Book:
        book = self._books.get(isbn)
        if book is None:
            raise KeyError(f"No book with ISBN '{isbn}'.")
        return book

    def list_books(self) -> list[Book]:
        return list(self._books.values())

    def search_books(self, query: str) -> list[Book]:
        q = query.lower()
        return [
            b for b in self._books.values()
            if q in b.title.lower() or q in b.author.lower() or q in b.isbn.lower()
        ]

    # ── Borrowing system ──────────────────────────────────────────────────────

    def borrow_book(self, user_id: str, isbn: str, days: int = 14) -> BorrowTransaction:
        user = self.get_user(user_id)
        book = self.get_book(isbn)

        if not user.can_borrow():
            raise PermissionError(
                f"{user.name} has reached the borrow limit of {user.max_borrow_limit}."
            )
        if not book.is_available:
            raise ValueError(f"'{book.title}' has no available copies right now.")

        book.checkout()
        self._tx_counter += 1
        tx_id = f"TX{self._tx_counter:04d}"
        due = date.today() + timedelta(days=days)
        tx = BorrowTransaction(tx_id, user, book, due)
        self._transactions[tx_id] = tx
        user.add_transaction(tx)

        print(f"[Library] {user.name} borrowed '{book.title}' | due {due} ({tx_id})")
        return tx

    def return_book(self, transaction_id: str) -> None:
        tx = self._transactions.get(transaction_id)
        if tx is None:
            raise KeyError(f"No transaction '{transaction_id}'.")
        if tx.returned:
            raise ValueError(f"Transaction '{transaction_id}' already closed.")

        tx.mark_returned()
        tx.book.checkin()
        print(f"[Library] '{tx.book.title}' returned by {tx.user.name} ({transaction_id})")

    def view_borrowed_books(self, user_id: str) -> list[BorrowTransaction]:
        user = self.get_user(user_id)
        active = user.active_transactions()
        if not active:
            print(f"[Library] {user.name} has no active borrows.")
        else:
            print(f"[Library] Active borrows for {user.name}:")
            for tx in active:
                overdue_flag = " *** OVERDUE ***" if tx.is_overdue else ""
                print(f"  {tx}{overdue_flag}")
        return active

    # ── Overdue check ─────────────────────────────────────────────────────────

    def run_overdue_check(self) -> None:
        all_active = [t for t in self._transactions.values() if not t.returned]
        self.notifications.check_overdue(all_active)

    # ── Reporting ─────────────────────────────────────────────────────────────

    def report(self) -> None:
        print("\n" + "=" * 50)
        print("  LIBRARY SYSTEM REPORT")
        print("=" * 50)
        print(f"Users   : {len(self._users)}")
        print(f"Books   : {len(self._books)} titles")
        active_tx = [t for t in self._transactions.values() if not t.returned]
        print(f"Active borrows : {len(active_tx)}")
        overdue = [t for t in active_tx if t.is_overdue]
        print(f"Overdue        : {len(overdue)}")
        print("=" * 50 + "\n")
