"""
Smart Library Management System — demo entry point.

Patterns used:
  • Singleton  → LibrarySystem (one global instance)
  • Factory    → UserFactory   (creates Student / Teacher objects)
  • Observer   → NotificationService + User.notify() (overdue alerts)
"""

from datetime import date, timedelta
from library import LibrarySystem
from factory import UserFactory
from models import Book


def main():
    # ── Singleton: only one LibrarySystem exists ───────────────────────────
    lib = LibrarySystem()
    assert lib is LibrarySystem()   # same object every time

    print("\n===  SETUP: Adding users via Factory  ===\n")

    # ── Factory Pattern: create users without calling constructors directly ─
    alice = UserFactory.create("student", "S001", "Alice", "alice@uni.edu")
    bob   = UserFactory.create("teacher", "T001", "Bob",   "bob@uni.edu")
    carol = UserFactory.create("student", "S002", "Carol", "carol@uni.edu")

    lib.add_user(alice)
    lib.add_user(bob)
    lib.add_user(carol)

    print("\n===  SETUP: Adding books  ===\n")

    lib.add_book(Book("978-0-13-468599-1", "Clean Code",            "Robert C. Martin", copies=2))
    lib.add_book(Book("978-0-20-163361-5", "The Pragmatic Programmer", "Hunt & Thomas",  copies=1))
    lib.add_book(Book("978-0-59-651798-1", "Learning Python",       "Mark Lutz",         copies=3))

    print("\n===  BORROWING  ===\n")

    tx1 = lib.borrow_book("S001", "978-0-13-468599-1")          # Alice borrows Clean Code
    tx2 = lib.borrow_book("T001", "978-0-20-163361-5")          # Bob borrows Pragmatic Programmer
    tx3 = lib.borrow_book("S001", "978-0-59-651798-1")          # Alice borrows Learning Python
    tx4 = lib.borrow_book("S002", "978-0-13-468599-1")          # Carol borrows Clean Code (2nd copy)

    print("\n===  VIEW BORROWED BOOKS  ===\n")

    lib.view_borrowed_books("S001")   # Alice's active loans
    lib.view_borrowed_books("T001")   # Bob's active loans

    print("\n===  SIMULATE OVERDUE  ===\n")

    # Manually backdate a due date to simulate an overdue book
    tx1.due_date = date.today() - timedelta(days=3)
    tx2.due_date = date.today() - timedelta(days=1)

    lib.run_overdue_check()    # triggers Observer notifications

    print("\n===  RETURNING A BOOK  ===\n")

    lib.return_book(tx1.transaction_id)   # Alice returns Clean Code

    print("\n===  AFTER RETURN  ===\n")

    lib.view_borrowed_books("S001")

    print("\n===  SEARCH BOOKS  ===\n")

    results = lib.search_books("python")
    for b in results:
        print(" ", b)

    print("\n===  BORROW LIMIT TEST  ===\n")

    # Students can borrow max 3; Alice already has 1 active, add 2 more to fill the limit
    lib.borrow_book("S001", "978-0-13-468599-1")   # borrows Clean Code again
    lib.borrow_book("S001", "978-0-59-651798-1")   # borrows Learning Python again (new copy)

    try:
        lib.borrow_book("S001", "978-0-20-163361-5")   # 4th borrow → should fail
    except PermissionError as e:
        print(f"[Expected Error] {e}")

    print("\n===  FINAL REPORT  ===")
    lib.report()


if __name__ == "__main__":
    main()
