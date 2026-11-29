"""
Expense Tracker Application
Yuva Intern Python Programming Internship - Week 4 Mini Project

A beginner-friendly, menu-driven console application to record daily expenses,
view saved records, calculate category-wise totals, and generate monthly summaries
using CSV file storage.
"""

import csv
import os
from datetime import datetime

# Resolve CSV path safely for both script execution and Google Colab cells
if "__file__" in globals():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    CSV_FILE = os.path.join(BASE_DIR, "expenses.csv")
else:
    CSV_FILE = "expenses.csv"

CSV_HEADERS = ["Date", "Category", "Amount"]

# 15 sample expense records inserted only when expenses.csv is created for the first time
SAMPLE_EXPENSES = [
    ["2026-10-03", "Food", "250.00"],
    ["2026-10-03", "Travel", "120.00"],
    ["2026-10-08", "Education", "650.00"],
    ["2026-10-14", "Entertainment", "300.00"],
    ["2026-10-20", "Shopping", "1200.00"],
    ["2026-10-25", "Food", "180.00"],
    ["2026-11-02", "Food", "220.00"],
    ["2026-11-05", "Travel", "150.00"],
    ["2026-11-05", "Entertainment", "450.00"],
    ["2026-11-10", "Shopping", "650.00"],
    ["2026-11-14", "Education", "500.00"],
    ["2026-11-14", "Food", "310.00"],
    ["2026-11-18", "Travel", "280.00"],
    ["2026-11-22", "Food", "290.00"],
    ["2026-11-25", "Entertainment", "350.00"],
]


