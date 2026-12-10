import calendar
import csv
import datetime
from dataclasses import dataclass

EXPENSE_FILE_PATH = "expenses.csv"
BUDGET = 2000
CATEGORIES = ["🍔 Food", "🏠 Home", "💼 Work", "🎉 Fun", "✨ Misc"]


@dataclass
class Expense:
    name: str
    amount: float
    category: str
    date: datetime.date


def main():
    print("🎯 Running Expense Tracker!")
    expense = get_user_expense()
    save_expense_to_file(expense, EXPENSE_FILE_PATH)
    summarize_expenses(EXPENSE_FILE_PATH, BUDGET)


def get_user_expense() -> Expense:
    print("🎯 Getting User Expense")
    name = input("Enter expense name: ").strip()
    amount = read_positive_amount("Enter expense amount: ")
    category = read_category()
    return Expense(name, amount, category, datetime.date.today())


def read_positive_amount(prompt: str) -> float:
    while True:
        try:
            amount = float(input(prompt))
        except ValueError:
            print("Please enter a number.")
            continue
        if amount > 0:
            return amount
        print("Amount must be greater than zero.")


def read_category() -> str:
    while True:
        print("Select a category: ")
        for i, category_name in enumerate(CATEGORIES, start=1):
            print(f"  {i}. {category_name}")
        choice = input(f"Enter a category number [1 - {len(CATEGORIES)}]: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):
            return CATEGORIES[int(choice) - 1]
        print("Invalid category. Please try again!")


def save_expense_to_file(expense: Expense, path: str):
    print(f"🎯 Saving User Expense: {expense} to {path}")
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(
            [expense.name, expense.amount, expense.category, expense.date.isoformat()]
        )


def load_expenses(path: str) -> list[Expense]:
    expenses = []
    try:
        with open(path, "r", newline="", encoding="utf-8") as f:
            for row in csv.reader(f):
                if not row:
                    continue
                name, amount, category, date = row
                expenses.append(
                    Expense(name, float(amount), category, datetime.date.fromisoformat(date))
                )
    except FileNotFoundError:
        pass
    return expenses


def summarize_expenses(path: str, budget: float):
    print("🎯 Summarizing User Expense")
    today = datetime.date.today()
    expenses = [
        e for e in load_expenses(path)
        if e.date.year == today.year and e.date.month == today.month
    ]

    amount_by_category: dict[str, float] = {}
    for e in expenses:
        amount_by_category[e.category] = amount_by_category.get(e.category, 0) + e.amount

    print("Expenses By Category 📈:")
    for category, amount in amount_by_category.items():
        print(f"  {category}: ${amount:.2f}")

    total_spent = sum(e.amount for e in expenses)
    print(f"💵 Total Spent: ${total_spent:.2f}")

    remaining_budget = budget - total_spent
    print(f"✅ Budget Remaining: ${remaining_budget:.2f}")

    days_in_month = calendar.monthrange(today.year, today.month)[1]
    remaining_days = days_in_month - today.day + 1  # count today too

    daily_budget = remaining_budget / remaining_days
    print(green(f"👉 Budget Per Day: ${daily_budget:.2f}"))


def green(text):
    return f"\033[92m{text}\033[0m"


if __name__ == "__main__":
    main()