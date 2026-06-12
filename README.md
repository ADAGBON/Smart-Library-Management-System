# Smart Library Management System

A simplified Library Management System built with Python, demonstrating Object-Oriented Design principles and three classic design patterns.

---

## Features

- Add users (Students and Teachers) and books to the library
- Borrow and return books with copy-count tracking
- Enforce per-role borrow limits (Students: 3, Teachers: 10)
- View a user's active borrows
- Search books by title, author, or ISBN
- Detect overdue books and notify affected users automatically
- One central library instance shared across the entire application

---

## Design Patterns Used

### 1. Singleton — `LibrarySystem`
Only one `LibrarySystem` instance can exist. Every call to `LibrarySystem()` returns the same object, ensuring a single source of truth for all users, books, and transactions.

### 2. Factory — `UserFactory`
User objects are created through `UserFactory.create()` instead of calling constructors directly. This decouples the calling code from the concrete `Student` and `Teacher` classes, making it easy to add new roles without touching existing code.

### 3. Observer — `NotificationService` + `User.notify()`
Users are observers. When they join the library they are automatically subscribed to the `NotificationService`. Calling `run_overdue_check()` scans active transactions and pushes alerts directly to each affected user, with no tight coupling between the caller and the notification logic.

---

## Project Structure

```
Smart Library Management System/
├── models.py          # Domain classes: Observer, User, Student, Teacher, Book, BorrowTransaction
├── factory.py         # UserFactory (Factory Pattern)
├── notification.py    # NotificationService (Observer Pattern)
├── library.py         # LibrarySystem (Singleton Pattern) — orchestrates all subsystems
└── main.py            # Demo script exercising every feature
```

---

## Class Overview

### `models.py`

| Class | Description |
|---|---|
| `Observer` | Abstract base — defines the `notify(message)` interface |
| `User` | Abstract base for all users; tracks active transactions and borrow limit |
| `Student` | Concrete user; borrow limit of **3** |
| `Teacher` | Concrete user; borrow limit of **10** |
| `Book` | Holds ISBN, title, author, and available/total copy counts |
| `BorrowTransaction` | Records who borrowed what, when, and the due date |

### `factory.py`

| Class | Description |
|---|---|
| `UserFactory` | Static factory method; maps a role string to the correct `User` subclass |

### `notification.py`

| Class | Description |
|---|---|
| `NotificationService` | Manages a list of `Observer` subscribers; pushes overdue alerts |

### `library.py`

| Class | Description |
|---|---|
| `LibrarySystem` | Singleton; exposes all user management, book management, and borrowing operations |

---

## Getting Started

**Requirements:** Python 3.10+

No external dependencies — only the Python standard library is used.

```bash
python main.py
```

---

## Example Output

```
===  SETUP: Adding users via Factory  ===

[Library] Added Student(id=S001, name='Alice')
[Library] Added Teacher(id=T001, name='Bob')

===  BORROWING  ===

[Library] Alice borrowed 'Clean Code' | due 2026-06-26 (TX0001)

===  SIMULATE OVERDUE  ===

[Notification >> Alice] Overdue alert: 'Clean Code' was due on 2026-06-09. Please return it as soon as possible.

===  BORROW LIMIT TEST  ===

[Expected Error] Alice has reached the borrow limit of 3.

===  FINAL REPORT  ===

==================================================
  LIBRARY SYSTEM REPORT
==================================================
Users   : 3
Books   : 3 titles
Active borrows : 5
Overdue        : 1
==================================================
```

---

## OOD Concepts Applied

| Concept | Where |
|---|---|
| **Abstraction** | `User` and `Observer` define interfaces without implementation details |
| **Inheritance** | `Student` and `Teacher` extend `User`; `User` extends `Observer` |
| **Encapsulation** | `Book` manages its own copy counts; `User` manages its own transaction list |
| **Modular design** | Each subsystem (users, books, borrowing, notifications) lives in its own file |
| **Polymorphism** | `notify()` is called uniformly on any `Observer`; behaviour differs per user type |
