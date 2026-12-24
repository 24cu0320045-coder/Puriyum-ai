"""Offline project template library — real working multi-file projects.

Used when Gemini is unavailable. Keyword-matched to the request so the user
gets a genuine runnable app (menu, data, logic), never a hello-world stub.
Each template: name, description, files (main.py + data/logic module + README).
Code uses only the standard library and runs with `python main.py`.
"""

def _p(name, desc, main, extra_path, extra, readme):
    return {"name": name, "description": desc,
            "files": [{"path": "main.py", "content": main},
                      {"path": extra_path, "content": extra},
                      {"path": "README.md", "content": readme}],
            "readme": readme, "engine": "offline_template",
            "label_tanglish": "Built from the offline template library (AI is not connected right now). "
                              "This is a real working project — run it and customise it."}

STUDENT = _p(
    "Student Management System",
    "Add students, record marks, see average, grade and topper.",
    '''"""Student Management System — add students, marks, grades, topper."""
from students import Student, grade_for

students = []

def add_student():
    name = input("Student name: ").strip()
    marks = []
    for subject in ["Tamil", "English", "Maths", "Science"]:
        marks.append(int(input(f"{subject} marks (0-100): ")))
    students.append(Student(name, marks))
    print(f"Added {name}.")

def show_all():
    if not students:
        print("No students yet.")
        return
    for s in students:
        print(f"{s.name}: total={s.total()} average={s.average():.1f} grade={grade_for(s.average())}")

def show_topper():
    if not students:
        print("No students yet.")
        return
    top = max(students, key=lambda s: s.total())
    print(f"Topper: {top.name} with {top.total()} marks.")

def main():
    while True:
        print("\\n1) Add student  2) Show all  3) Topper  4) Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            add_student()
        elif choice == "2":
            show_all()
        elif choice == "3":
            show_topper()
        elif choice == "4":
            print("Bye!")
            break
        else:
            print("Please choose 1-4.")

if __name__ == "__main__":
    main()
''',
    "students.py",
    '''"""Student data + grade logic (separate module = clean design)."""

class Student:
    def __init__(self, name, marks):
        self.name = name
        self.marks = marks

    def total(self):
        return sum(self.marks)

    def average(self):
        return self.total() / len(self.marks) if self.marks else 0

def grade_for(average):
    if average >= 90:
        return "A"
    if average >= 75:
        return "B"
    if average >= 60:
        return "C"
    if average >= 40:
        return "D"
    return "F"
''',
    "# Student Management System\n\nRun: `python main.py`\n\nFeatures: add students with 4 subject marks, "
    "list totals/average/grade, find the topper. Data logic lives in `students.py`.\n")

BILLING = _p(
    "Shop Billing App",
    "Product catalogue, cart, GST bill with discount — like a real shop counter.",
    '''"""Shop Billing App — catalogue, cart, GST + discount bill."""
from shop import PRODUCTS, make_bill

def main():
    cart = {}
    print("Products:")
    for name, price in PRODUCTS.items():
        print(f"  {name}: Rs.{price}")
    while True:
        item = input("\\nItem name (or 'bill' to finish): ").strip().lower()
        if item == "bill":
            break
        if item not in PRODUCTS:
            print("Item not in catalogue.")
            continue
        qty = int(input("Quantity: "))
        cart[item] = cart.get(item, 0) + qty
    print(make_bill(cart))

if __name__ == "__main__":
    main()
''',
    "shop.py",
    '''"""Catalogue + bill calculation."""

PRODUCTS = {"tea": 20, "coffee": 30, "samosa": 15, "biscuit": 10, "juice": 40}
GST_PERCENT = 5

def make_bill(cart):
    lines = ["----- BILL -----"]
    subtotal = 0
    for item, qty in cart.items():
        amount = PRODUCTS[item] * qty
        subtotal += amount
        lines.append(f"{item} x{qty} = Rs.{amount}")
    discount = round(subtotal * 0.10) if subtotal >= 500 else 0
    gst = round((subtotal - discount) * GST_PERCENT / 100)
    total = subtotal - discount + gst
    lines.append(f"Subtotal: Rs.{subtotal}")
    if discount:
        lines.append(f"Discount (10%): -Rs.{discount}")
    lines.append(f"GST ({GST_PERCENT}%): Rs.{gst}")
    lines.append(f"TOTAL: Rs.{total}")
    return "\\n".join(lines)
''',
    "# Shop Billing App\n\nRun: `python main.py`\n\nAdd items to the cart, type `bill` to print a GST bill "
    "with 10% discount above Rs.500. Prices are in `shop.py` — edit them for your shop.\n")

