from pathlib import Path
from datetime import date

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Debt Flow Tracker", page_icon="💰")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

income_file = DATA_DIR / "income.csv"
expenses_file = DATA_DIR / "expenses.csv"
debts_file = DATA_DIR / "debts.csv"

income = pd.read_csv(income_file)
expenses = pd.read_csv(expenses_file)
debts = pd.read_csv(debts_file)

st.title("Personal Budget and Debt Flow Tracker")

# ---------- Income entry form ----------
st.subheader("Add Income")

with st.form("income_form", clear_on_submit=True):
    income_date = st.date_input("Income date", value=date.today())
    income_source = st.text_input("Income source", placeholder="Salary or freelance work")
    income_amount = st.number_input("Income amount (₹)", min_value=0.0, step=100.0)
    add_income = st.form_submit_button("Add Income")

    if add_income:
        if income_source and income_amount > 0:
            new_income = pd.DataFrame([{
                "income_id": f"INC{len(income) + 1:03d}",
                "date": income_date,
                "source": income_source,
                "amount_inr": income_amount,
                "recurring": "No"
            }])

            new_income.to_csv(income_file, mode="a", header=False, index=False)
            st.success("Income added successfully.")
            st.rerun()
        else:
            st.warning("Please enter an income source and amount.")

# ---------- Expense entry form ----------
st.subheader("Add Expense")

with st.form("expense_form", clear_on_submit=True):
    expense_date = st.date_input("Expense date", value=date.today())
    description = st.text_input("Expense description", placeholder="Example: Groceries")
    expense_amount = st.number_input("Expense amount (₹)", min_value=0.0, step=50.0)

    category = st.selectbox(
        "Category",
        ["Groceries", "Food", "Utilities", "Transport",
         "Healthcare", "Household", "Education",
         "Entertainment", "Personal Care", "Other"]
    )

    payment_method = st.selectbox(
        "Payment method",
        ["Cash", "UPI", "Card", "Bank Transfer"]
    )

    add_expense = st.form_submit_button("Add Expense")

    if add_expense:
        if description and expense_amount > 0:
            new_expense = pd.DataFrame([{
                "expense_id": f"EXP{len(expenses) + 1:03d}",
                "date": expense_date,
                "description": description,
                "amount_inr": expense_amount,
                "category": category,
                "payment_method": payment_method
            }])

            new_expense.to_csv(expenses_file, mode="a", header=False, index=False)
            st.success("Expense added successfully.")
            st.rerun()
        else:
            st.warning("Please enter an expense description and amount.")

# ---------- Monthly calculation ----------
income["date"] = pd.to_datetime(income["date"])
expenses["date"] = pd.to_datetime(expenses["date"])

available_months = sorted(
    set(income["date"].dt.strftime("%Y-%m")).union(
        set(expenses["date"].dt.strftime("%Y-%m"))
    )
)

selected_month = st.selectbox("Select month for budget", available_months)

monthly_income = income[
    income["date"].dt.strftime("%Y-%m") == selected_month
]

monthly_expenses = expenses[
    expenses["date"].dt.strftime("%Y-%m") == selected_month
]

total_income = monthly_income["amount_inr"].sum()
total_expenses = monthly_expenses["amount_inr"].sum()
total_emi = debts["min_monthly_payment_inr"].sum()

remaining_cash = total_income - total_expenses - total_emi

# ---------- Dashboard ----------
st.subheader(f"Budget Summary: {selected_month}")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Income", f"₹{total_income:,.0f}")
col2.metric("Total Expenses", f"₹{total_expenses:,.0f}")
col3.metric("Minimum EMI", f"₹{total_emi:,.0f}")
col4.metric("Remaining Cash", f"₹{remaining_cash:,.0f}")

if remaining_cash < 0:
    st.error("Warning: Expenses and EMI are higher than income.")
else:
    st.success("You have cash remaining after expenses and EMI.")

st.subheader("Expenses for Selected Month")
st.dataframe(monthly_expenses)