def create_csv_file(filename=CSV_FILE):
    """Create the CSV file with headers and 15 sample expenses if it does not exist."""
    if not os.path.exists(filename):
        with open(filename, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(CSV_HEADERS)
            writer.writerows(SAMPLE_EXPENSES)
        print(f"Created '{os.path.basename(filename)}' with {len(SAMPLE_EXPENSES)} sample expenses.")


def read_expenses(filename=CSV_FILE):
    """Read all saved expense records from the CSV file and return them as a list of dicts."""
    expenses = []
    if not os.path.exists(filename) or os.path.getsize(filename) == 0:
        return expenses

    with open(filename, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        for row_index, row in enumerate(reader):
            # Skip empty rows
            if not row:
                continue
            # Skip header row if present
            if row_index == 0 and [cell.strip().lower() for cell in row[:3]] == ["date", "category", "amount"]:
                continue
            if len(row) < 3:
                continue

            date_str = row[0].strip()
            category_str = row[1].strip()
            amount_str = row[2].strip()

            try:
                amount = float(amount_str)
            except ValueError:
                # Ignore corrupted numeric rows instead of crashing
                continue

            expenses.append({
                "date": date_str,
                "category": category_str,
                "amount": amount,
            })

    return expenses


def validate_date(date_str):
    """Return True if date_str strictly matches YYYY-MM-DD format, otherwise False."""
    if len(date_str) != 10:
        return False
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_month(month_str):
    """Return True if month_str strictly matches YYYY-MM format, otherwise False."""
    if len(month_str) != 7:
        return False
    try:
        datetime.strptime(month_str, "%Y-%m")
        return True
    except ValueError:
        return False


def get_valid_date():
    """Prompt the user until a valid date in YYYY-MM-DD format is entered."""
    while True:
        date_input = input("Enter expense date (YYYY-MM-DD): ").strip()
        if validate_date(date_input):
            return date_input
        print("Error: Invalid date format. Please enter a valid date as YYYY-MM-DD (e.g., 2026-11-28).")


def get_valid_category():
    """Prompt the user until a non-empty category name is entered."""
    while True:
        category_input = input("Enter expense category (e.g., Food, Travel, Shopping, Education, Entertainment): ").strip()
        if category_input:
            return category_input.title()
        print("Error: Category name cannot be empty. Please try again.")


def get_valid_amount():
    """Prompt the user until a positive numeric expense amount is entered."""
    while True:
        amount_input = input("Enter expense amount (Rs.): ").strip()
        try:
            amount = float(amount_input)
            if amount <= 0:
                print("Error: Expense amount must be greater than zero.")
                continue
            return round(amount, 2)
        except ValueError:
            print("Error: Invalid amount. Please enter a valid number (e.g., 250 or 99.50).")


def add_expense(filename=CSV_FILE):
    """Collect validated expense details from the user and append the record to the CSV file."""
    print("\n--- Add New Expense ---")
    expense_date = get_valid_date()
    expense_category = get_valid_category()
    expense_amount = get_valid_amount()

    # Write CSV headers first if the file is missing or empty
    needs_header = not os.path.exists(filename) or os.path.getsize(filename) == 0

    with open(filename, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if needs_header:
            writer.writerow(CSV_HEADERS)
        writer.writerow([expense_date, expense_category, f"{expense_amount:.2f}"])

    print(f"Success: Added expense ({expense_date} | {expense_category} | Rs. {expense_amount:.2f}).")


def view_expenses(expenses):
    """Display all recorded expenses in a table along with the total record count."""
    print("\n--- All Saved Expenses ---")
    if not expenses:
        print("No expense records found. Add an expense to get started.")
        return

    print(f"{'No.':<5} {'Date':<12} {'Category':<18} {'Amount (Rs.)':>14}")
    print("-" * 52)
    for index, expense in enumerate(expenses, start=1):
        print(
            f"{index:<5} "
            f"{expense['date']:<12} "
            f"{expense['category']:<18} "
            f"{expense['amount']:>14.2f}"
        )
    print("-" * 52)
    print(f"Total number of expense records: {len(expenses)}")


def calculate_category_totals(expenses):
    """Calculate total spending per category using a dictionary."""
    category_totals = {}
    for expense in expenses:
        category = expense["category"]
        amount = expense["amount"]
        category_totals[category] = category_totals.get(category, 0.0) + amount
    return category_totals


def display_category_summary(expenses):
    """Display total spending for each expense category."""
    print("\n--- Category-wise Expense Summary ---")
    if not expenses:
        print("No expense records available to summarize.")
        return

    category_totals = calculate_category_totals(expenses)

    print(f"{'Category':<20} {'Total Spent (Rs.)':>18}")
    print("-" * 40)
    for category, total in sorted(category_totals.items()):
        print(f"{category:<20} {total:>18.2f}")
    print("-" * 40)
    grand_total = sum(category_totals.values())
    print(f"{'Grand Total':<20} {grand_total:>18.2f}")


def generate_monthly_summary(expenses):
    """Generate and display a monthly spending report for a user-selected YYYY-MM month."""
    print("\n--- Monthly Expense Summary ---")
    if not expenses:
        print("No expense records available to generate a monthly summary.")
        return

    while True:
        selected_month = input("Enter month for summary (YYYY-MM, e.g., 2026-11): ").strip()
        if validate_month(selected_month):
            break
        print("Error: Invalid month format. Please enter YYYY-MM (e.g., 2026-11).")

    monthly_expenses = [exp for exp in expenses if exp["date"].startswith(selected_month)]

    if not monthly_expenses:
        print(f"No expenses recorded for {selected_month}.")
        return

    # Calculate total spending, category breakdown, and distinct active dates
    total_spent = sum(exp["amount"] for exp in monthly_expenses)
    category_totals = calculate_category_totals(monthly_expenses)
    distinct_dates = {exp["date"] for exp in monthly_expenses}

    highest_amount = max(category_totals.values())
    highest_categories = [cat for cat, amt in category_totals.items() if amt == highest_amount]
    highest_category_label = ", ".join(highest_categories)

    average_per_day = total_spent / len(distinct_dates)

    print(f"\nMonthly Report for {selected_month}")
    print("-" * 45)
    print(f"Total Expenses Recorded     : {len(monthly_expenses)}")
    print(f"Distinct Spending Days      : {len(distinct_dates)}")
    print(f"Total Amount Spent          : Rs. {total_spent:.2f}")
    print(f"Highest Spending Category   : {highest_category_label}")
    print(f"Highest Category Total      : Rs. {highest_amount:.2f}")
    print(f"Average Spending per Day    : Rs. {average_per_day:.2f}")
    print("-" * 45)


def display_menu():
    """Display the main application menu options."""
    print("\n========== EXPENSE TRACKER ==========")
    print("1. Add Expense")
    print("2. View All Expenses")
    print("3. Category-wise Summary")
    print("4. Monthly Summary")
    print("5. Exit")
    print("=====================================")


def main():
    """Initialize storage, load existing expenses, and run the menu loop."""
    create_csv_file()
    expenses = read_expenses()
    print(f"Welcome to Expense Tracker! Loaded {len(expenses)} saved expense record(s).")

    while True:
        display_menu()
        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            add_expense()
            expenses = read_expenses()
        elif choice == "2":
            view_expenses(expenses)
        elif choice == "3":
            display_category_summary(expenses)
        elif choice == "4":
            generate_monthly_summary(expenses)
        elif choice == "5":
            print("Thank you for using Expense Tracker. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 5.")


if __name__ == "__main__":
    main()
