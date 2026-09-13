import streamlit as st
import pandas as pd
from datetime import date, datetime

st.set_page_config(page_title="Debt Flow Tracker", page_icon="💰")

st.title("Personal Budget and Debt Flow Tracker")

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

income = pd.read_csv(DATA_DIR / "income.csv")
expenses = pd.read_csv(DATA_DIR / "expenses.csv")
debts = pd.read_csv(DATA_DIR / "debts.csv")



#income = pd.read_csv("data/income.csv")
#expenses = pd.read_csv("data/expenses.csv")
#debts = pd.read_csv("data/debts.csv")

total_income = income["amount_inr"].sum()
total_expenses = expenses["amount_inr"].sum()
total_emi = debts["min_monthly_payment_inr"].sum()

remaining_cash = total_income - total_expenses - total_emi



col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Income", f"₹{total_income:,.0f}")
col2.metric("Total Expenses", f"₹{total_expenses:,.0f}")
col3.metric("Minimum EMI", f"₹{total_emi:,.0f}")
col4.metric("Remaining Cash", f"₹{remaining_cash:,.0f}")

# ---------- Savings and Holiday Planner ----------
st.divider()
st.header("Savings and Holiday Planner")

st.write("Choose a plan based on the cash remaining after expenses and minimum EMI.")

plan_type = st.radio(
    "Choose your plan",
    ["Debt-first plan", "Holiday goal plan"]
)

if remaining_cash <= 0:
    st.error("You do not have free cash this month. Reduce expenses before creating a holiday or extra-debt plan.")

else:
    st.info(f"Free cash available this month: ₹{remaining_cash:,.0f}")

    if plan_type == "Debt-first plan":
        extra_debt = remaining_cash * 0.70
        emergency_saving = remaining_cash * 0.20
        enjoyment_fund = remaining_cash * 0.10

        st.subheader("Debt-first plan for this month")

        col1, col2, col3 = st.columns(3)

        col1.metric("Extra Debt Payment", f"₹{extra_debt:,.0f}")
        col2.metric("Emergency Savings", f"₹{emergency_saving:,.0f}")
        col3.metric("Enjoyment Budget", f"₹{enjoyment_fund:,.0f}")

        st.success(
            f"Keep enjoyment spending under ₹{enjoyment_fund:,.0f}. "
            f"Pay ₹{extra_debt:,.0f} extra toward your debt."
        )

    else:
        st.subheader("Holiday Goal Plan")

        holiday_target = st.number_input(
            "Holiday target amount (₹)",
            min_value=0.0,
            value=24000.0,
            step=500.0
        )

        holiday_date = st.date_input(
            "When do you want to take the holiday?"
        )

       # selected_date = datetime.strptime(selected_month, "%Y-%m")
        selected_date = date.today()

        months_left = (
            (holiday_date.year - selected_date.year) * 12
            + holiday_date.month - selected_date.month
        )

        months_left = max(months_left, 1)

        required_holiday_saving = holiday_target / months_left

        holiday_saving = min(required_holiday_saving, remaining_cash * 0.40)
        emergency_saving = remaining_cash * 0.20
        enjoyment_fund = remaining_cash * 0.10

        extra_debt = remaining_cash - holiday_saving - emergency_saving - enjoyment_fund

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Holiday Saving", f"₹{holiday_saving:,.0f}")
        col2.metric("Extra Debt Payment", f"₹{extra_debt:,.0f}")
        col3.metric("Emergency Savings", f"₹{emergency_saving:,.0f}")
        col4.metric("Enjoyment Budget", f"₹{enjoyment_fund:,.0f}")

        st.write(f"Months available for your holiday: **{months_left}**")
        st.write(f"Amount needed each month to reach the target: **₹{required_holiday_saving:,.0f}**")

        if holiday_saving < required_holiday_saving:
            st.warning(
                "Your available cash is not enough to meet this holiday target on time. "
                "Choose a later date, reduce the holiday budget, or reduce other expenses."
            )
        else:
            st.success("Your current monthly holiday saving can achieve the target.")

if remaining_cash < 0:
    st.error("Warning: Your expenses and EMI are higher than your income.")
else:
    st.success("You have cash remaining after expenses and minimum EMI payments.")