TODO = _p(
    "To-Do List App",
    "Add tasks, mark done, list pending — saved to a JSON file.",
    '''"""To-Do List — tasks saved in tasks.json so they survive restart."""
import json
import os

FILE = "tasks.json"

def load():
    if os.path.exists(FILE):
        with open(FILE) as f:
            return json.load(f)
    return []

def save(tasks):
    with open(FILE, "w") as f:
        json.dump(tasks, f, indent=2)

def main():
    tasks = load()
    while True:
        print("\\n1) Add task  2) List tasks  3) Mark done  4) Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            tasks.append({"title": input("Task: ").strip(), "done": False})
            save(tasks)
            print("Added.")
        elif choice == "2":
            for i, t in enumerate(tasks, 1):
                print(i, "[x]" if t["done"] else "[ ]", t["title"])
            if not tasks:
                print("No tasks yet.")
        elif choice == "3":
            n = int(input("Task number: ")) - 1
            if 0 <= n < len(tasks):
                tasks[n]["done"] = True
                save(tasks)
                print("Done:", tasks[n]["title"])
        elif choice == "4":
            break

if __name__ == "__main__":
    main()
''',
    "helpers.py",
    '''"""Small helpers for the to-do app."""

def pending_count(tasks):
    return sum(1 for t in tasks if not t["done"])

def summary(tasks):
    return f"{pending_count(tasks)} pending / {len(tasks)} total"
''',
    "# To-Do List App\n\nRun: `python main.py`\n\nTasks are saved to `tasks.json` (JSON file handling + lists + dicts).\n")

CALCULATOR = _p(
    "Calculator App",
    "Menu calculator with history: add, subtract, multiply, divide, power.",
    '''"""Calculator with history."""
from calc import calculate

def main():
    history = []
    while True:
        expr = input("Enter like 12 + 5  (or 'history' / 'exit'): ").strip()
        if expr == "exit":
            break
        if expr == "history":
            print("\\n".join(history) or "No calculations yet.")
            continue
        parts = expr.split()
        if len(parts) != 3:
            print("Format: number operator number, example: 12 + 5")
            continue
        try:
            result = calculate(float(parts[0]), parts[1], float(parts[2]))
        except (ValueError, ZeroDivisionError) as e:
            print("Error:", e)
            continue
        line = f"{expr} = {result:g}"
        print(line)
        history.append(line)

if __name__ == "__main__":
    main()
''',
    "calc.py",
    '''"""Calculation logic — functions + error handling."""

def calculate(a, op, b):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        return a / b
    if op == "**":
        return a ** b
    if op == "%":
        return a % b
    raise ValueError(f"Unknown operator: {op}")
''',
    "# Calculator App\n\nRun: `python main.py`\n\nType `12 + 5`, `history` to see past calculations, `exit` to quit.\n")

