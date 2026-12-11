import calendar
import csv
import datetime
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

CURRENCY_SYMBOL = "₹"
EXPENSE_FILE_PATH = Path(__file__).with_name("expenses.csv")
MONTHLY_BUDGET = Decimal("2000")
CATEGORIES = ["🍔 Food", "🏠 Home", "💼 Work", "🎉 Fun", "✨ Misc"]


@dataclass
class Expense:
    name: str
    amount: Decimal
    category: str
    date: datetime.date


def main():
    print("🎯 Running Expense Tracker!")
    expense = get_user_expense()
    save_expense_to_file(expense, EXPENSE_FILE_PATH)
    summarize_expenses(EXPENSE_FILE_PATH, MONTHLY_BUDGET)


def get_user_expense() -> Expense:
    print("🎯 Getting User Expense")
    name = input("Enter expense name: ").strip()
    amount = read_positive_amount(f"Enter expense amount ({CURRENCY_SYMBOL}): ")
    category = read_category()
    return Expense(name, amount, category, datetime.date.today())


def read_positive_amount(prompt: str) -> Decimal:
    while True:
        text = input(prompt).strip().replace(",", "").replace(CURRENCY_SYMBOL, "")
        try:
            amount = Decimal(text)
        except InvalidOperation:
            print("Please enter a number.")
            continue
        if not amount.is_finite():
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


def save_expense_to_file(expense: Expense, path: Path):
    print(f"💾 Saving {format_rupees(expense.amount)} for '{expense.name}' to {path.name}")
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(
            [expense.name, expense.amount, expense.category, expense.date.isoformat()]
        )


def load_expenses(path: Path) -> list[Expense]:
    expenses = []
    try:
        with open(path, "r", newline="", encoding="utf-8") as f:
            for row in csv.reader(f):
                try:
                    name, amount, category, date = row
                    expenses.append(
                        Expense(
                            name,
                            Decimal(amount),
                            category,
                            datetime.date.fromisoformat(date),
                        )
                    )
                except (ValueError, InvalidOperation):
                    continue  # skip blank or malformed rows
    except FileNotFoundError:
        pass
    return expenses


def summarize_expenses(path: Path, budget: Decimal):
    print("🎯 Summarizing User Expense")
    today = datetime.date.today()
    expenses = [
        e for e in load_expenses(path)
        if e.date.year == today.year and e.date.month == today.month
    ]

    totals: dict[str, Decimal] = {category: Decimal("0") for category in CATEGORIES}
    for e in expenses:
        totals[e.category] = totals.get(e.category, Decimal("0")) + e.amount

    print("\nSpending by category 📈:")
    for category, amount in totals.items():
        print(f"  {category}: {format_rupees(amount)}")

    total_spent = sum(totals.values(), Decimal("0"))
    remaining_budget = budget - total_spent

    print(f"\n💵 Total spent: {format_rupees(total_spent)}")
    print(f"✅ Budget remaining: {format_rupees(remaining_budget)}")

    days_in_month = calendar.monthrange(today.year, today.month)[1]
    remaining_days = days_in_month - today.day + 1  # count today too

    if remaining_budget < 0:
        print(red(f"🚨 Over budget by {format_rupees(-remaining_budget)}. Cut back for the rest of the month!"))
    else:
        daily_budget = (remaining_budget / remaining_days).quantize(Decimal("0.01"))
        print(green(f"👉 Budget per day: {format_rupees(daily_budget)}"))


def format_rupees(amount: Decimal) -> str:
    """Format an amount with Indian digit grouping, e.g. ₹1,23,456.00."""
    amount = amount.quantize(Decimal("0.01"))
    sign = "-" if amount < 0 else ""
    whole, fraction = f"{abs(amount):.2f}".split(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        whole = ",".join(groups + [tail])
    return f"{sign}{CURRENCY_SYMBOL}{whole}.{fraction}"


def green(text: str) -> str:
    return f"\033[92m{text}\033[0m"


def red(text: str) -> str:
    return f"\033[91m{text}\033[0m"


if __name__ == "__main__":
    main()