LIBRARY = _p(
    "Library Management System",
    "OOP library: add books, issue, return, search.",
    '''"""Library Management — OOP with Book and Library classes."""
from library import Library

def main():
    lib = Library()
    lib.add_book("Python Basics", "Guido")
    lib.add_book("Data Science Intro", "Anita")
    while True:
        print("\\n1) List books  2) Add book  3) Issue  4) Return  5) Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            lib.list_books()
        elif choice == "2":
            lib.add_book(input("Title: "), input("Author: "))
        elif choice == "3":
            print(lib.issue(input("Title to issue: ")))
        elif choice == "4":
            print(lib.return_book(input("Title to return: ")))
        elif choice == "5":
            break

if __name__ == "__main__":
    main()
''',
    "library.py",
    '''"""Book + Library classes."""

class Book:
    def __init__(self, title, author):
        self.title = title
        self.author = author
        self.available = True

class Library:
    def __init__(self):
        self.books = []

    def add_book(self, title, author):
        self.books.append(Book(title, author))
        print(f"Added: {title}")

    def list_books(self):
        for b in self.books:
            status = "available" if b.available else "issued"
            print(f"- {b.title} by {b.author} [{status}]")

    def _find(self, title):
        for b in self.books:
            if b.title.lower() == title.strip().lower():
                return b
        return None

    def issue(self, title):
        book = self._find(title)
        if not book:
            return "Book not found."
        if not book.available:
            return "Already issued."
        book.available = False
        return f"Issued: {book.title}. Return in 14 days."

    def return_book(self, title):
        book = self._find(title)
        if not book:
            return "Book not found."
        book.available = True
        return f"Returned: {book.title}. Thank you!"
''',
    "# Library Management System\n\nRun: `python main.py`\n\nOOP practice: `Book` and `Library` classes in `library.py`.\n")

ATTENDANCE = _p(
    "Attendance Tracker",
    "Mark present/absent for a class and see attendance percentage.",
    '''"""Attendance Tracker — mark students, see percentage."""
from attendance import Attendance

def main():
    att = Attendance()
    names = input("Student names separated by comma: ").split(",")
    for name in names:
        att.add_student(name.strip())
    while True:
        print("\\n1) Mark today  2) Report  3) Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            for name in att.students:
                mark = input(f"{name} present? (y/n): ").strip().lower()
                att.mark(name, mark == "y")
        elif choice == "2":
            att.report()
        elif choice == "3":
            break

if __name__ == "__main__":
    main()
''',
    "attendance.py",
    '''"""Attendance data + percentage logic."""

class Attendance:
    def __init__(self):
        self.students = {}  # name -> [present_days, total_days]

    def add_student(self, name):
        if name:
            self.students[name] = [0, 0]

    def mark(self, name, present):
        record = self.students[name]
        record[1] += 1
        if present:
            record[0] += 1

    def report(self):
        for name, (present, total) in self.students.items():
            percent = (present / total * 100) if total else 0
            print(f"{name}: {present}/{total} days = {percent:.0f}%")
''',
    "# Attendance Tracker\n\nRun: `python main.py`\n\nEnter names, mark daily attendance, get percentage report.\n")

EXPENSE = _p(
    "Expense Tracker",
    "Track daily expenses by category and see totals.",
    '''"""Expense Tracker — category totals + biggest expense."""
from expenses import ExpenseBook

def main():
    book = ExpenseBook()
    while True:
        print("\\n1) Add expense  2) Category totals  3) Total spent  4) Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            category = input("Category (food/travel/study/other): ").strip().lower()
            amount = float(input("Amount Rs.: "))
            book.add(category, amount)
            print("Saved.")
        elif choice == "2":
            for category, total in book.category_totals().items():
                print(f"{category}: Rs.{total:g}")
        elif choice == "3":
            print(f"Total spent: Rs.{book.total():g}")
        elif choice == "4":
            break

if __name__ == "__main__":
    main()
''',
    "expenses.py",
    '''"""Expense storage + aggregation."""

class ExpenseBook:
    def __init__(self):
        self.expenses = []  # list of (category, amount)

    def add(self, category, amount):
        self.expenses.append((category, amount))

    def total(self):
        return sum(amount for _, amount in self.expenses)

    def category_totals(self):
        totals = {}
        for category, amount in self.expenses:
            totals[category] = totals.get(category, 0) + amount
        return totals
''',
    "# Expense Tracker\n\nRun: `python main.py`\n\nAdd expenses, see category-wise totals and overall spending.\n")

QUIZ = _p(
    "Python Quiz Game",
    "Multiple-choice Python quiz with score and explanations.",
    '''"""Python Quiz Game — score + explanation after every question."""
from questions import QUESTIONS

def main():
    score = 0
    print("Welcome to the Python Quiz! Answer with option number.")
    for i, q in enumerate(QUESTIONS, 1):
        print(f"\\nQ{i}. {q['question']}")
        for n, option in enumerate(q["options"], 1):
            print(f"  {n}) {option}")
        answer = int(input("Your answer: ")) - 1
        if answer == q["correct"]:
            print("Correct!")
            score += 1
        else:
            print("Wrong. Correct answer:", q["options"][q["correct"]])
        print("Why:", q["why"])
    print(f"\\nFinal score: {score}/{len(QUESTIONS)}")

if __name__ == "__main__":
    main()
''',
    "questions.py",
    '''"""Quiz question bank — add your own questions here."""

QUESTIONS = [
    {"question": "Which symbol starts a comment in Python?",
     "options": ["//", "#", "/*", "--"], "correct": 1,
     "why": "# starts a comment; Python ignores that line."},
    {"question": "What does len([10, 20, 30]) return?",
     "options": ["2", "3", "30", "60"], "correct": 1,
     "why": "len() counts items: 3 items."},
    {"question": "Which keyword defines a function?",
     "options": ["func", "define", "def", "function"], "correct": 2,
     "why": "def name(): defines a function."},
    {"question": "What is 7 % 3?",
     "options": ["2", "1", "3", "0"], "correct": 1,
     "why": "% gives the remainder: 7 = 3*2 + 1."},
    {"question": "Which type is [1, 2, 3]?",
     "options": ["tuple", "dict", "list", "set"], "correct": 2,
     "why": "Square brackets create a list."},
]
''',
    "# Python Quiz Game\n\nRun: `python main.py`\n\nAdd more questions in `questions.py`.\n")

GENERIC = _p(
    "Menu App Starter",
    "A real menu-driven app skeleton with data storage you can extend.",
    '''"""Menu App — add items, list them, search. Extend this for your idea."""
from store import Store

def main():
    store = Store()
    print("Your app is ready. This skeleton already works:")
    while True:
        print("\\n1) Add item  2) List items  3) Search  4) Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            store.add(input("Item name: ").strip())
            print("Added.")
        elif choice == "2":
            items = store.all()
            print("\\n".join(f"- {i}" for i in items) or "Nothing yet.")
        elif choice == "3":
            word = input("Search: ").strip().lower()
            hits = [i for i in store.all() if word in i.lower()]
            print("\\n".join(hits) or "No match.")
        elif choice == "4":
            break

if __name__ == "__main__":
    main()
''',
    "store.py",
    '''"""Simple in-memory store. Swap with JSON/SQLite later."""

class Store:
    def __init__(self):
        self.items = []

    def add(self, item):
        if item:
            self.items.append(item)

    def all(self):
        return list(self.items)
''',
    "# Menu App Starter\n\nRun: `python main.py`\n\nWorking menu + storage skeleton. Rename items to match your idea, "
    "then ask the AI Teacher how to extend it.\n")

TEMPLATES = [
    (("student", "marks", "school", "grade", "topper"), STUDENT),
    (("bill", "shop", "store", "invoice", "cart", "grocery", "tea stall"), BILLING),
    (("todo", "to-do", "task", "reminder"), TODO),
    (("calculator", "calc"), CALCULATOR),
    (("library", "books", "book issue", "book management"), LIBRARY),
    (("attendance",), ATTENDANCE),
    (("expense", "budget", "spending", "money tracker"), EXPENSE),
    (("quiz", "game", "mcq"), QUIZ),
]


def template_for_prompt(prompt: str) -> dict:
    """Keyword-match the request to a real template; generic menu app otherwise.
    Returns a copy so callers can mutate safely."""
    import copy
    text = (prompt or "").lower()
    import re
    for keywords, template in TEMPLATES:
        if any(re.search(r"\b" + re.escape(k), text) for k in keywords):
            result = copy.deepcopy(template)
            break
    else:
        result = copy.deepcopy(GENERIC)
    if prompt.strip():
        result["description"] = (result["description"] + f" (Your request: {prompt.strip()[:160]})")[:500]
    return result
